# rtl

Verilog-2005 sources, no vendor extensions: two cells vendored byte-exact
from the fleet's gf180mcu TMDS transmitter, and the SKY130 top that wires
them into the four-lane digital handoff. This is a DVI-mode TMDS transmitter
component, not an HDMI part.

## What's here

| File | Origin | What it is | Verified by |
|---|---|---|---|
| `tmds_encoder.v` | vendored, pinned (`REUSE.md`) | one lane's DVI 1.0 TMDS encoder: transition-minimizing XOR/XNOR selection, then DC balancing against a running-disparity accumulator; the four control characters during blanking | `verification/tmds_encoder/` |
| `tmds_serializer.v` | vendored, pinned (`REUSE.md`) | one lane's 10:1 -> 2:1 reduction to the half rate, with the divide-by-two that makes the half-rate clock | `verification/tmds_serializer/`, `verification/tmds_tx_digital/` |
| `tmds_tx_digital.v` | this repository | the digital top: three data lanes and the forwarded clock lane, from the pixel side to the half-rate handoff | `verification/tmds_tx_digital/` |

The two vendored files are not to be edited -- not even a comment. They are
pinned by hash in `reuse.lock.json` and CI fails if they drift; see
`REUSE.md`. Their header comments describe the upstream repository they came
from; `REUSE.md` maps those citations to what they mean here.

Everything past the half-rate handoff -- the final 2:1 multiplexer and the
3.3 V current-mode driver -- is separate work and is not RTL in this
directory.

## The digital top, for the physical flow

`tmds_tx_digital.v` contains no logic of its own on the datapath: it
instantiates `tmds_encoder` three times and `tmds_serializer` four times.
Its header comment is the authoritative description of the interface; this
section restates it for whoever constrains and routes it.

### Ports

| Port | Direction | Domain | Width | Meaning |
|---|---|---|---|---|
| `clk_bit` | in | -- | 1 | bit-rate clock; clocks only the four divide-by-two flip-flops |
| `clk_pix` | in | -- | 1 | pixel clock, `clk_bit` / 10; clocks the three encoders |
| `rst` | in | -- | 1 | active high; release rule below |
| `data_0..2` | in | `clk_pix` | 8 | pixel component per lane |
| `ctrl_0..2` | in | `clk_pix` | 2 | `{C1, C0}` per lane, sampled while the lane's `de` is 0 |
| `de_0..2` | in | `clk_pix` | 1 | data enable per lane: 1 = active video, 0 = blanking |
| `ser_0..2` | out | `clk_half_x` | 2 | one 2-bit word per half-rate cycle per data lane |
| `ser_clk` | out | `clk_half_clk` | 2 | the clock lane, same cadence |
| `clk_half_0..2`, `clk_half_clk` | out | -- | 1 each | `clk_bit` / 2; the clock of the `ser` registers |

The lanes are independent: no lane's output depends on another lane's
inputs. By DVI convention channel 0 (blue) carries HSYNC on `C0` and VSYNC
on `C1`, and channels 1 and 2 carry control `00` during blanking; the
encoders accept all four control tokens on any lane.

### Clocks

| Clock | At 720p60 | Made by | Clocks |
|---|---|---|---|
| `clk_bit` | 742.5 MHz (1.347 ns) | the PLL | the 8 divider flip-flops (2 per lane) |
| `clk_pix` | 74.25 MHz (13.468 ns) | the PLL, `clk_bit` / 10 | the 3 encoders |
| `clk_half_x` | 371.25 MHz (2.694 ns) | `clk_bit` / 2, inside the top | the `ser` registers |
| serial bit | 742.5 Mb/s (1.347 ns) | the final 2:1 multiplexer | not in this module |

**The contract between the two input clocks:** `clk_pix` is exactly one
tenth of `clk_bit`, and their rising edges coincide. Both come from the one
PLL, so the ratio is exact by construction. The serializers rely on it:
each finds the character boundary by sampling `clk_pix` in its half-rate
domain, which only works because every pixel period holds exactly five
half-rate cycles in the same places. The contract has to hold across the
block's rate range (250 to 742.5 Mb/s per lane in the target specification);
only the periods change.

**The generated clocks:** each serializer makes its own `clk_half` with a divide-by-two of two flip-flops, a toggle flop and the register that repeats its value for `clk_half` (`spec/decision-records/0002`), so it is 50 % duty whatever `clk_bit`'s duty, and all four are the same waveform at those registers (same `clk_bit`, same `rst`, same cells). For the physical flow they are four separate generated
clocks from the one source; skew between them at the loads is routing. Each
is both the clock of its lane's `ser` register and the clock that lane's
final multiplexer is expected to sample on both edges.

