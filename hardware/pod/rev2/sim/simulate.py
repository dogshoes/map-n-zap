"""Circuit simulation of the pod, wired from the pins and nets in the saved KiCad board.

Run with sim/simulate.sh. The ICs and radio modules are simplified models built from
datasheet figures, so this tests the wiring and part values, not the real chips.
"""
import math, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import pcbnew

BOARD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../kicad/cye_radio_pod_rev2.kicad_pcb')
BIT = 1 / 19200
POLL = [0xFF, 0xFF, 0x02, 0x01, 0x0A, 0x01, 0x5C, 0xA3, 0x03, 0xFF]   # shape of a short message
STRESS = [0xFF] * 10                                                  # fewest low bits possible
T_POLL, T_STRESS, T_REPLY, T_END = 12e-3, 24e-3, 37e-3, 43e-3
FRAME = len(POLL) * 10 * BIT
# 74AC14 input thresholds near 5 V (rising, falling), interpolated from the TI table
VT = {'min': (1.55, 1.0), 'typ': (2.9, 1.6), 'max': (3.55, 2.05)}


def board_pins():
    b = pcbnew.LoadBoard(BOARD)
    return {p.GetParentFootprint().GetReference() + '.' + p.GetNumber(): p.GetNetname().lstrip('/')
            for p in b.GetPads() if p.GetNumber()}


def bits(data):
    return [v for d in data for v in [0] + [d >> i & 1 for i in range(8)] + [1]]


def pwl(frames, idle, one, zero, edge=1e-6):
    pts, level = [(0, idle)], idle
    for t0, data in frames:
        for i, v in enumerate(bits(data)):
            new = one if v else zero
            if new != level:
                t = t0 + i * BIT
                pts += [(t, level), (t + edge, new)]
                level = new
    return 'PWL(' + ' '.join(f'{t:.9g} {v}' for t, v in pts) + ')'


