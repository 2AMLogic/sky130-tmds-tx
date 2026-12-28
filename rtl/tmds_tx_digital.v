// -----------------------------------------------------------------------
// tmds_tx_digital.v -- SKY130 digital top: three DVI-mode TMDS data lanes
// and the forwarded clock lane, from the pixel side to the half-rate
// handoff where the custom final 2:1 multiplexer and the 3.3 V current-mode
// driver take over.
//
// This is a DVI-mode TMDS transmitter component, not an HDMI part.
//
// What this module is
// -----------------------------------------------------------------------
// Wiring and nothing else. Two cells are reused, byte for byte, from
// 2AMLogic/gf180-tmds-tx at the commit pinned in reuse.lock.json:
//
//   rtl/tmds_encoder.v     one lane's DVI 1.0 8b/10b encoder
//   rtl/tmds_serializer.v  that lane's 10:1 -> 2:1 reduction, with the
//                          divide-by-two that makes the half-rate clock
//
// and this top instantiates them: an encoder and a serializer for each of
// the three data lanes, and one more serializer for the clock lane, which
// forwards the fixed TMDS clock character. There is no logic of this top's
// own on the datapath. Both cells' own headers are authoritative for their
// internals; this header documents what the physical flow and the final
// multiplexer need: the ports, the clocks, the reset, and the exact timing
// of the handoff.
//
// Ports
// -----------------------------------------------------------------------
//   clk_bit      in    bit-rate clock: 742.5 MHz at 720p60. Clocks only the
//                      eight divider flip-flops inside the serializers.
//   clk_pix      in    pixel clock: clk_bit / 10, so 74.25 MHz at 720p60.
//                      Its rising edges coincide with clk_bit rising edges.
//                      Clocks the three encoders and is the character
//                      boundary reference for the serializers.
//   rst          in    active high. See "Reset" below for the release rule.
//   data_0..2    in    8-bit pixel component per lane, clk_pix domain.
//   ctrl_0..2    in    {C1, C0} per lane, clk_pix domain; sampled only
//                      while the lane's de is 0.
//   de_0..2      in    data enable per lane, clk_pix domain: 1 = active
//                      video, 0 = blanking.
//   ser_0..2     out   [1:0] per data lane, one 2-bit word per clk_half
//                      cycle: the half-rate side of the 10:1 reduction.
//   ser_clk      out   [1:0] the clock lane, same cadence as the data lanes.
//   clk_half_0..2, clk_half_clk
//                out   clk_bit / 2 (371.25 MHz at 720p60), 50 % duty. The
//                      clock of the ser registers, and the clock the final
//                      multiplexer is expected to use for its 2:1 step.
//
// The lanes are independent: nothing in this top makes one lane's output
// depend on another lane's inputs. Lane numbering follows DVI only by
// convention, which is the integrator's to apply: channel 0 (blue) carries
// HSYNC on C0 and VSYNC on C1, channels 1 and 2 carry control 00 during
// blanking. The encoders accept any of the four control tokens on any lane.
//
// Clocks
// -----------------------------------------------------------------------
// Two clocks come in and each serializer makes a third:
//
//   clock       rate at 720p60   made by                        clocks
//   clk_bit     742.5 MHz        external                       the 8 divider flops
//   clk_pix     74.25 MHz        external, clk_bit / 10         the 3 encoders
//   clk_half_x  371.25 MHz       clk_bit / 2, inside the top    the ser registers
//   serial bit  742.5 Mb/s       the final 2:1 multiplexer      (not in this module)
//
// clk_pix must be exactly one tenth of clk_bit with rising edges aligned to
// clk_bit rising edges (both from the one PLL, per the clock contract in
// rtl/README.md). The serializers find every character boundary by sampling
// clk_pix in their half-rate domain; that only works because the ratio is
// exact and the two are edge aligned, so a pixel period always holds exactly
// five half-rate cycles.
//
// Each serializer derives its own clk_half with two rising-edge flip-flops (a
// toggle register and the register that drives clk_half), so each is 50 % duty
// by construction whatever clk_bit's duty, and all four are the same waveform
// at their flip-flops: same clk_bit, same rst, same cells. Whatever skew separates the four clk_half_x at the
// flip-flops they clock is clock-tree routing, for the physical flow to
// bound. clk_half_x stops -- is held low -- while rst is asserted.
//
// Handoff timing: what the final multiplexer receives
// -----------------------------------------------------------------------
// Let R_j be the j-th clk_pix rising edge after reset is released, R_0
// being the last edge at which rst was still asserted, and T one clk_bit
// period (1.347 ns at 720p60).
//
// Character of pixel period j. Pixel period j is [R_j, R_{j+1}). On a data
// lane the character for that period is:
//
//   j < 4     the C1=0 / C0=0 control character -- reset flushed the
//             encoder pipeline (see "Reset");
//   j >= 4    the DVI encoding of data/de/ctrl as sampled at edge R_{j-3}.
//
// On the clock lane it is always 10'b1111100000, the TMDS clock character:
// sent LSB first it is five 0s then five 1s, one pixel period at 50 % duty.
//
// Five pairs per pixel period. Character j is handed over as five 2-bit
// words, pair k (k = 0..4) being on ser_x during
//
//   [ R_j + (5 + 2k) T , R_j + (7 + 2k) T )
//
// with ser_x[0] = character bit 2k and ser_x[1] = character bit 2k+1: TMDS
// is transmitted LSB first, so ser_x[0] is the earlier bit of the pair.
// Each pair is registered on the clk_half rising edge at the start of its
// window and holds for the whole two T. The five pairs of one character
// therefore fill exactly one pixel period, [R_j + 5T, R_{j+1} + 5T): half a
// pixel period later than the period the character was encoded for. The
// first pair of the first character after reset is preceded by two 00 pairs,
// on the half-rate cycles starting at R_0 + T and R_0 + 3T.
//
// Serial order at the handoff. The final multiplexer emits ser_x[0] on the
// high half of clk_half_x and ser_x[1] on the low half, so bit b of
// character j is on the wire during [R_j + (5 + b) T, R_j + (6 + b) T):
// character bit 0 first. For the clock lane that makes the forwarded clock
// rise on every clk_pix rising edge and fall half a pixel period later.
// Those are the timing relationships the multiplexer has to preserve; the
// verification bench (verification/tmds_tx_digital/) checks them on the
// pairs, by modelling the multiplexer's two sampling instants.
//
// Reset
// -----------------------------------------------------------------------
// rst may be asserted at any time, asynchronously to both clocks. What it
// does:
//
//   encoders (clk_pix, synchronous, not pipelined): the output register
//     goes to the C1=0 / C0=0 control character and the running disparity
//     to 0 on the first clk_pix edge that samples rst high; every pipeline
//     register clears on that same edge, so no symbol in flight emerges
//     after it. Within one pixel period the characters are control 00.
//   dividers (clk_bit): the toggle register clears at once (asynchronous
//     assertion); the clk_half_x register clears synchronously, so clk_half_x
//     goes low on the first clk_bit edge that samples rst high, and stays low.
//   half-rate registers (asynchronous assertion): ser_x goes to 00 at once,
//     without waiting for any clock edge -- which it has to, since their own
//     clock is the one rst stops.
//
// Release is where this top puts a requirement on its surroundings. rst
// must fall AFTER a clk_pix rising edge (R_0) and settle BEFORE the clk_bit
// edge one bit period later (R_0 + T). A register clocked by clk_pix that
// clears rst does exactly that. The reason is the phase of clk_half:
//
//   Released there, the first clk_bit edge that sees rst low is R_0 + T, so
//   every clk_half_x rises at R_j + T, R_j + 3T, ... -- an odd number of bit
//   periods after every clk_pix rising edge. The boundary detector then
//   samples clk_pix at R_j + T and R_j + 3T, both a full bit period away
//   from the nearest clk_pix edge, and finds the boundary at a fixed,
//   known place: that is the timing tabulated above, and what the bench
//   verifies.
//
//   Released anywhere else, clk_half_x rising edges coincide with clk_pix
//   rising edges, and the detector's sample of clk_pix lands on the instant
//   clk_pix changes. Which value it reads is then decided by clock-network
//   skew, not by the design, and a detector that reads it differently in
//   two successive pixel periods loads two characters 4 or 6 half-rate
//   cycles apart instead of 5: one pair too few or a spurious 00 pair, and
//   the serial stream loses its character alignment. That release phase is
//   outside this top's contract and is not verified.
//
// Verilog dialect: Verilog-2005, no vendor extensions, the same rule as the
// two cells it wraps.
// -----------------------------------------------------------------------

