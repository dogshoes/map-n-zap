#!/usr/bin/env python3
"""Mock Cye robot on a serial port, for testing Map-N-Zap without a robot.  See README.md."""

import argparse
import math
import os
import pty
import re
import select
import struct
import time
import tty

# Message framing, from RRRSrv/RRRComm.cpp
STX = b'\x02'
ETX = b'\x03'
ESCAPES = {b'\x02': b'\x1b1', b'\x03': b'\x1b2', b'\x1b': b'\x1b\x1b'}
UNESCAPES = {code: char for char, code in ESCAPES.items()}
PC_ADDRESS = 2

# The last entry differs from standard CRC-16, which has 0o042000.  CyeSrv needs it to be like this.
CRC_LOW = (0o000000, 0o140301, 0o140601, 0o000500, 0o141401, 0o001700, 0o001200, 0o141101,
           0o143001, 0o003300, 0o003600, 0o143501, 0o002400, 0o142701, 0o142201, 0o002100)
CRC_HIGH = (0o000000, 0o146001, 0o154001, 0o012000, 0o170001, 0o036000, 0o024000, 0o162001,
            0o120001, 0o066000, 0o074000, 0o132001, 0o050000, 0o116001, 0o104001, 0o043000)

# Protocol messages, from RRRSrv/RRRConst.h
POLL = 10
START_REQUEST = 11
START_ACK = 12
ACK = 13

# Units, from RobotWorld/RRDim.h.  The robot measures distance in wheel encoder ticks.
TICKS_PER_INCH = 12.20187
HEADINGS_PER_TURN = 1160
WIDTH = 15.5 * TICKS_PER_INCH
ROUTE_HANDLE = 10       # The robot steers a point this far ahead of its axle along a route

STATUS_INTERVAL = 0.2   # Seconds between position reports, and between points on a route
CHECK_IN_TIME = 0.4     # Seconds to find a wall or home base
ROUTE_LOW = 8           # Ask for more of the route when fewer points than this are left

start_time = time.monotonic()


def elapsed():
    return time.monotonic() - start_time


def log(text):
    print(f'{elapsed():7.2f}  {text}', flush=True)


def calculate_crc(data):
    crc = 0
    for byte in data:
        index = (crc ^ byte) & 0xFF
        crc = (crc >> 8) ^ CRC_LOW[index & 15] ^ CRC_HIGH[index >> 4]
    return crc


def encode(address, number, message):
    """Wrap a message from a robot.  number is that of the message it answers."""
    data = bytes([address << 4 | PC_ADDRESS, number << 4]) + message
    data += struct.pack('<H', calculate_crc(data))
    return STX + re.sub(rb'[\x02\x03\x1b]', lambda m: ESCAPES[m[0]], data) + ETX


def decode(data):
    """Return the robot's address, message number and message, or None if it is damaged."""
    data = re.sub(rb'\x1b[12\x1b]', lambda m: UNESCAPES[m[0]], data)
    if len(data) < 5 or calculate_crc(data) != 0:
        return None
    return data[0] & 15, data[1] & 15, data[2:-2]


def to_radians(heading):
    return heading % HEADINGS_PER_TURN * 2 * math.pi / HEADINGS_PER_TURN


def from_radians(angle):
    return round(angle * HEADINGS_PER_TURN / (2 * math.pi)) % HEADINGS_PER_TURN