def deck(pins, out, c14=100e-9, vt='typ', vin=9.0):
    def n(p):
        net = pins.get(p, '')
        if net == 'GND':
            return '0'
        return ('n_' + net if net else 'nc_' + p).replace('+', 'p').replace('-', 'm').replace('.', '_').lower()
    hi, lo = VT[vt]
    L = ['* pod', '.options method=gear reltol=2e-3 rshunt=1e11 itl4=100 abstol=1e-9 vntol=1e-5',
         '.model d1n4148 d(is=2.5n rs=0.57 n=1.75 cjo=4p tt=6n)']
    add = L.append
    V = lambda k: '0' if k == '0' else f'V({k})'

    def switch(name, a, b, on, ron, soft=.05):   # smooth switch, closed while "on" is positive
        add(f'B{name} {a} {b} I=({V(a)}-{V(b)})*{1/ron:.6g}*0.5*(1+tanh(({on})/{soft}))')
    # adapter and regulator
    add(f'Vps padj 0 PWL(0 0 1m {vin})'); add(f'Rps padj {n("P2.1")} 3')
    add(f'Breg reg 0 V=min(5,max(0,V({n("VR1.3")})-1.7))'); add('Vis reg regs 0'); add(f'Rreg regs {n("VR1.1")} 0.3')
    add(f'Breg2 {n("VR1.3")} 0 I=i(Vis)+0.002*(1+tanh((V({n("VR1.3")})-2)/0.3))')
    # passives
    for r, v in (('R1', 13e3), ('R2', 20e3), ('R3', 27e3), ('FIL1', 1), ('FIL2', 1)):
        add(f'R{r} {n(r+".1")} {n(r+".2")} {v}')
    for c, v in dict(C1=1e-7, C4=1e-7, C15=1e-7, C2=1e-7, C3=22e-6, C5=1e-6, C6=1e-6, C7=1e-6, C8=1e-6,
                     C9=1e-9, C10=1e-9, C14=c14).items():
        add(f'R{c} {n(c+".1")} x{c} 0.5'); add(f'C{c} x{c} {n(c+".2")} {v}')
    add(f'D1 {n("D1.2")} {n("D1.1")} d1n4148')
    # MAX232: a real switched charge pump, driver 1 and receiver 1
    u = lambda k: n(f'U1.{k}')
    add('Va pa 0 PULSE(0 5 0 50n 50n 3.4u 7.2u)'); add('Vb pb 0 PULSE(0 5 3.6u 50n 50n 3.4u 7.2u)')
    for i, (a, b, ph) in enumerate(((1, 16, 'pa'), (3, 15, 'pa'), (4, 2, 'pa'), (5, 15, 'pa'),
                                    (3, 16, 'pb'), (1, 2, 'pb'), (4, 15, 'pb'), (5, 6, 'pb'))):
        switch(f'p{i}', u(a), u(b), f'V({ph})-2.5', 20, .4)
    add(f'Rt1 {u(16)} {u(11)} 400k'); switch('t1h', u(2), u(14), f'1.4-{V(u(11))}', 300); switch('t1l', u(6), u(14), f'{V(u(11))}-1.4', 300)
    add(f'Rin232 {u(13)} 0 5k'); switch('r1l', u(12), u(15), f'{V(u(13))}-1.55', 150)
    switch('r1h', u(16), u(12), f'1.55-{V(u(13))}', 150)
    # LMV321: 1 V/us slew, 1 MHz bandwidth, output limited to the supply
    add(f'Bop 0 opx I=max(-1e-6,min(1e-6,6.28e-6*(V({n("U2.1")})-V({n("U2.3")}))))'); add('Cop opx 0 1p'); add('Rop opx 0 1e11')
    add(f'Bop2 opy 0 V=min(max(V(opx),0.01),V({n("U2.5")})-0.01)'); add(f'Rop2 opy {n("U2.4")} 50')
    # 74AC14 gates 1 and 6
    for a, y in ((1, 2), (13, 12)):
        i, o = n(f'U4.{a}'), n(f'U4.{y}')
        # hysteresis: the threshold is the rising one while the output is high, the falling one while low
        add(f'Bg{a} g{a} 0 I=(V(g{a})-0.5*(1+tanh(({lo}+{hi-lo}*V(g{a})-{V(i)})/0.05)))/1k'); add(f'Cgg{a} g{a} 0 100p')
        switch(f'g{a}h', n('U4.14'), o, f'V(g{a})-0.5', 25, .1); switch(f'g{a}l', o, n('U4.7'), f'0.5-V(g{a})', 25, .1)
        add(f'Cg{a} {i} 0 5p'); add(f'Rg{a} {i} 0 100meg'); add(f'Cy{a} {o} 0 10p')
    # radio modules: supply load, power-down input, data pins
    add(f'Rtp {n("J1.8")} {n("J1.7")} 470k'); switch('tx', n('J1.8'), '0', f'{V(n("J1.7"))}-1.8', 333, .2)
    add(f'Rtd {n("J1.10")} tdx 18k'); add('Ctd tdx 0 1800p')
    add(f'Rrp {n("J4.16")} {n("J4.13")} 470k'); switch('rx', n('J4.16'), '0', f'{V(n("J4.13"))}-1.8', 238, .2)
    add('V3 v3 0 3'); switch('rd', 'v3', n('J4.18'), f'{V(n("J4.13"))}-1.8', 4700, .2)
    add(f'Vair air 0 {pwl([(T_REPLY, POLL)], 0, 0, 5)}'); switch('rl', n('J4.18'), '0', 'V(air)-2.5', 100, .3); add(f'Crd {n("J4.18")} 0 20p')
    # PC serial port: +/-8 V driver, 3k worst-case receiver load
    add(f'Vpc pc 0 {pwl([(T_POLL, POLL), (T_STRESS, STRESS)], -8, -8, 8, 3e-6)}')
    add(f'Rpc pc {n("P1.2")} 300'); add(f'Rpcl {n("P1.1")} 0 3k')
    sig = dict(v5=n('U1.16'), vp=u(2), vm=u(6), key=n('U4.1'), txpdn=n('J1.7'), rxpdn=n('J4.13'), c1=n('U3.6'), c2=n('U3.4'),
               td=n('J1.10'), t1in=u(11), out=n('P1.1'))
    expr = ' '.join(f'v({s})' if s != '0' else 'v(gz)' for s in sig.values())
    L += ['Vgz gz 0 0', '.tran 1u %g 0 %s' % (T_END, '0.5u'), '.control', 'save ' + expr + ' i(Vis)', 'run', 'set wr_singlescale', 'option numdgt=5',
          f'wrdata {out} {expr} i(Vis)', 'quit', '.endc', '.end']
    return '\n'.join(L), list(sig) + ['ireg']


