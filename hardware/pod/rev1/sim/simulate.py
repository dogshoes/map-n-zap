"""Circuit simulation of the rev 1 pod, wired from the pins and nets in the saved KiCad board.

Run with sim/simulate.sh. The ICs and radio modules are simplified models built from
datasheet figures, so this tests the wiring and part values, not the real chips.
The PC keys the transmitter with DTR: line low (-8 V) = transmit, line high (+8 V) = receive.
"""
import bisect, os, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor
import pcbnew

BOARD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../kicad/cye_robot_base_rev1.kicad_pcb')
POLL = [0xFF, 0xFF, 0x02, 0x01, 0x0A, 0x01, 0x5C, 0xA3, 0x03, 0xFF]   # shape of a short message
T_MSG, DTR_ON, DTR_OFF = 12e-3, 3e-3, 10e-3                           # DTRONDELAY=3, DTROFFDELAY=10


def board_pins():
    b = pcbnew.LoadBoard(BOARD)
    return {p.GetParentFootprint().GetReference() + '.' + p.GetNumber(): p.GetNetname().lstrip('/')
            for p in b.GetPads() if p.GetNumber()}


def bits(data):
    return [v for d in data for v in [0] + [d >> i & 1 for i in range(8)] + [1]]


def pwl(frames, idle, one, zero, bit, edge=1e-6):
    pts, level = [(0, idle)], idle
    for t0, data in frames:
        for i, v in enumerate(bits(data)):
            new = one if v else zero
            if new != level:
                t = t0 + i * bit
                pts += [(t, level), (t + edge, new)]
                level = new
    return 'PWL(' + ' '.join(f'{t:.9g} {v}' for t, v in pts) + ')'


def times(baud):
    end = T_MSG + len(POLL) * 10 / baud          # message end, then DTR off, then the robot replies
    return end, end + DTR_OFF, end + DTR_OFF + 3e-3, end + DTR_OFF + 3e-3 + len(POLL) * 10 / baud + 1e-3


