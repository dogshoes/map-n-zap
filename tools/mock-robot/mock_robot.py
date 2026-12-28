# Mock Cye robots on serial ports.  Usage: mock_robot.py seconds port[@delay][-unplug][!] ...  See README.md.
import os,pty,tty,time,select,sys
A=[0,0o140301,0o140601,0o500,0o141401,0o1700,0o1200,0o141101,0o143001,0o3300,0o3600,0o143501,0o2400,0o142701,0o142201,0o2100]
B=[0,0o146001,0o154001,0o12000,0o170001,0o36000,0o24000,0o162001,0o120001,0o66000,0o74000,0o132001,0o50000,0o116001,0o104001,0o43000]
def crc(d):
    c=0
    for b in d: t=(b^c)&255; c=(c>>8)^A[t&15]^B[t>>4]
    return c
def frame(addr,cmd,ack,extra=b''):
    d=bytes([addr<<4|2,(ack<<4)&255,cmd])+extra; c=crc(d); d+=bytes([c&255,c>>8]); o=b'\x02'
    for b in d: o+=b'\x1b\x1b' if b==27 else b'\x1b1' if b==2 else b'\x1b2' if b==3 else bytes([b])
    return o+b'\x03'
ODD=[x for x in os.environ.get('ODD','').split(',') if x]; T0=time.time(); sent=[0]
DRIVE=os.environ.get('DRIVE'); pos=[None,b'\0'*8,b'\0\0']; cnt=0
def unesc(b):
    o=bytearray(); i=0
    while i<len(b):
        if b[i]==27: i+=1; o.append({49:2,50:3}.get(b[i],27))
        else: o.append(b[i])
        i+=1
    return bytes(o)
rev=[0]; cal=[]; route=[]; cur=[tuple(round(float(v)*1.220187) for v in os.environ['START'].split(',')) if os.environ.get('START') else None,0.0]; ask=[0]; done=[0]; vel=[(0,0),time.time()]; cur[1]=float(os.environ.get('H0','0'))
def ev(s):
    import datetime; n=datetime.datetime.utcnow(); print(n.strftime('%M:%S.')+f'{n.microsecond//1000:03d} {s}',flush=True)
hit=[0]; HL=[122]; nH=[0]; hcf=[-39]; wall=[None]; TRUE=float(os.environ.get('TRUETICKS','1210'))
def phys(c,d,struct,math):
    if c==ord('c'): hcf[0]=struct.unpack('<h',d[:2])[0]
    if c==ord('L'): HL[0]=struct.unpack('<h',d[:2])[0]
    if c==ord('H'): cur[1]=(struct.unpack('<H',d[:2])[0]%1160)*2*math.pi/1160; nH[0]+=1
    if c==ord('a'): hit[0]=time.time()+.3
    if c==ord('v'):
        x,y=struct.unpack('<ii',d[:8]); s=1 if (x-cur[0][0])*math.cos(cur[1])+(y-cur[0][1])*math.sin(cur[1])>=0 else -1
        cur[0]=(x+(10-s*HL[0])*math.cos(cur[1]),y+(10-s*HL[0])*math.sin(cur[1]))
    if c==ord('W'):
        h=struct.unpack('<H',d[:2])[0]
        if wall[0] is None: wall[0]=h
        T=hcf[0]*1160/(1+hcf[0]); n=round((nH[0]-1)/4) if nH[0]>4 else 0; nH[0]=0
        off=n*1160*(TRUE/T-1); d=struct.pack('<H',round(wall[0]+off)%1160)+d[2:]; ev(f'ROBOT squares to the wall after {n} turns with factor {hcf[0]}: heading off by {off:.0f}')
        cal.append((c,d,time.time()))