def simulate(pins, **kw):
    with tempfile.TemporaryDirectory() as d:
        s, names = deck(pins, d + '/o', **kw)
        open(d + '/p.cir', 'w').write(s)
        r = subprocess.run(['ngspice', '-b', d + '/p.cir'], capture_output=True, text=True, timeout=50)
        f = d + '/o.data' if os.path.exists(d + '/o.data') else d + '/o'
        if not os.path.exists(f):
            return None, (r.stdout + r.stderr)[-600:]
        rows = [list(map(float, l.split())) for l in open(f) if l.strip()]
    if rows[-1][0] < T_END * .999:
        return None, 'stopped early'
    return {k: [x[i] for x in rows] for i, k in enumerate(['t'] + names)}, ''


def analyse(w):
    t = w['t']
    import bisect
    ix = lambda x: min(bisect.bisect_left(t, x), len(t) - 1)
    at = lambda k, x: w[k][ix(x)]
    span = lambda k, a, b: w[k][ix(a):ix(b)]
    res, info = {}, {}
    v5 = span('v5', 8e-3, T_END); info['5V'] = (min(v5), max(v5)); info['I'] = max(span('ireg', 8e-3, T_END)) * 1e3
    res['5 V rail'] = 4.75 <= min(v5) and max(v5) <= 5.25 and info['I'] < 100
    info['V+'], info['V-'] = min(span('vp', 8e-3, T_END)), max(span('vm', 8e-3, T_END))
    hmin, lmax, lows = 9, 0, []
    for t0, data in ((T_POLL, POLL), (T_STRESS, STRESS)):
        for i, v in enumerate(bits(data)):
            x = at('td', t0 + (i + .5) * BIT)
            if v: hmin = min(hmin, x)
            else: lows.append(x)
    # The first low bit of a message also has to empty C14, so it is reported separately.
    info['first low'] = lows[0]; lmax = max(lows[1:-10]); info['data'] = (hmin, lmax)
    res['transmit data 0/3 V'] = 2.8 <= hmin <= 3.3 and lmax < .4
    idle = [at('txpdn', x) for x in (11.5e-3, T_REPLY - .2e-3, T_REPLY + 3e-3)]
    res['idle = receive'] = max(idle) < .5 and min(at('rxpdn', x) for x in (11.5e-3, T_REPLY - .2e-3, T_REPLY + 3e-3)) > 4
    keyed = True; holds = []
    for t0 in (T_POLL, T_STRESS):
        a = next((x for x, v in zip(t[ix(t0):], w['txpdn'][ix(t0):]) if v > 2.5), None)
        info['key delay us'] = (a - t0) * 1e6 if a else None
        keyed &= a is not None and a - t0 < 1e-4 and min(span('txpdn', t0 + 1e-4, t0 + FRAME)) > 2.5
        b = next((x for x, v in zip(t[ix(t0 + FRAME):], w['txpdn'][ix(t0 + FRAME):]) if v < 2.5), None)
        holds.append((b - t0 - FRAME) * 1e3 if b else None)
    info['hold ms'] = holds[0]; res['keyed for whole message'] = keyed
    both = sum(b - a for a, b, x, y in zip(t[ix(8e-3):], t[ix(8e-3) + 1:], w['txpdn'][ix(8e-3):], w['rxpdn'][ix(8e-3):]) if x > 2.5 and y > 2.5)
    res['radios never both on'] = both < 2e-6
    d = [at('c1', x) - at('c2', x) for x in (T_POLL + 2e-3, T_REPLY + 2e-3)]
    res['antenna switch'] = d[0] > 2.7 and d[1] < -2.7 and max(map(abs, d)) < 5.3
    good = True; swing = []
    for i, v in enumerate(bits(POLL)):
        x = at('out', T_REPLY + (i + .5) * BIT); swing.append(abs(x)); good &= (x < -5) if v else (x > 5)
    info['RS-232 out'] = min(swing); res['reply reaches PC'] = good
    info['startup tx ms'] = sum(b - a for a, b, x in zip(t, t[1:], w['txpdn']) if a < 8e-3 and x > 2.5) * 1e3
    return res, info


def run_job(j):
    w, err = simulate(j[1], **j[2])
    return (analyse(w) if w else None), err