class Robot:
    """Answers Map-N-Zap's commands, and keeps track of where the robot is."""

    def __init__(self, options):
        self.options = options
        x, y, degrees = options.start
        self.position = (x / 10 * TICKS_PER_INCH, y / 10 * TICKS_PER_INCH)     # Middle of the axle
        self.heading = math.radians(degrees)    # Counterclockwise
        self.wheels = (0, 0)            # Right and left speeds, in ticks per second
        self.handle_length = 0          # Like ROUTE_HANDLE, but for driving to a single point
        self.backwards = False
        self.route = []
        self.needs_route = False        # Whether to ask for more of the route when it runs low
        self.last_update = elapsed()
        self.last_status = 0.0
        self.outbox = sorted(options.send)      # (time to send, message)

    def send(self, message, delay=0.0):
        self.outbox.append((elapsed() + delay, message))
        self.outbox.sort()

    def answer(self, message):
        """Return the reply to a message from the PC."""
        if message[0] == START_REQUEST:
            return bytes([START_ACK])
        if message[0] != POLL:
            self.obey(chr(message[0]), message[1:])
            return bytes([ACK])

        now = elapsed()
        if self.outbox and self.outbox[0][0] <= now:
            reply = self.outbox.pop(0)[1]
            log(f'sent {reply[:1]!r} {reply[1:].hex()}')
            return reply
        if now - self.last_status >= STATUS_INTERVAL:
            self.last_status = now
            self.move()
            return self.status()
        return bytes([ACK])

    # Commands from the PC, from RRRSrv/RRRConst.h

    def obey(self, command, data):
        if self.options.verbose:
            log(f'command {command!r} {data.hex()}')

        if command == 'A':
            self.add_route(data)
        elif command == 'S':
            self.stop()
            log('stopped')
        elif command == 'v':
            self.drive_to(struct.unpack_from('<ii', data))
        elif command == 'V':
            self.move()
            self.route.clear()
            self.wheels = struct.unpack_from('<hh', data)
            log(f'wheel speeds {self.wheels}')
        elif command in 'Ht':
            self.stop()
            self.heading = to_radians(*struct.unpack_from('<h', data))
            log(f'turned to {math.degrees(self.heading):.0f} degrees')
        elif command in 'WZz':
            self.check_in(command, data)
        elif command == 'G':
            self.play_tune(data)
        elif command == 'p':
            self.position = struct.unpack_from('<ii', data)
        elif command == 'h':
            self.heading = to_radians(*struct.unpack_from('<h', data))
        elif command == 'j':
            dx, dy = struct.unpack_from('<ii', data)
            self.position = (self.position[0] + dx, self.position[1] + dy)
        elif command == 'J':
            self.heading += to_radians(*struct.unpack_from('<h', data))
        elif command == 'L':
            self.handle_length, = struct.unpack_from('<h', data)
        elif command == 'F':
            self.backwards = bool(data[0])
        elif command == 'r' and self.options.revision is not None:
            self.send(b't' + struct.pack('<i', self.options.revision))

    def stop(self):
        self.move()
        self.route.clear()
        self.wheels = (0, 0)

    def add_route(self, data):
        """Add points to the route.  All but the first are relative to the one before."""
        clear, count = data[0], data[1]
        if clear:
            self.stop()
        if not count:
            return
        log(f'told to drive ({count} points)')
        x, y = struct.unpack_from('<ii', data, 2)
        self.route.append((x, y))
        for dx, dy in struct.iter_unpack('bb', data[10:8 + 2 * count]):
            x, y = x + dx, y + dy
            self.route.append((x, y))
        self.wheels = (0, 0)
        self.needs_route = True

    def drive_to(self, point):
        """Go straight to a point, without imitating the journey."""
        self.stop()
        log('told to drive to a point' + (' backwards' if self.backwards else ''))
        self.heading = math.atan2(point[1] - self.position[1], point[0] - self.position[0])
        handle = self.handle_length
        if self.backwards:
            self.heading += math.pi
            handle = -handle
        self.position = self.ahead(point, -handle)

    def check_in(self, command, data):
        """Square up to a wall (W), or find a calibration point (Z) or home base (z)."""
        self.stop()
        if self.options.no_wall:
            log(f'checking in ({command}), but never finds the wall')
            return
        if command == 'W':
            heading, = struct.unpack_from('<h', data)
        else:
            x, y, heading = struct.unpack_from('<iih', data)
            self.position = (x, y)
        self.heading = to_radians(heading)
        log(f'checked in ({command})')
        self.send_task_complete(CHECK_IN_TIME)

    def play_tune(self, data):
        notes = list(struct.iter_unpack('<hh', data[3:]))
        log(f'got {len(notes)} notes')
        if any(frequency == -1 for frequency, duration in notes):
            self.send_task_complete()
        elif notes:
            self.send(b'X')             # Ask for more notes

    def send_task_complete(self, delay=0.0):
        self.send(b'r\0' + self.packed_position(), delay)

    # Movement

    def move(self):
        now = elapsed()
        seconds = now - self.last_update
        self.last_update = now
        if self.route:
            x, y = self.route.pop(0)
            if math.dist((x, y), self.position) > 1:
                self.heading = math.atan2(y - self.position[1], x - self.position[0])
            self.position = self.ahead((x, y), -ROUTE_HANDLE)
            if len(self.route) < ROUTE_LOW and self.needs_route:
                self.needs_route = False
                self.send(b's')
            if not self.route:
                log(f'reached ({x * 10 / TICKS_PER_INCH:.0f}, {y * 10 / TICKS_PER_INCH:.0f})')
        else:
            right, left = self.wheels
            self.heading += (right - left) / WIDTH * seconds
            self.position = self.ahead(self.position, (right + left) / 2 * seconds)

    def ahead(self, point, distance):
        """Return the point this distance ahead, in the direction the robot is facing."""
        return (point[0] + distance * math.cos(self.heading),
                point[1] + distance * math.sin(self.heading))

    def packed_position(self):
        x, y = self.position
        return struct.pack('<iiH', round(x), round(y), from_radians(self.heading))

    def status(self):
        velocities, currents, volume = b'\0\0', b'\0', b'\0'
        charge = struct.pack('<H', self.options.charge << 10)
        battery = bytes([self.options.battery])
        return b'Q' + self.packed_position() + velocities + battery + currents + charge + volume


