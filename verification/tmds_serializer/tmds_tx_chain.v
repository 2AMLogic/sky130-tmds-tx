// -----------------------------------------------------------------------
// tmds_tx_chain.v -- VERIFICATION WRAPPER, not a design deliverable.
//
// Thin bench fixture for verification/tmds_serializer/: one tmds_encoder
// feeding one tmds_serializer, so the serializer bench checks the 10:1 -> 2:1
// reduction against the encoder's own real output rather than against
// hand-written stimulus. It exists only to name the observation port the
// bench reads (`tmds` = the character presented to the serializer).
//
// Adapted from 2AMLogic/gf180-tmds-tx@88355642da7f81456837d66e126772418f4397b6
// verification/tmds_serializer/tmds_tx_chain.v, which wrapped that
// repository's rtl/tmds_tx_lane.v (encoder + a registered character-source
// select + serializer). The character-source select is not vendored here
// (this block is DVI mode only; see REUSE.md), so the encoder's output is
// wired straight into the serializer.
//
// Verilog-2005, no vendor extensions -- same rule as the RTL it wraps.
// -----------------------------------------------------------------------

module tmds_tx_chain (
    input  wire       clk_bit,
    input  wire       clk_pix,
    input  wire       rst,
    input  wire [7:0] data,
    input  wire [1:0] ctrl,
    input  wire       de,
    output wire [9:0] tmds,      // the encoder's registered character, as the serializer sees it
    output wire       clk_half,
    output wire [1:0] ser
);

  tmds_encoder u_enc (
      .clk (clk_pix),
      .rst (rst),
      .data(data),
      .ctrl(ctrl),
      .de  (de),
      .tmds(tmds)
  );

  tmds_serializer u_ser (
      .clk_bit (clk_bit),
      .clk_pix (clk_pix),
      .rst     (rst),
      .tmds    (tmds),
      .clk_half(clk_half),
      .ser     (ser)
  );

endmodule