def rf_path():
    """903 MHz loss through the coupling capacitors, traces and U3, using lengths from the board."""
    b = pcbnew.LoadBoard(BOARD); mm = {}
    for t in b.GetTracks():
        if t.GetClass() != 'PCB_VIA': mm[t.GetNetname()] = mm.get(t.GetNetname(), 0) + pcbnew.ToMM(t.GetLength())
    w = 2 * math.pi * 903.37e6
    line = lambda net: mm.get(net, 0) * 1e-3 * math.sqrt(3.4) / 2.998e8
    def mul(p, q): return [[sum(p[i][k] * q[k][j] for k in (0, 1)) for j in (0, 1)] for i in (0, 1)]
    def series(z): return [[1, z], [0, 1]]
    def tl(net, z0=78):
        th = w * line(net); return [[math.cos(th), 1j * z0 * math.sin(th)], [1j * math.sin(th) / z0, math.cos(th)]]
    def loss(chain):
        m = [[1, 0], [0, 1]]
        for c in chain: m = mul(m, c)
        s21 = 2 / (m[0][0] + m[0][1] / 50 + m[1][0] * 50 + m[1][1]); return -20 * math.log10(abs(s21))
    for c in (10e-12, 51e-12, 100e-12, 1e-9):
        z = series(1 / (1j * w * c) + 1j * w * .8e-9)
        v = [loss([tl(a), z, tl(d), series(6), tl('ANT_SW'), z, tl('ANT')]) for a, d in (('TX_RF', 'TX_SW'), ('RX_RF', 'RX_SW'))]
        print(f'  coupling capacitors {c*1e12:.0f} pF: transmit loss {v[0]:.1f} dB, receive loss {v[1]:.1f} dB')
    print('  trace lengths, mm:', {k: round(mm.get(k, 0), 1) for k in ('TX_RF', 'TX_SW', 'RX_RF', 'RX_SW', 'ANT_SW', 'ANT')})


def main():
    P = board_pins()
    def swap(*ab):
        q = dict(P)
        for a, b in ab: q[a], q[b] = P[b], P[a]
        return q
    def setp(**kw):
        q = dict(P); q.update({k.replace('_', '.'): v for k, v in kw.items()}); return q
    jobs = [('nominal', P, {})]
    jobs += [(f'C14 {c*1e9:.0f} nF, 74AC14 {v}', P, dict(c14=c, vt=v)) for c in (10e-9, 22e-9, 47e-9, 100e-9, 220e-9) for v in VT]
    jobs += [('16.5 V adapter', P, dict(vin=16.5))]
    n0 = len(jobs)
    jobs += [('D1 reversed', swap(('D1.1', 'D1.2')), {}), ('U1 pins 11/12 swapped', swap(('U1.11', 'U1.12')), {}),
             ('P1 pins 1/2 swapped', swap(('P1.1', 'P1.2')), {}), ('R1/R2 swapped', None, {}),
             ('U4.13 not joined to U4.2', setp(U4_13=''), {}), ('J4.13 wired to TX_EN', setp(J4_13='TX_EN'), {}),
             ('U3 pins 4/6 swapped', swap(('U3.4', 'U3.6')), {}), ('J1.7 open', setp(J1_7=''), {}),
             ('J4.13 open (receiver always on)', setp(J4_13=''), {}), ('C5 returned to ground', setp(C5_2='GND'), {}),
             ('J4.18 not joined to U1.11', setp(J4_18=''), {})]
    # swapping the parts, not the pins: R1 in R2's place
    jobs = [(a, setp(**{'R1_1': P['R2.1'], 'R1_2': P['R2.2'], 'R2_1': P['R1.1'], 'R2_2': P['R1.2']}) if b is None else b, c) for a, b, c in jobs]
    with ProcessPoolExecutor(min(len(jobs), max(2, (os.cpu_count() or 4) - 2))) as ex:
        R = list(ex.map(run_job, jobs))
    for i, ((name, _, _), (res, err)) in enumerate(zip(jobs, R)):
        if i == n0: print('\nDeliberate wiring faults')
        if not res: print(f'{name:34} NO RESULT {err}'); continue
        r, f = res; bad = [k for k, v in r.items() if not v]
        h = f['hold ms']
        print(f'{name:34} {"pass" if not bad else "FAIL: " + ", ".join(bad)}   [hold {h if h is None else round(h, 2)} ms]')
        if i == 0 or name.startswith('16.5'):
            print('   ', {k: ([round(x, 2) for x in v] if isinstance(v, tuple) else v if v is None else round(v, 2)) for k, v in f.items()})
    print('\nAntenna path at 903 MHz (U3 taken as 6 ohm)')
    rf_path()


main()
