// -----------------------------------------------------------------------
// tmds_tx_digital_broken.v -- Leg 3 NEGATIVE CONTROL. DO NOT SYNTHESIZE.
// DO NOT USE OUTSIDE OF runner.py's negative-control CI check.
// -----------------------------------------------------------------------
//
// A deliberately broken copy of rtl/tmds_tx_digital.v, kept in sync with it
// by hand (see verification/README.md, "Negative control"). The only
// functional difference is the single line marked INJECTED BUG below: lane
// 1's encoder reads lane 0's data bus instead of lane 1's. Everything else,
// including the module name and the port list, is identical, so the exact
// same, unmodified test module runs against this file.
//
// Why this defect: it is the integration mistake a four-lane top invites --
// two lanes sharing one input -- and it is invisible to every module bench,
// because each encoder and each serializer is still correct on its own. It
// is also invisible to a bench that drives the same data on all three lanes.
// Only a bench that drives the three data lanes independently and checks
// each lane's characters against its own inputs can see it, which is what
// verification/tmds_tx_digital/test_tmds_tx_digital.py does; runner.py
// asserts that bench fails against this file.
//
// Verilog-2005, no vendor extensions -- same rule as the RTL it copies.
// -----------------------------------------------------------------------

module tmds_tx_digital (
    input  wire       clk_bit,
    input  wire       clk_pix,
    input  wire       rst,
    input  wire [7:0] data_0,
    input  wire [1:0] ctrl_0,
    input  wire       de_0,
    input  wire [7:0] data_1,
    input  wire [1:0] ctrl_1,
    input  wire       de_1,
    input  wire [7:0] data_2,
    input  wire [1:0] ctrl_2,
    input  wire       de_2,
    output wire [1:0] ser_0,
    output wire [1:0] ser_1,
    output wire [1:0] ser_2,
    output wire [1:0] ser_clk,
    output wire       clk_half_0,
    output wire       clk_half_1,
    output wire       clk_half_2,
    output wire       clk_half_clk
);

  localparam [9:0] CLOCK_CHARACTER = 10'b1111100000;

  wire [9:0] char_0;
  wire [9:0] char_1;
  wire [9:0] char_2;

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
      .data(data_0),  // INJECTED BUG: lane 1 reads lane 0's data bus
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

  tmds_serializer u_ser_clk (
      .clk_bit (clk_bit),
      .clk_pix (clk_pix),
      .rst     (rst),
      .tmds    (CLOCK_CHARACTER),
      .clk_half(clk_half_clk),
      .ser     (ser_clk)
  );

endmodule
