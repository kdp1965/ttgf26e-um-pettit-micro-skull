# SPDX-FileCopyrightText: © 2026 Ken Pettit
# SPDX-License-Identifier: Apache-2.0
"""Every clock of uo_out against tools/skull.py's model: two frames and a
little more (the picture moves at the end of a frame), then a frame and more
going the other way with the picture inverted, a frame stopped, a frame
moving down only and one moving left only, then the VGA timing."""
import os
import sys

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import skull  # noqa: E402

FRAME = 800 * 525


@cocotb.test()
async def test_skull(dut):
    cocotb.start_soon(Clock(dut.clk, 40, unit="ns").start())
    dut.ui_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 5)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1

    m = skull.Model()
    bad = 0
    n = 0
    hs = []                      # clocks at which HSYNC and VSYNC fall
    vs = []
    last = 0x88
    white = 0
    for ui, clocks in ((0, 2 * FRAME + 5000), (0x13, FRAME + 3000), (0x0C, FRAME), (0x06, FRAME), (0x09, FRAME + 5000)):
        dut.ui_in.value = ui
        for _ in range(clocks):
            await FallingEdge(dut.clk)
            want = m.step(ui)
            got = int(dut.uo_out.value)
            if got != want:
                bad += 1
                if bad <= 10:
                    dut._log.error("clock %d: uo_out %02x, model %02x" % (n, got, want))
            if last & 0x80 and not got & 0x80:
                hs.append(n)
            if last & 0x08 and not got & 0x08:
                vs.append(n)
            white += 1 if got & 0x77 else 0
            last = got
            n += 1
    dut._log.info("%d clocks checked, %d mismatches; %d white pixels" % (n, bad, white))
    assert bad == 0
    # the timing: a line is 800 clocks and a frame 525 lines, whatever the picture does
    assert len(hs) > 1500 and all(b - a == 800 for a, b in zip(hs, hs[1:])), "HSYNC period"
    assert len(vs) >= 3 and all(b - a == FRAME for a, b in zip(vs, vs[1:])), "VSYNC period"
    assert white > 100000