def deck(pins, out, vin=9.0, baud=9600, dtr=True):
    bit = 1 / baud; m_end, t_off, t_reply, t_end = times(baud)

    def n(p):
        net = pins.get(p, '')
        if net == 'GND':
            return '0'
        return ('n_' + net if net else 'nc_' + p).replace('+', 'p').replace('-', 'm').replace('.', '_').lower()
    L = ['* pod', '.options method=gear reltol=2e-3 rshunt=1e11 itl4=100 abstol=1e-9 vntol=1e-5']
    add = L.append
    V = lambda k: '0' if k == '0' else f'V({k})'

    def switch(name, a, b, on, ron, soft=.05):   # smooth switch, closed while "on" is positive
        add(f'B{name} {a} {b} I=({V(a)}-{V(b)})*{1/ron:.6g}*0.5*(1+tanh(({on})/{soft}))')
    # adapter and regulator
    add(f'Vps padj 0 PWL(0 0 1m {vin})'); add(f'Rps padj {n("P1.5")} 3')
    add(f'Breg reg 0 V=min(5,max(0,V({n("VR1.3")})-1.7))'); add('Vis reg regs 0'); add(f'Rreg regs {n("VR1.1")} 0.3')
    add(f'Breg2 {n("VR1.3")} 0 I=i(Vis)+0.002*(1+tanh((V({n("VR1.3")})-2)/0.3))')
    # passives
    for r, v in (('R1', 13e3), ('R2', 20e3), ('FIL1', .01), ('FIL2', .01), ('FIL3', .01)):
        add(f'R{r} {n(r+".1")} {n(r+".2")} {v}')
    for c, v in dict(C1=1e-7, C4=1e-7, C2=1e-7, C3=22e-6, C5=1e-6, C6=1e-6, C7=1e-6, C8=1e-6).items():
        add(f'R{c} {n(c+".1")} x{c} 0.5'); add(f'C{c} x{c} {n(c+".2")} {v}')
    # MAX232: a real switched charge pump, driver 1, receivers 1 and 2
    u = lambda k: n(f'U1.{k}')
    add('Va pa 0 PULSE(0 5 0 50n 50n 3.4u 7.2u)'); add('Vb pb 0 PULSE(0 5 3.6u 50n 50n 3.4u 7.2u)')
    for i, (a, b, ph) in enumerate(((1, 16, 'pa'), (3, 15, 'pa'), (4, 2, 'pa'), (5, 15, 'pa'),
                                    (3, 16, 'pb'), (1, 2, 'pb'), (4, 15, 'pb'), (5, 6, 'pb'))):
        switch(f'p{i}', u(a), u(b), f'V({ph})-2.5', 20, .4)
    add(f'Rt1 {u(16)} {u(11)} 400k'); switch('t1h', u(2), u(14), f'1.4-{V(u(11))}', 300); switch('t1l', u(6), u(14), f'{V(u(11))}-1.4', 300)
    for k, i, o in ((1, 13, 12), (2, 8, 9)):
        add(f'Rin{k} {u(i)} 0 5k'); switch(f'r{k}l', u(o), u(15), f'{V(u(i))}-1.55', 150); switch(f'r{k}h', u(16), u(o), f'1.55-{V(u(i))}', 150)
    # LMV321: 1 V/us slew, 1 MHz bandwidth, output limited to the supply
    add(f'Bop 0 opx I=max(-1e-6,min(1e-6,6.28e-6*(V({n("U2.1")})-V({n("U2.3")}))))'); add('Cop opx 0 1p'); add('Rop opx 0 1e11')
    add('Bwind opx 0 I=1e-3*(min(V(opx)+0.05,0)+max(V(opx)-5.05,0))')   # stop the model winding up past the supply
    add(f'Bop2 opy 0 V=min(max(V(opx),0.01),V({n("U2.5")})-0.01)'); add(f'Rop2 opy {n("U2.4")} 50')
    # radio modules: supply load, power-down input, data pins
    add(f'Rtp {n("J1.8")} {n("J1.7")} 470k'); switch('tx', n('J1.8'), '0', f'{V(n("J1.7"))}-1.8', 333, .2)
    add(f'Rtd {n("J1.10")} tdx 18k'); add('Ctd tdx 0 1800p')
    switch('rx', n('J4.16'), '0', f'{V(n("J4.13"))}-1.8', 238, .2); add(f'Rrp {n("J4.13")} 0 10meg')
    # the receiver also hears our own transmitter, because it is always on
    add('V3 v3 0 3'); add(f'Vair air 0 {pwl([(t_reply, POLL)], 0, 0, 5, bit)}')
    own = f'0.25*(1+tanh(({V(n("J1.7"))}-1.8)/.2))*(1+tanh((1.5-{V(n("J1.10"))})/.2))'
    add(f'Bown own 0 V={own}')
    switch('rd', 'v3', n('J4.18'), f'{V(n("J4.13"))}-1.8', 4700, .2); switch('rl', n('J4.18'), '0', 'max(V(air)-2.5,V(own)*5-2.5)', 100, .3); add(f'Crd {n("J4.18")} 0 20p')
    # PC serial port: +/-8 V drivers, 3k worst-case receiver load
    add(f'Vpc pc 0 {pwl([(T_MSG, POLL)], -8, -8, 8, bit, 3e-6)}'); add(f'Rpc pc {n("P1.2")} 300'); add(f'Rpcl {n("P1.1")} 0 3k')
    if dtr:
        a, z = T_MSG - DTR_ON, t_off
        add(f'Vdtr dtr 0 PWL(0 8 {a:.9g} 8 {a+3e-6:.9g} -8 {z:.9g} -8 {z+3e-6:.9g} 8)'); add(f'Rdtr dtr {n("P1.3")} 300')
    sig = dict(v5=n('U1.16'), vp=u(2), vm=u(6), txpdn=n('J1.7'), rxpdn=n('J4.13'), td=n('J1.10'), out=n('P1.1'), plate=n('J2.1'))
    expr = ' '.join(f'v({s})' if s != '0' else 'v(gz)' for s in sig.values())
    L += ['Vgz gz 0 0', '.tran 1u %g 0 0.5u' % t_end, '.control', 'save ' + expr + ' i(Vis)', 'run', 'set wr_singlescale', 'option numdgt=5',
          f'wrdata {out} {expr} i(Vis)', 'quit', '.endc', '.end']
    return '\n'.join(L), list(sig) + ['ireg']


def simulate(pins, **kw):
    with tempfile.TemporaryDirectory() as d:
        s, names = deck(pins, d + '/o', **kw)
        open(d + '/p.cir', 'w').write(s)
        r = subprocess.run(['ngspice', '-b', d + '/p.cir'], capture_output=True, text=True, timeout=90)
        f = d + '/o.data' if os.path.exists(d + '/o.data') else d + '/o'
        if not os.path.exists(f):
            return None, (r.stdout + r.stderr)[-600:]
        rows = [list(map(float, l.split())) for l in open(f) if l.strip()]
    if rows[-1][0] < times(kw.get('baud', 9600))[3] * .999:
        return None, 'stopped early'
    return {k: [x[i] for x in rows] for i, k in enumerate(['t'] + names)}, ''