def drive(c,d):
    """returns a full reply (cmd,payload) or None"""
    global cnt
    import struct,math
    if os.environ.get('LOGALL') and c not in (10,11,12): ev(f'ROBOT cmd {chr(c)!r} {d.hex()}')
    if os.environ.get('PHYS') and cur[0]: phys(c,d,struct,math)
    if c==ord('p') and not os.environ.get('START'): cur[0]=struct.unpack('<ii',d[:8])
    if c==ord('A'):
        purge,n=d[0],d[1]
        if n: ev(f'ROBOT TOLD TO DRIVE ({n} points)')
        if purge: route.clear()
        if n:
            x,y=struct.unpack('<ii',d[2:10]); L=[(x,y)]
            for i in range(n-1): x+=struct.unpack('b',d[10+2*i:11+2*i])[0]; y+=struct.unpack('b',d[11+2*i:12+2*i])[0]; L.append((x,y))
            route.extend(L); ask[0]=0
    if c in b'WZz' and os.environ.get('NOCAL'): ev(f'ROBOT check-in ({chr(c)}) started, no wall found')
    elif c in (b'Zz' if os.environ.get('PHYS') else b'WZz') and len(d)>=2: cal.append((c,d,time.time())); print(f'   robot asked to calibrate ({chr(c)}) {d.hex()}',flush=True)
    if c==ord('c'): ev(f'ROBOT got heading correction {struct.unpack("<h",d[:2])[0]}')
    if os.environ.get('VEL') and cur[0]:
        now=time.time(); w=vel[0]; cur[1]=(cur[1]+(w[0]-w[1])/1.22/155*(now-vel[1]))%(2*math.pi) if w!='t' else cur[1]; vel[1]=now
        if c==ord('V'): vel[0]=struct.unpack('<hh',d[:4]); ev(f'ROBOT heading {cur[1]:.2f} got wheel speeds {vel[0]}')
        if c==ord('S'): vel[0]=(0,0); ev(f'ROBOT heading {cur[1]:.2f} stopped')
        if c==ord('t'): vel[0]=(0,0); cur[1]=struct.unpack('<H',d[:2])[0]%1160*2*math.pi/1160; ev(f'ROBOT told to turn to {cur[1]:.2f}')
    if c==ord('G'):
        ev(f'ROBOT got notes {d.hex()}')
        if os.environ.get('TUNE'): ODD.append('58')
        if os.environ.get('TUNEEND') and b'\xff\xff' in d and cur[0]: ODD[:]=['7200'+struct.pack('<iiH',round(cur[0][0]),round(cur[0][1]),round((cur[1]%(2*math.pi))*1160/(2*math.pi))%1160).hex()]
    if c==ord('H') and os.environ.get('TURN'): route.clear(); cur[1]=struct.unpack('<H',d[:2])[0]%1160*2*math.pi/1160; ev(f'ROBOT turned to heading {cur[1]:.2f} ({d.hex()})')
    if c==ord('f'): ev(f'ROBOT got buzzer {int.from_bytes(d[:2],"little")}')
    if c==ord('S'): route.clear(); ev('ROBOT got stop')
    cnt+=1
    if ODD and c==10 and time.time()-T0>float(os.environ.get("ODDAT","22"))+(.1 if os.environ.get("TUNE") and sent[0]>1 else 2)*sent[0]: m=bytes.fromhex(ODD.pop(0)); sent[0]+=1; ev(f'ROBOT sends odd message {m!r}'); return m[0],m[1:]
    if c==ord('m') and os.environ.get('REV'): ev('ROBOT answers revision '+os.environ['REV']); rev[0]=1
    if rev[0] and c==10: rev[0]=0; return ord('t'),struct.pack('<i',int(os.environ['REV']))
    if c==10 and hit[0] and time.time()>hit[0]: hit[0]=0; ev('ROBOT reports hitting the wall'); return ord('O'),b'\x01\x01'
    if c!=10 or cnt%3: return None
    if cal and time.time()-cal[0][2]>.4 and cur[0]:
        k,dd,_=cal.pop(0)
        h=struct.unpack('<H',dd[:2])[0]%1160 if k==ord('W') else 0; cur[1]=h*2*math.pi/1160
        return ord('r'),b'\0'+struct.pack('<iiH',round(cur[0][0]-10*math.cos(cur[1])),round(cur[0][1]-10*math.sin(cur[1])),h)
    if route:
        p=route.pop(0)
        if cur[0] and p!=cur[0]: cur[1]=math.atan2(p[1]-cur[0][1],p[0]-cur[0][0])
        cur[0]=p; done[0]=time.time()
        if not route: print(f'   robot reached ({p[0]*10/12.20187:.0f},{p[1]*10/12.20187:.0f})',flush=True)
    if cur[0] is None: return None
    if len(route)<8 and time.time()-done[0]<1.5:
        ask[0]+=1
        if ask[0]%4==1: return ord('s'),b''
    h=round((cur[1]%(2*math.pi))*1160/(2*math.pi))%1160
    return ord('Q'),struct.pack('<iiH',round(cur[0][0]-10*math.cos(cur[1])),round(cur[0][1]-10*math.sin(cur[1])),h)+b'\0\0'+bytes([int(os.environ.get('BAT','128')) if time.time()-T0>float(os.environ.get('BATAT','0')) else 128])+b'\0'+(struct.pack('<HH',int(os.environ['CHG'])<<10,0) if os.environ.get('CHG') else b'')