class Port:
    """A serial port, linked from /tmp/ser_<name>.  Wine is told to use that as the COM port."""

    def __init__(self, spec):
        match = re.fullmatch(r'(COM\d+)(?:@([\d.]+))?(?:-([\d.]+))?(!)?', spec)
        if not match:
            raise argparse.ArgumentTypeError(f'{spec!r} is not like COM1, COM1@10, COM1-30, COM1!')
        name, appears, unplugged, silent = match.groups()
        self.name = name
        self.path = f'/tmp/ser_{name}'
        self.appears = float(appears or 0)
        self.unplugged = float(unplugged or math.inf)
        self.silent = bool(silent)
        self.master = self.slave = None
        self.buffer = b''

    def update(self):
        """Plug in or unplug the port if it is time to."""
        due = self.appears <= elapsed() < self.unplugged
        if due and self.master is None:
            self.plug_in()
        elif not due and self.master is not None:
            self.unplug()

    def plug_in(self):
        self.master, self.slave = pty.openpty()
        tty.setraw(self.slave)
        if os.path.islink(self.path):
            os.unlink(self.path)
        os.symlink(os.ttyname(self.slave), self.path)
        log(f'{self.name} available')

    def unplug(self):
        os.unlink(self.path)
        os.close(self.slave)
        os.close(self.master)
        self.master = self.slave = None
        log(f'{self.name} unplugged')

    def read_messages(self):
        """Return the complete messages that have arrived."""
        self.buffer += os.read(self.master, 4096)
        *frames, self.buffer = self.buffer.split(ETX)
        # Anything before the last STX is padding or a damaged message
        messages = [decode(frame.rpartition(STX)[2]) for frame in frames]
        return [message for message in messages if message]

    def service(self, robot):
        for address, number, message in self.read_messages():
            if message[0] == START_REQUEST:
                log(f'{self.name} contacted robot {address}')
            if not self.silent:
                os.write(self.master, encode(address, number, robot.answer(message)))


def start_position(text):
    values = [float(value) for value in text.split(',')]
    if len(values) == 2:
        values.append(0.0)
    x, y, degrees = values
    return x, y, degrees


def timed_message(text):
    seconds, _, message = text.partition(':')
    if not message:
        raise ValueError
    return float(seconds), bytes.fromhex(message)


def parse_arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ports', nargs='+', type=Port, metavar='PORT',
                        help='COM1, COM1@10 to appear after 10 seconds, COM1-30 to be unplugged '
                             'after 30 seconds, or COM1! to never answer')
    parser.add_argument('--start', type=start_position, default=(0.0, 0.0, 0.0),
                        metavar='X,Y[,DEGREES]',
                        help='starting position, in tenths of an inch, and heading')
    parser.add_argument('--battery', type=int, default=128, choices=range(256), metavar='0-255',
                        help='battery reading')
    parser.add_argument('--charge', type=int, default=0, choices=range(4), metavar='0-3',
                        help='charge state; 1 and 2 mean on the charger')
    parser.add_argument('--revision', type=int, help='software revision to report')
    parser.add_argument('--no-wall', action='store_true', help='never finish a check-in')
    parser.add_argument('--send', type=timed_message, action='append', default=[],
                        metavar='SECONDS:HEX', help='send a message at this time; can be repeated')
    parser.add_argument('--verbose', action='store_true', help='log every command')
    return parser.parse_args()


def main():
    options = parse_arguments()
    robot = Robot(options)
    try:
        while True:
            for port in options.ports:
                port.update()
            plugged_in = {port.master: port for port in options.ports if port.master is not None}
            for master in select.select(plugged_in, [], [], 0.05)[0]:
                plugged_in[master].service(robot)
    except KeyboardInterrupt:
        pass
    finally:
        for port in options.ports:
            if port.master is not None:
                port.unplug()


if __name__ == '__main__':
    main()