def analyse(w, vin=9.0, baud=9600, dtr=True):
    t = w['t']; bit = 1 / baud; m_end, t_off, t_reply, t_end = times(baud)
    ix = lambda x: min(bisect.bisect_left(t, x), len(t) - 1)
    at = lambda k, x: w[k][ix(x)]
    span = lambda k, a, b: w[k][ix(a):ix(b)]
    res, info = {}, {}
    v5 = span('v5', 8e-3, t_end); info['5V'] = (min(v5), max(v5)); info['I mA'] = max(span('ireg', 8e-3, t_end)) * 1e3
    res['5 V rail'] = 4.75 <= min(v5) and max(v5) <= 5.25 and info['I mA'] < 100
    info['regulator W'] = (vin - 5) * info['I mA'] / 1e3
    info['V+'], info['V-'] = min(span('vp', 8e-3, t_end)), max(span('vm', 8e-3, t_end))
    x = [(v, at('td', T_MSG + (i + .5) * bit)) for i, v in enumerate(bits(POLL))]
    info['data'] = (min(b for a, b in x if a), max(b for a, b in x if not a))
    res['transmit data 0/3 V'] = 2.8 <= info['data'][0] <= 3.3 and info['data'][1] < .4
    res['transmitter off when idle'] = max(at('txpdn', q) for q in (8e-3, t_reply - .5e-3, t_end - .2e-3)) < .5
    on = T_MSG - DTR_ON
    a = next((q for q, v in zip(t[ix(on):], w['txpdn'][ix(on):]) if v > 2.5), None)
    b = next((q for q, v in zip(t[ix(t_off):], w['txpdn'][ix(t_off):]) if v < 2.5), None)
    info['on delay us'], info['off delay us'] = [(q - r) * 1e6 if q else None for q, r in ((a, on), (b, t_off))]
    res['transmitter on for whole message'] = min(span('txpdn', on + 1e-4, t_off)) > 2.5
    res['receiver always on'] = min(span('rxpdn', 8e-3, t_end)) > 4
    ok = lambda t0: all((y < -5) if v else (y > 5) for v, y in ((v, at('out', t0 + (i + .5) * bit)) for i, v in enumerate(bits(POLL))))
    res['reply reaches PC'] = ok(t_reply); info['PC hears its own message'] = ok(T_MSG)
    info['plate V'] = at('plate', t_end)
    return res, info


def run_job(j):
    w, err = simulate(j[1], **j[2])
    return (analyse(w, **j[2]) if w else None), err


def main():
    P = board_pins()
    def swap(*ab):
        q = dict(P)
        for a, b in ab: q[a], q[b] = P[b], P[a]
        return q
    def setp(**kw):
        q = dict(P); q.update({k.replace('_', '.'): v for k, v in kw.items()}); return q
    jobs = [('nominal, 9600 baud', P, {}), ('19200 baud', P, dict(baud=19200)), ('16.5 V adapter', P, dict(vin=16.5)), ('DTR wire not connected', P, dict(dtr=False))]
    n0 = len(jobs)
    jobs += [('U1 pins 11/12 swapped', swap(('U1.11', 'U1.12')), {}), ('U1 pins 8/9 swapped', swap(('U1.8', 'U1.9')), {}),
             ('P1 pins 1/2 swapped', swap(('P1.1', 'P1.2')), {}), ('P1 pins 2/3 swapped', swap(('P1.2', 'P1.3')), {}),
             ('R1/R2 swapped', setp(R1_1=P['R2.1'], R1_2=P['R2.2'], R2_1=P['R1.1'], R2_2=P['R1.2']), {}),
             ('J1.7 not joined to U1.9', setp(J1_7=''), {}), ('J4.13 wired to TX_EN', setp(J4_13='TX_EN'), {}),
             ('J4.18 not joined to U1.11', setp(J4_18=''), {}), ('U2 inputs swapped', swap(('U2.1', 'U2.3')), {}),
             ('U2 output not joined to J1.10', setp(J1_10=''), {}), ('VR1 in and out swapped', swap(('VR1.1', 'VR1.3')), {})]
    with ProcessPoolExecutor(min(len(jobs), max(2, (os.cpu_count() or 4) - 2))) as ex:
        R = list(ex.map(run_job, jobs))
    for i, ((name, _, _), (res, err)) in enumerate(zip(jobs, R)):
        if i == n0: print('\nDeliberate wiring faults')
        if not res: print(f'{name:34} NO RESULT {err}'); continue
        r, f = res; bad = [k for k, v in r.items() if not v]
        print(f'{name:34} {"pass" if not bad else "FAIL: " + ", ".join(bad)}')
        if i < n0:
            print('   ', {k: ([round(x, 2) for x in v] if isinstance(v, tuple) else round(v, 2) if isinstance(v, float) else v) for k, v in f.items()})


main()