module tmds_tx_digital (
    input  wire       clk_bit,
    input  wire       clk_pix,
    input  wire       rst,
    // lane 0 pixel side (clk_pix domain)
    input  wire [7:0] data_0,
    input  wire [1:0] ctrl_0,
    input  wire       de_0,
    // lane 1 pixel side (clk_pix domain)
    input  wire [7:0] data_1,
    input  wire [1:0] ctrl_1,
    input  wire       de_1,
    // lane 2 pixel side (clk_pix domain)
    input  wire [7:0] data_2,
    input  wire [1:0] ctrl_2,
    input  wire       de_2,
    // half-rate handoff (clk_half_x domain)
    output wire [1:0] ser_0,
    output wire [1:0] ser_1,
    output wire [1:0] ser_2,
    output wire [1:0] ser_clk,
    output wire       clk_half_0,
    output wire       clk_half_1,
    output wire       clk_half_2,
    output wire       clk_half_clk
);

  // The TMDS clock character, forwarded on every pixel period of the clock
  // lane. It never changes, so the clock lane needs no encoder.
  localparam [9:0] CLOCK_CHARACTER = 10'b1111100000;

  wire [9:0] char_0;
  wire [9:0] char_1;
  wire [9:0] char_2;

  // -----------------------------------------------------------------
  // Data lanes: one encoder per lane, all in the clk_pix domain.
  // -----------------------------------------------------------------
  tmds_encoder u_enc_0 (
      .clk (clk_pix),
      .rst (rst),
      .data(data_0),
      .ctrl(ctrl_0),
      .de  (de_0),
      .tmds(char_0)
  );

  tmds_encoder u_enc_1 (
      .clk (clk_pix),
      .rst (rst),
      .data(data_1),
      .ctrl(ctrl_1),
      .de  (de_1),
      .tmds(char_1)
  );

  tmds_encoder u_enc_2 (
      .clk (clk_pix),
      .rst (rst),
      .data(data_2),
      .ctrl(ctrl_2),
      .de  (de_2),
      .tmds(char_2)
  );

  // -----------------------------------------------------------------
  // Reduction to the half rate: one serializer per lane. Each derives its
  // own clk_half from clk_bit and finds the character boundary from clk_pix.
  // -----------------------------------------------------------------
  tmds_serializer u_ser_0 (
      .clk_bit (clk_bit),
      .clk_pix (clk_pix),
      .rst     (rst),
      .tmds    (char_0),
      .clk_half(clk_half_0),
      .ser     (ser_0)
  );

  tmds_serializer u_ser_1 (
      .clk_bit (clk_bit),
      .clk_pix (clk_pix),
      .rst     (rst),
      .tmds    (char_1),
      .clk_half(clk_half_1),
      .ser     (ser_1)
  );

  tmds_serializer u_ser_2 (
      .clk_bit (clk_bit),
      .clk_pix (clk_pix),
      .rst     (rst),
      .tmds    (char_2),
      .clk_half(clk_half_2),
      .ser     (ser_2)
  );

  // -----------------------------------------------------------------
  // Clock lane: the same reduction, fed the fixed clock character, so the
  // forwarded clock has exactly the latency and pair cadence of the data.
  // -----------------------------------------------------------------
  tmds_serializer u_ser_clk (
      .clk_bit (clk_bit),
      .clk_pix (clk_pix),
      .rst     (rst),
      .tmds    (CLOCK_CHARACTER),
      .clk_half(clk_half_clk),
      .ser     (ser_clk)
  );

endmodule