**Half-rate pair cadence:** five 2-bit words per 74.25 MHz pixel period, on
a 371.25 MHz cycle. The half-rate registers are one 2:1 multiplexer deep (the serializer's header, inherited from the source block, says why), and the divider's two one-bit-period paths are the only logic at the full bit rate.

**Measured in `flow/`**: the routed `sky130_fd_sc_hd` implementation of this
top is recorded under `flow/reports/` (issue #5), and `flow/README.md` is the
record to read — the clocks as constrained, the corners, and every failing
path with its numbers. With zero clock uncertainty and no timing derate,
the pixel-to-half-rate handoff, the half-rate register-to-register select paths and every path into the dividers have nonnegative setup at all six corners, the four toggle loops included. What fails is the removal check on the feedback flip-flops' reset, by 0.021 ns on two lanes at `ss_n40C_1v60`. The gf180mcu numbers in the serializer's header are that library's and do not transfer in either direction; the SKY130 numbers come from that record, not
from here.

### Handoff timing

With `R_j` the j-th `clk_pix` rising edge after reset is released (`R_0` the
last edge at which `rst` was still asserted) and `T` one `clk_bit` period:

- Pixel period `j` is `[R_j, R_{j+1})`. Its character on a data lane is the
  C1=0 / C0=0 control character for `j < 4` (the encoder pipeline flushing)
  and the encoding of the inputs sampled at edge `R_{j-3}` for `j >= 4`. On
  the clock lane it is always `10'b1111100000`.
- Pair `k` (`k` = 0..4) of that character is on `ser_x` for
  `[R_j + (5 + 2k)T, R_j + (7 + 2k)T)`, with `ser_x[0]` = character bit `2k`
  and `ser_x[1]` = character bit `2k + 1`. It is registered on the
  `clk_half_x` rising edge at the start of that window and holds for its
  whole two `T`.
- So one character's five pairs fill exactly one pixel period,
  `[R_j + 5T, R_{j+1} + 5T)`, half a pixel period after the period it was
  encoded in. The first character after reset is preceded by two `00` pairs.
- The final multiplexer emits `ser_x[0]` on the high half of `clk_half_x`
  and `ser_x[1]` on the low half, so character bit `b` is on the wire for
  `[R_j + (5 + b)T, R_j + (6 + b)T)`: LSB first. On the clock lane that puts
  a rising edge on every `clk_pix` rising edge and a falling edge half a
  pixel period later.

`verification/tmds_tx_digital/` checks every one of these on all four lanes
simultaneously, from reset through blanking into active video, with the
three data lanes driven independently.

### Reset

`rst` may be asserted at any time, asynchronously to both clocks. The half-rate registers and the dividers' toggle flip-flops clear at once, without a clock edge; the `clk_half_x` registers clear on the next `clk_bit` edge, which stops `clk_half_x` low until release; the
encoders clear on the next `clk_pix` edge, flushing their pipelines. So at
once every `ser` is `00`, within one bit period every `clk_half_x` is low,
and within one pixel period every encoder holds the control character.

**Release has a rule.** `rst` must fall after a `clk_pix` rising edge and
settle before the `clk_bit` edge one bit period later -- in practice, drive
it from a `clk_pix`-domain register. That fixes the phase of `clk_half_x`:
its rising edges then sit an odd number of bit periods from every `clk_pix`
edge, and the boundary detector samples `clk_pix` a full bit period away
from its edges. Released in the other phase, `clk_half_x` rises on the
`clk_pix` edges themselves and the detector's sample lands on the instant
`clk_pix` changes, decided by clock-network skew rather than by the design.
That phase is outside the contract and is not verified. The timing budget
of the release path is the one from that `clk_pix` register to the divider flip-flops: one bit period of setup, and on the toggle flip-flops' `RESET_B` a recovery and a removal time against `clk_bit` (`flow/README.md` has the numbers).

`flow/request-par.json` constrains both input clocks with ratio-exact periods
(`clk_bit` 1.3468013468 ns, `clk_pix` ten times that); the four `clk_half_x`
are declared as generated clocks on their divider outputs in
`flow/request-sta-tmds_tx_digital.json`, at the phase the reset rule above
fixes.