class P:
    def __init__(s,spec):
        s.mute=spec.endswith('!'); spec=spec.rstrip('!'); s.gone=None
        if '-' in spec: spec,g=spec.split('-'); s.gone=float(g)
        s.name,_,d=spec.partition('@'); s.delay=float(d or 0); s.L='/tmp/ser_'+s.name if s.name!='COM5' else '/tmp/pfx/dosdevices/com5'; s.buf=b''; s.k={}; s.up=False
        if os.path.islink(s.L): os.unlink(s.L)
        s.m,s.s=pty.openpty(); tty.setraw(s.s)
ps=[P(x) for x in sys.argv[2:]]; t0=time.time(); sec=0
print('ready',flush=True)
while time.time()-t0<float(sys.argv[1]):
    t=time.time()-t0
    for p in ps:
        if not p.up and t>=p.delay and p.delay>=0 and not (p.gone and t>p.gone): os.symlink(os.ttyname(p.s),p.L); p.up=True; print(f'   robot t={t:4.1f} {p.name} available',flush=True); p.delay=0
        if p.up and p.gone and t>p.gone: os.unlink(p.L); os.close(p.s); os.close(p.m); p.up=False; p.m=None; print(f'   robot t={t:4.1f} {p.name} unplugged',flush=True)
    live=[p for p in ps if p.m]
    r=select.select([p.m for p in live],[],[],.05)[0]
    for p in live:
        if p.m not in r: continue
        try: p.buf+=os.read(p.m,999)
        except OSError: time.sleep(.02); continue
        while b'\x02' in p.buf and b'\x03' in p.buf[p.buf.index(b'\x02'):]:
            i=p.buf.index(b'\x02'); j=p.buf.index(b'\x03',i); f=unesc(p.buf[i+1:j]); p.buf=p.buf[j+1:]
            if len(f)<3: continue
            a=f[0]&15; n={10:'poll',11:'ISTRT',12:'ASTRT'}.get(f[2],repr(chr(f[2]))); p.k[(a,n)]=p.k.get((a,n),0)+1
            if p.mute: continue
            q=drive(f[2],f[3:-2]) if DRIVE else None
            if q: os.write(p.m,frame(a,q[0],f[1]&15,q[1])); continue
            os.write(p.m,frame(a,12 if f[2]==11 else 13,f[1]&15))
    if int(t)//2!=sec:
        sec=int(t)//2
        for p in ps:
            if p.k: print(f'   robot t={t:4.1f} {p.name} got '+', '.join(f'{n} x{c} for robot {a}' for (a,n),c in sorted(p.k.items())),flush=True); p.k={}
