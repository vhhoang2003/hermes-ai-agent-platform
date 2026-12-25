import cocotb
from cocotb.triggers import Timer
from random import Random
from collections import deque

@cocotb.test()
async def stream(dut):
    rng=Random(42); q=deque(); pending=None
    for i in range(520):
        dut.clk.value=0
        dut.rst.value=int(i==0)
        if pending is None and 0<i<510 and rng.randrange(2): pending=i%256
        dut.din.value=pending or 0
        dut.push.value=int(pending is not None)
        take=i>=510 or rng.randrange(2)
        dut.pop.value=int(take)
        await Timer(5,units='ns')
        if i:
            space=len(q)<4
            assert int(dut.ready.value)==space and int(dut.valid.value)==bool(q)
            if q:
                assert int(dut.dout.value)==q[0]
                if take: q.popleft()
            if pending is not None and space:
                q.append(pending); pending=None
        dut.clk.value=1
        await Timer(5,units='ns')
    assert not q and pending is None
