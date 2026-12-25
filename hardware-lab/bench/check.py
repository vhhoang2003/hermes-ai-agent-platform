"""Offline fixtures only; no claim of RTL, physical CDC or STA signoff."""
from random import Random
from collections import deque
from pathlib import Path
from hashlib import sha256
from subprocess import check_output
import re

def gray(n): return n ^ (n >> 1)

def dual_clock(wp,rp):
    # Depth 8, pointers mod 16, 2 destination stages. Coincident edges sample old values.
    q=deque(); mem=[None]*8; w=r=a=b=c=d=0; rng=Random(43); sent=got=0
    for t in range(6000):
        ow,orr=w,r
        if t%wp==0:
            if t<5000 and rng.randrange(4) and gray(w)!=(b^12):
                assert len(q)<8
                mem[w%8]=sent; q.append(sent); sent+=1; w=(w+1)%16
            a,b=gray(orr),a
        if t%rp==0:
            if (t>=5000 or rng.randrange(3)) and gray(r)!=d:
                assert q and q.popleft()==mem[r%8]
                got+=1; r=(r+1)%16
            c,d=gray(ow),c
    assert not q and sent==got and got>100
    print('model',wp,rp,got)

def fixtures():
    for i in range(16):
        assert (gray(i)^gray((i+1)%16)).bit_count()==1
        assert gray((i+8)%16)==gray(i)^12
    for pair in [(3,7),(11,4),(5,5)]: dual_clock(*pair)
    s=0
    for reset_n, expected in zip([0,1,1,1,0,1,1],[0,0,1,1,0,0,1]):
        s=((s<<1)|1)&3 if reset_n else 0
        assert s>>1==expected
    # Simplified report fixtures, not tool output.
    report='setup required=4.0 arrival=4.22\nhold required=0.35 arrival=0.28'
    slack=[]
    for kind,req,arr in re.findall(r'(setup|hold) required=([.0-9]+) arrival=([.0-9]+)',report):
        slack.append(round((float(req)-float(arr))*(1 if kind=='setup' else -1),3))
    assert slack==[-0.22,-0.07]
    def area(row):
        lut,ram,ff=map(int,re.fullmatch(r'LUT=(\d+) RAM=(\d+) FF=(\d+)',row).groups())
        return lut,ram,ff
    a,b=map(area,['LUT=210 RAM=0 FF=1024','LUT=35 RAM=1 FF=24'])
    assert b[0]<a[0] and b[1]>a[1] and b[2]<a[2]
    print('PASS reset, synthetic setup/hold and resource tradeoff')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions required')
    fixtures()
    for line in Path('baseline.sha256').read_text().splitlines():
        h,f=line.split(); assert sha256(Path(f).read_bytes()).hexdigest()==h, f
    for seed in (1,17,43,101):
        out=check_output(['./sim1/Vtb',f'+verilator+seed+{seed}'],timeout=10,text=True)
        assert 'PASS sends=' in out
        print(seed,out.splitlines()[0])
