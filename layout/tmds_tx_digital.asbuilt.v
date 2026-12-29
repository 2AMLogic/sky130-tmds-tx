module tmds_tx_digital (clk_bit,
    clk_half_0,
    clk_half_1,
    clk_half_2,
    clk_half_clk,
    clk_pix,
    de_0,
    de_1,
    de_2,
    rst,
    ctrl_0,
    ctrl_1,
    ctrl_2,
    data_0,
    data_1,
    data_2,
    ser_0,
    ser_1,
    ser_2,
    ser_clk);
 input clk_bit;
 output clk_half_0;
 output clk_half_1;
 output clk_half_2;
 output clk_half_clk;
 input clk_pix;
 input de_0;
 input de_1;
 input de_2;
 input rst;
 input [1:0] ctrl_0;
 input [1:0] ctrl_1;
 input [1:0] ctrl_2;
 input [7:0] data_0;
 input [7:0] data_1;
 input [7:0] data_2;
 output [1:0] ser_0;
 output [1:0] ser_1;
 output [1:0] ser_2;
 output [1:0] ser_clk;

 wire _00_;
 wire _01_;
 wire _02_;
 wire _03_;
 wire _04_;
 wire _05_;
 wire _06_;
 wire _07_;
 wire _08_;
 wire _09_;
 wire \u_enc_0/_001_ ;
 wire \u_enc_0/_002_ ;
 wire \u_enc_0/_003_ ;
 wire \u_enc_0/_004_ ;
 wire \u_enc_0/_005_ ;
 wire \u_enc_0/_006_ ;
 wire \u_enc_0/_007_ ;
 wire \u_enc_0/_008_ ;
 wire \u_enc_0/_009_ ;
 wire \u_enc_0/_010_ ;
 wire \u_enc_0/_011_ ;
 wire \u_enc_0/_012_ ;
 wire \u_enc_0/_013_ ;
 wire \u_enc_0/_014_ ;
 wire \u_enc_0/_015_ ;
 wire \u_enc_0/_016_ ;
 wire \u_enc_0/_017_ ;
 wire \u_enc_0/_018_ ;
 wire \u_enc_0/_019_ ;
 wire \u_enc_0/_020_ ;
 wire \u_enc_0/_021_ ;
 wire \u_enc_0/_022_ ;
 wire \u_enc_0/_023_ ;
 wire \u_enc_0/_024_ ;
 wire \u_enc_0/_025_ ;
 wire \u_enc_0/_026_ ;
 wire \u_enc_0/_027_ ;
 wire \u_enc_0/_028_ ;
 wire \u_enc_0/_029_ ;
 wire \u_enc_0/_030_ ;
 wire \u_enc_0/_031_ ;
 wire \u_enc_0/_032_ ;
 wire \u_enc_0/_033_ ;
 wire \u_enc_0/_034_ ;
 wire \u_enc_0/_035_ ;
 wire \u_enc_0/_036_ ;
 wire \u_enc_0/_037_ ;
 wire \u_enc_0/_038_ ;
 wire \u_enc_0/_039_ ;
 wire \u_enc_0/_040_ ;
 wire \u_enc_0/_041_ ;
 wire \u_enc_0/_042_ ;
 wire \u_enc_0/_043_ ;
 wire \u_enc_0/_044_ ;
 wire \u_enc_0/_045_ ;
 wire \u_enc_0/_046_ ;
 wire \u_enc_0/_047_ ;
 wire \u_enc_0/_048_ ;
 wire \u_enc_0/_049_ ;
 wire \u_enc_0/_050_ ;
 wire \u_enc_0/_051_ ;
 wire \u_enc_0/_052_ ;
 wire \u_enc_0/_053_ ;
 wire \u_enc_0/_054_ ;
 wire \u_enc_0/_055_ ;
 wire \u_enc_0/_056_ ;
 wire \u_enc_0/_057_ ;
 wire \u_enc_0/_058_ ;
 wire \u_enc_0/_059_ ;
 wire \u_enc_0/_060_ ;
 wire \u_enc_0/_061_ ;
 wire \u_enc_0/_062_ ;
 wire \u_enc_0/_063_ ;
 wire \u_enc_0/_064_ ;
 wire \u_enc_0/_065_ ;
 wire \u_enc_0/_066_ ;
 wire \u_enc_0/_067_ ;
 wire \u_enc_0/_068_ ;
 wire \u_enc_0/_069_ ;
 wire \u_enc_0/_070_ ;
 wire \u_enc_0/_071_ ;
 wire \u_enc_0/_072_ ;
 wire \u_enc_0/_073_ ;
 wire \u_enc_0/_074_ ;
 wire \u_enc_0/_075_ ;
 wire \u_enc_0/_076_ ;
 wire \u_enc_0/_077_ ;
 wire \u_enc_0/_078_ ;
 wire \u_enc_0/_079_ ;
 wire \u_enc_0/_080_ ;
 wire \u_enc_0/_081_ ;
 wire \u_enc_0/_082_ ;
 wire \u_enc_0/_083_ ;
 wire \u_enc_0/_084_ ;
 wire \u_enc_0/_085_ ;
 wire \u_enc_0/_086_ ;
 wire \u_enc_0/_087_ ;
 wire \u_enc_0/_088_ ;
 wire \u_enc_0/_089_ ;
 wire \u_enc_0/_090_ ;
 wire \u_enc_0/_091_ ;
 wire \u_enc_0/_092_ ;
 wire \u_enc_0/_093_ ;
 wire \u_enc_0/_094_ ;
 wire \u_enc_0/_095_ ;
 wire \u_enc_0/_096_ ;
 wire \u_enc_0/_097_ ;
 wire \u_enc_0/_098_ ;
 wire \u_enc_0/_099_ ;
 wire \u_enc_0/_100_ ;
 wire \u_enc_2/net400 ;
 wire \u_enc_0/_102_ ;
 wire \u_enc_0/_103_ ;
 wire \u_enc_0/_104_ ;
 wire \u_enc_0/_105_ ;
 wire \u_enc_0/_106_ ;
 wire \u_enc_0/_107_ ;
 wire \u_enc_0/_108_ ;
 wire \u_enc_0/net514 ;
 wire \u_enc_1/net509 ;
 wire \u_enc_0/_111_ ;
 wire \u_enc_0/_112_ ;
 wire \u_enc_0/_113_ ;
 wire \u_enc_0/_114_ ;
 wire \u_enc_0/_115_ ;
 wire \u_enc_0/_116_ ;
 wire \u_enc_0/_117_ ;
 wire \u_enc_0/_118_ ;
 wire \u_enc_0/_119_ ;
 wire \u_enc_0/_120_ ;
 wire \u_enc_0/_121_ ;
 wire \u_enc_0/_122_ ;
 wire \u_enc_0/_123_ ;
 wire \u_enc_0/_124_ ;
 wire \u_enc_0/_125_ ;
 wire \u_enc_0/_126_ ;
 wire \u_enc_0/_127_ ;
 wire \u_enc_0/_128_ ;
 wire \u_enc_0/_129_ ;
 wire \u_enc_0/_130_ ;
 wire \u_enc_0/_131_ ;
 wire \u_enc_0/_132_ ;
 wire \u_enc_0/_133_ ;
 wire \u_enc_0/_134_ ;
 wire \u_enc_0/_135_ ;
 wire \u_enc_0/_136_ ;
 wire \u_enc_0/_137_ ;
 wire \u_enc_0/_138_ ;
 wire \u_enc_0/_139_ ;
 wire \u_enc_0/_140_ ;
 wire \u_enc_0/_141_ ;
 wire \u_enc_0/_142_ ;
 wire \u_enc_0/_143_ ;
 wire \u_enc_0/_144_ ;
 wire \u_enc_0/_145_ ;
 wire \u_enc_0/_146_ ;
 wire \u_enc_0/_147_ ;
 wire \u_enc_0/_148_ ;
 wire \u_enc_0/_149_ ;
 wire \u_enc_0/_150_ ;
 wire \u_enc_0/_151_ ;
 wire \u_enc_0/_152_ ;
 wire \u_enc_0/_153_ ;
 wire \u_enc_0/_154_ ;
 wire \u_enc_0/_155_ ;
 wire \u_enc_0/_156_ ;
 wire \u_enc_0/_157_ ;
 wire \u_enc_0/_158_ ;
 wire \u_enc_0/_159_ ;
 wire \u_enc_0/_160_ ;
 wire \u_enc_0/_161_ ;
 wire \u_enc_0/_162_ ;
 wire \u_enc_0/_163_ ;
 wire \u_enc_0/_164_ ;
 wire \u_enc_0/_165_ ;
 wire \u_enc_0/_166_ ;
 wire \u_enc_0/_167_ ;
 wire \u_enc_0/_168_ ;
 wire \u_enc_0/_169_ ;
 wire \u_enc_0/_170_ ;
 wire \u_enc_0/_171_ ;
 wire \u_enc_0/_172_ ;
 wire \u_enc_0/_173_ ;
 wire \u_enc_0/_174_ ;
 wire \u_enc_0/_175_ ;
 wire \u_enc_0/_176_ ;
 wire \u_enc_0/_177_ ;
 wire \u_enc_0/_178_ ;
 wire \u_enc_0/_179_ ;
 wire clknet_0_clk_half_1;
 wire \u_enc_0/_181_ ;
 wire \u_enc_0/_182_ ;
 wire \u_enc_0/_183_ ;
 wire \u_enc_0/_184_ ;
 wire \u_enc_0/_185_ ;
 wire \u_enc_0/_186_ ;
 wire \u_enc_0/_187_ ;
 wire \u_enc_0/_188_ ;
 wire \u_enc_0/_189_ ;
 wire \u_enc_0/_190_ ;
 wire \u_enc_0/_191_ ;
 wire \u_enc_0/_192_ ;
 wire \u_enc_0/_193_ ;
 wire \u_enc_0/_194_ ;
 wire \u_enc_0/_195_ ;
 wire \u_enc_0/_196_ ;
 wire \u_enc_0/_197_ ;
 wire \u_enc_0/_198_ ;
 wire \u_enc_0/_199_ ;
 wire \u_enc_0/_200_ ;
 wire \u_enc_0/_201_ ;
 wire \u_enc_0/_202_ ;
 wire \u_enc_0/_203_ ;
 wire \u_enc_0/_204_ ;
 wire \u_enc_0/de_s1 ;
 wire \u_enc_0/de_s2 ;
 wire \u_enc_0/de_s3 ;
 wire \u_enc_0/disp_pos_s3 ;
 wire \u_enc_0/disp_zero_s3 ;
 wire \u_enc_0/qm8_s3 ;
 wire \u_enc_0/use_xnor_s1 ;
 wire \u_enc_1/_001_ ;
 wire \u_enc_1/_002_ ;
 wire \u_enc_1/_003_ ;
 wire \u_enc_1/_004_ ;
 wire \u_enc_1/_005_ ;
 wire \u_enc_1/_006_ ;
 wire \u_enc_1/_007_ ;
 wire \u_enc_1/_008_ ;
 wire \u_enc_1/_009_ ;
 wire \u_enc_1/_010_ ;
 wire \u_enc_1/_011_ ;
 wire \u_enc_1/_012_ ;
 wire \u_enc_1/_013_ ;
 wire \u_enc_1/_014_ ;
 wire \u_enc_1/_015_ ;
 wire \u_enc_1/_016_ ;
 wire \u_enc_1/_017_ ;
 wire \u_enc_1/_018_ ;
 wire \u_enc_1/_019_ ;
 wire \u_enc_1/_020_ ;
 wire \u_enc_1/_021_ ;
 wire \u_enc_1/_022_ ;
 wire \u_enc_1/_023_ ;
 wire \u_enc_1/_024_ ;
 wire \u_enc_1/_025_ ;
 wire \u_enc_1/_026_ ;
 wire \u_enc_1/_027_ ;
 wire \u_enc_1/_028_ ;
 wire \u_enc_1/_029_ ;
 wire \u_enc_1/_030_ ;
 wire \u_enc_1/_031_ ;
 wire \u_enc_1/_032_ ;
 wire \u_enc_1/_033_ ;
 wire \u_enc_1/_034_ ;
 wire \u_enc_1/_035_ ;
 wire \u_enc_1/_036_ ;
 wire \u_enc_1/_037_ ;
 wire \u_enc_1/_038_ ;
 wire \u_enc_1/_039_ ;
 wire \u_enc_1/_040_ ;
 wire \u_enc_1/_041_ ;
 wire \u_enc_1/_042_ ;
 wire \u_enc_1/_043_ ;
 wire \u_enc_1/_044_ ;
 wire \u_enc_1/_045_ ;
 wire \u_enc_1/_046_ ;
 wire \u_enc_1/_047_ ;
 wire \u_enc_1/_048_ ;
 wire \u_enc_1/_049_ ;
 wire \u_enc_1/_050_ ;
 wire \u_enc_1/_051_ ;
 wire \u_enc_1/_052_ ;
 wire \u_enc_1/_053_ ;
 wire \u_enc_1/_054_ ;
 wire \u_enc_1/_055_ ;
 wire \u_enc_1/_056_ ;
 wire \u_enc_1/_057_ ;
 wire \u_enc_1/_058_ ;
 wire \u_enc_1/_059_ ;
 wire \u_enc_1/_060_ ;
 wire \u_enc_1/_061_ ;
 wire \u_enc_1/_062_ ;
 wire \u_enc_1/_063_ ;
 wire \u_enc_1/_064_ ;
 wire \u_enc_1/_065_ ;
 wire \u_enc_1/_066_ ;
 wire \u_enc_1/_067_ ;
 wire \u_enc_1/_068_ ;
 wire \u_enc_1/_069_ ;
 wire \u_enc_1/_070_ ;
 wire \u_enc_1/_071_ ;
 wire \u_enc_1/_072_ ;
 wire \u_enc_1/_073_ ;
 wire \u_enc_1/_074_ ;
 wire \u_enc_1/_075_ ;
 wire \u_enc_1/_076_ ;
 wire \u_enc_1/_077_ ;
 wire \u_enc_1/_078_ ;
 wire \u_enc_1/_079_ ;
 wire \u_enc_1/_080_ ;
 wire \u_enc_1/_081_ ;
 wire \u_enc_1/_082_ ;
 wire \u_enc_1/_083_ ;
 wire \u_enc_1/_084_ ;
 wire \u_enc_1/_085_ ;
 wire \u_enc_1/_086_ ;
 wire \u_enc_1/_087_ ;
 wire \u_enc_1/_088_ ;
 wire \u_enc_1/_089_ ;
 wire \u_enc_1/_090_ ;
 wire \u_enc_1/_091_ ;
 wire \u_enc_1/_092_ ;
 wire \u_enc_1/_093_ ;
 wire \u_enc_1/_094_ ;
 wire \u_enc_1/_095_ ;
 wire \u_enc_1/_096_ ;
 wire \u_enc_1/_097_ ;
 wire \u_enc_1/_098_ ;
 wire \u_enc_1/_099_ ;
 wire \u_enc_1/_100_ ;
 wire \u_enc_0/net541 ;
 wire \u_enc_1/_102_ ;
 wire \u_enc_1/_103_ ;
 wire \u_enc_1/_104_ ;
 wire \u_enc_1/_105_ ;
 wire \u_enc_1/_106_ ;
 wire \u_enc_1/_107_ ;
 wire \u_enc_1/_108_ ;
 wire \u_enc_0/net425 ;
 wire \u_enc_2/net423 ;
 wire \u_enc_1/_111_ ;
 wire \u_enc_1/_112_ ;
 wire \u_enc_1/_113_ ;
 wire \u_enc_1/_114_ ;
 wire \u_enc_1/_115_ ;
 wire \u_enc_1/_116_ ;
 wire \u_enc_1/_117_ ;
 wire \u_enc_1/_118_ ;
 wire \u_enc_1/_119_ ;
 wire \u_enc_1/_120_ ;
 wire \u_enc_1/_121_ ;
 wire \u_enc_1/_122_ ;
 wire \u_enc_1/_123_ ;
 wire \u_enc_1/_124_ ;
 wire \u_enc_1/_125_ ;
 wire \u_enc_1/_126_ ;
 wire \u_enc_1/_127_ ;
 wire \u_enc_1/_128_ ;
 wire \u_enc_1/_129_ ;
 wire \u_enc_1/_130_ ;
 wire \u_enc_1/_131_ ;
 wire \u_enc_1/_132_ ;
 wire \u_enc_1/_133_ ;
 wire \u_enc_1/_134_ ;
 wire \u_enc_1/_135_ ;
 wire \u_enc_1/_136_ ;
 wire \u_enc_1/_137_ ;
 wire \u_enc_1/_138_ ;
 wire \u_enc_1/_139_ ;
 wire \u_enc_1/_140_ ;
 wire \u_enc_1/_141_ ;
 wire \u_enc_1/_142_ ;
 wire \u_enc_1/_143_ ;
 wire \u_enc_1/_144_ ;
 wire \u_enc_1/_145_ ;
 wire \u_enc_1/_146_ ;
 wire \u_enc_1/_147_ ;
 wire \u_enc_1/_148_ ;
 wire \u_enc_1/_149_ ;
 wire \u_enc_1/_150_ ;
 wire \u_enc_1/_151_ ;
 wire \u_enc_1/_152_ ;
 wire \u_enc_1/_153_ ;
 wire \u_enc_1/_154_ ;
 wire \u_enc_1/_155_ ;
 wire \u_enc_1/_156_ ;
 wire \u_enc_1/_157_ ;
 wire \u_enc_1/_158_ ;
 wire \u_enc_1/_159_ ;
 wire \u_enc_1/_160_ ;
 wire \u_enc_1/_161_ ;
 wire \u_enc_1/_162_ ;
 wire \u_enc_1/_163_ ;
 wire \u_enc_1/_164_ ;
 wire \u_enc_1/_165_ ;
 wire \u_enc_1/_166_ ;
 wire \u_enc_1/_167_ ;
 wire \u_enc_1/_168_ ;
 wire \u_enc_1/_169_ ;
 wire \u_enc_1/_170_ ;
 wire \u_enc_1/_171_ ;
 wire \u_enc_1/_172_ ;
 wire \u_enc_1/_173_ ;
 wire \u_enc_1/_174_ ;
 wire \u_enc_1/_175_ ;
 wire \u_enc_1/_176_ ;
 wire \u_enc_1/_177_ ;
 wire \u_enc_1/_178_ ;
 wire \u_enc_1/_179_ ;
 wire clknet_1_0__leaf_clk_half_clk;
 wire \u_enc_1/_181_ ;
 wire \u_enc_1/_182_ ;
 wire \u_enc_1/_183_ ;
 wire \u_enc_1/_184_ ;
 wire \u_enc_1/_185_ ;
 wire \u_enc_1/_186_ ;
 wire \u_enc_1/_187_ ;
 wire \u_enc_1/_188_ ;
 wire \u_enc_1/_189_ ;
 wire \u_enc_1/_190_ ;
 wire \u_enc_1/_191_ ;
 wire \u_enc_1/_192_ ;
 wire \u_enc_1/_193_ ;
 wire \u_enc_1/_194_ ;
 wire \u_enc_1/_195_ ;
 wire \u_enc_1/_196_ ;
 wire \u_enc_1/_197_ ;
 wire \u_enc_1/_198_ ;
 wire \u_enc_1/_199_ ;
 wire \u_enc_1/_200_ ;
 wire \u_enc_1/_201_ ;
 wire \u_enc_1/_202_ ;
 wire \u_enc_1/_203_ ;
 wire \u_enc_1/_204_ ;
 wire \u_enc_1/de_s1 ;
 wire \u_enc_1/de_s2 ;
 wire \u_enc_1/de_s3 ;
 wire \u_enc_1/disp_pos_s3 ;
 wire \u_enc_1/disp_zero_s3 ;
 wire \u_enc_1/qm8_s3 ;
 wire \u_enc_1/use_xnor_s1 ;
 wire \u_enc_2/_001_ ;
 wire \u_enc_2/_002_ ;
 wire \u_enc_2/_003_ ;
 wire \u_enc_2/_004_ ;
 wire \u_enc_2/_005_ ;
 wire \u_enc_2/_006_ ;
 wire \u_enc_2/_007_ ;
 wire \u_enc_2/_008_ ;
 wire \u_enc_2/_009_ ;
 wire \u_enc_2/_010_ ;
 wire \u_enc_2/_011_ ;
 wire \u_enc_2/_012_ ;
 wire \u_enc_2/_013_ ;
 wire \u_enc_2/_014_ ;
 wire \u_enc_2/_015_ ;
 wire \u_enc_2/_016_ ;
 wire \u_enc_2/_017_ ;
 wire \u_enc_2/_018_ ;
 wire \u_enc_2/_019_ ;
 wire \u_enc_2/_020_ ;
 wire \u_enc_2/_021_ ;
 wire \u_enc_2/_022_ ;
 wire \u_enc_2/_023_ ;
 wire \u_enc_2/_024_ ;
 wire \u_enc_2/_025_ ;
 wire \u_enc_2/_026_ ;
 wire \u_enc_2/_027_ ;
 wire \u_enc_2/_028_ ;
 wire \u_enc_2/_029_ ;
 wire \u_enc_2/_030_ ;
 wire \u_enc_2/_031_ ;
 wire \u_enc_2/_032_ ;
 wire \u_enc_2/_033_ ;
 wire \u_enc_2/_034_ ;
 wire \u_enc_2/_035_ ;
 wire \u_enc_2/_036_ ;
 wire \u_enc_2/_037_ ;
 wire \u_enc_2/_038_ ;
 wire \u_enc_2/_039_ ;
 wire \u_enc_2/_040_ ;
 wire \u_enc_2/_041_ ;
 wire \u_enc_2/_042_ ;
 wire \u_enc_2/_043_ ;
 wire \u_enc_2/_044_ ;
 wire \u_enc_2/_045_ ;
 wire \u_enc_2/_046_ ;
 wire \u_enc_2/_047_ ;
 wire \u_enc_2/_048_ ;
 wire \u_enc_2/_049_ ;
 wire \u_enc_2/_050_ ;
 wire \u_enc_2/_051_ ;
 wire \u_enc_2/_052_ ;
 wire \u_enc_2/_053_ ;
 wire \u_enc_2/_054_ ;
 wire \u_enc_2/_055_ ;
 wire \u_enc_2/_056_ ;
 wire \u_enc_2/_057_ ;
 wire \u_enc_2/_058_ ;
 wire \u_enc_2/_059_ ;
 wire \u_enc_2/_060_ ;
 wire \u_enc_2/_061_ ;
 wire \u_enc_2/_062_ ;
 wire \u_enc_2/_063_ ;
 wire \u_enc_2/_064_ ;
 wire \u_enc_2/_065_ ;
 wire \u_enc_2/_066_ ;
 wire \u_enc_2/_067_ ;
 wire \u_enc_2/_068_ ;
 wire \u_enc_2/_069_ ;
 wire \u_enc_2/_070_ ;
 wire \u_enc_2/_071_ ;
 wire \u_enc_2/_072_ ;
 wire \u_enc_2/_073_ ;
 wire \u_enc_2/_074_ ;
 wire \u_enc_2/_075_ ;
 wire \u_enc_2/_076_ ;
 wire \u_enc_2/_077_ ;
 wire \u_enc_2/_078_ ;
 wire \u_enc_2/_079_ ;
 wire \u_enc_2/_080_ ;
 wire \u_enc_2/_081_ ;
 wire \u_enc_2/_082_ ;
 wire \u_enc_2/_083_ ;
 wire \u_enc_2/_084_ ;
 wire \u_enc_2/_085_ ;
 wire \u_enc_2/_086_ ;
 wire \u_enc_2/_087_ ;
 wire \u_enc_2/_088_ ;
 wire \u_enc_2/_089_ ;
 wire \u_enc_2/_090_ ;
 wire \u_enc_2/_091_ ;
 wire \u_enc_2/_092_ ;
 wire \u_enc_2/_093_ ;
 wire \u_enc_2/_094_ ;
 wire \u_enc_2/_095_ ;
 wire \u_enc_2/_096_ ;
 wire \u_enc_2/_097_ ;
 wire \u_enc_2/_098_ ;
 wire \u_enc_2/_099_ ;
 wire \u_enc_2/_100_ ;
 wire \u_enc_1/net530 ;
 wire \u_enc_2/_102_ ;
 wire \u_enc_2/_103_ ;
 wire \u_enc_2/_104_ ;
 wire \u_enc_2/_105_ ;
 wire \u_enc_2/_106_ ;
 wire \u_enc_2/_107_ ;
 wire \u_enc_2/_108_ ;
 wire \u_enc_0/net568 ;
 wire \u_enc_0/net566 ;
 wire \u_enc_2/_111_ ;
 wire \u_enc_2/_112_ ;
 wire \u_enc_2/_113_ ;
 wire \u_enc_2/_114_ ;
 wire \u_enc_2/_115_ ;
 wire \u_enc_2/_116_ ;
 wire \u_enc_2/_117_ ;
 wire \u_enc_2/_118_ ;
 wire \u_enc_2/_119_ ;
 wire \u_enc_2/_120_ ;
 wire \u_enc_2/_121_ ;
 wire \u_enc_2/_122_ ;
 wire \u_enc_2/_123_ ;
 wire \u_enc_2/_124_ ;
 wire \u_enc_2/_125_ ;
 wire \u_enc_2/_126_ ;
 wire \u_enc_2/_127_ ;
 wire \u_enc_2/_128_ ;
 wire \u_enc_2/_129_ ;
 wire \u_enc_2/_130_ ;
 wire \u_enc_2/_131_ ;
 wire \u_enc_2/_132_ ;
 wire \u_enc_2/_133_ ;
 wire \u_enc_2/_134_ ;
 wire \u_enc_2/_135_ ;
 wire \u_enc_2/_136_ ;
 wire \u_enc_2/_137_ ;
 wire \u_enc_2/_138_ ;
 wire \u_enc_2/_139_ ;
 wire \u_enc_2/_140_ ;
 wire \u_enc_2/_141_ ;
 wire \u_enc_2/_142_ ;
 wire \u_enc_2/_143_ ;
 wire \u_enc_2/_144_ ;
 wire \u_enc_2/_145_ ;
 wire \u_enc_2/_146_ ;
 wire \u_enc_2/_147_ ;
 wire \u_enc_2/_148_ ;
 wire \u_enc_2/_149_ ;
 wire \u_enc_2/_150_ ;
 wire \u_enc_2/_151_ ;
 wire \u_enc_2/_152_ ;
 wire \u_enc_2/_153_ ;
 wire \u_enc_2/_154_ ;
 wire \u_enc_2/_155_ ;
 wire \u_enc_2/_156_ ;
 wire \u_enc_2/_157_ ;
 wire \u_enc_2/_158_ ;
 wire \u_enc_2/_159_ ;
 wire \u_enc_2/_160_ ;
 wire \u_enc_2/_161_ ;
 wire \u_enc_2/_162_ ;
 wire \u_enc_2/_163_ ;
 wire \u_enc_2/_164_ ;
 wire \u_enc_2/_165_ ;
 wire \u_enc_2/_166_ ;
 wire \u_enc_2/_167_ ;
 wire \u_enc_2/_168_ ;
 wire \u_enc_2/_169_ ;
 wire \u_enc_2/_170_ ;
 wire \u_enc_2/_171_ ;
 wire \u_enc_2/_172_ ;
 wire \u_enc_2/_173_ ;
 wire \u_enc_2/_174_ ;
 wire \u_enc_2/_175_ ;
 wire \u_enc_2/_176_ ;
 wire \u_enc_2/_177_ ;
 wire \u_enc_2/_178_ ;
 wire \u_enc_2/_179_ ;
 wire clknet_leaf_2_clk_pix_regs;
 wire \u_enc_2/_181_ ;
 wire \u_enc_2/_182_ ;
 wire \u_enc_2/_183_ ;
 wire \u_enc_2/_184_ ;
 wire \u_enc_2/_185_ ;
 wire \u_enc_2/_186_ ;
 wire \u_enc_2/_187_ ;
 wire \u_enc_2/_188_ ;
 wire \u_enc_2/_189_ ;
 wire \u_enc_2/_190_ ;
 wire \u_enc_2/_191_ ;
 wire \u_enc_2/_192_ ;
 wire \u_enc_2/_193_ ;
 wire \u_enc_2/_194_ ;
 wire \u_enc_2/_195_ ;
 wire \u_enc_2/_196_ ;
 wire \u_enc_2/_197_ ;
 wire \u_enc_2/_198_ ;
 wire \u_enc_2/_199_ ;
 wire \u_enc_2/_200_ ;
 wire \u_enc_2/_201_ ;
 wire \u_enc_2/_202_ ;
 wire \u_enc_2/_203_ ;
 wire \u_enc_2/_204_ ;
 wire \u_enc_2/de_s1 ;
 wire \u_enc_2/de_s2 ;
 wire \u_enc_2/de_s3 ;
 wire \u_enc_2/disp_pos_s3 ;
 wire \u_enc_2/disp_zero_s3 ;
 wire \u_enc_2/qm8_s3 ;
 wire \u_enc_2/use_xnor_s1 ;
 wire \u_ser_0/_00_ ;
 wire \u_ser_0/_02_ ;
 wire \u_ser_0/_03_ ;
 wire \u_ser_0/_04_ ;
 wire \u_ser_0/_05_ ;
 wire \u_ser_0/_06_ ;
 wire \u_ser_0/_07_ ;
 wire \u_ser_0/_08_ ;
 wire \u_ser_0/_09_ ;
 wire \u_ser_0/_10_ ;
 wire \u_ser_0/_11_ ;
 wire \u_ser_0/_12_ ;
 wire \u_ser_0/_13_ ;
 wire \u_ser_0/_14_ ;
 wire \u_ser_0/_15_ ;
 wire \u_ser_0/_16_ ;
 wire \u_ser_0/_17_ ;
 wire \u_ser_0/_18_ ;
 wire \u_enc_0/net544 ;
 wire \u_ser_0/_20_ ;
 wire \u_ser_0/div_fb_q ;
 wire \u_ser_0/pix_d ;
 wire \u_ser_0/pix_dd ;
 wire \u_ser_1/_00_ ;
 wire \u_ser_1/_02_ ;
 wire \u_ser_1/_03_ ;
 wire \u_ser_1/_04_ ;
 wire \u_ser_1/_05_ ;
 wire \u_ser_1/_06_ ;
 wire \u_ser_1/_07_ ;
 wire \u_ser_1/_08_ ;
 wire \u_ser_1/_09_ ;
 wire \u_ser_1/_10_ ;
 wire \u_ser_1/_11_ ;
 wire \u_ser_1/_12_ ;
 wire \u_ser_1/_13_ ;
 wire \u_ser_1/_14_ ;
 wire \u_ser_1/_15_ ;
 wire \u_ser_1/_16_ ;
 wire \u_ser_1/_17_ ;
 wire \u_ser_1/_18_ ;
 wire \u_enc_1/net402 ;
 wire \u_ser_1/_20_ ;
 wire \u_ser_1/div_fb_q ;
 wire \u_ser_1/pix_d ;
 wire \u_ser_1/pix_dd ;
 wire \u_ser_2/_00_ ;
 wire \u_ser_2/_02_ ;
 wire \u_ser_2/_03_ ;
 wire \u_ser_2/_04_ ;
 wire \u_ser_2/_05_ ;
 wire \u_ser_2/_06_ ;
 wire \u_ser_2/_07_ ;
 wire \u_ser_2/_08_ ;
 wire \u_ser_2/_09_ ;
 wire \u_ser_2/_10_ ;
 wire \u_ser_2/_11_ ;
 wire \u_ser_2/_12_ ;
 wire \u_ser_2/_13_ ;
 wire \u_ser_2/_14_ ;
 wire \u_ser_2/_15_ ;
 wire \u_ser_2/_16_ ;
 wire \u_ser_2/_17_ ;
 wire \u_ser_2/_18_ ;
 wire \u_enc_1/net406 ;
 wire \u_ser_2/_20_ ;
 wire \u_ser_2/div_fb_q ;
 wire \u_ser_2/pix_d ;
 wire \u_ser_2/pix_dd ;
 wire \u_ser_clk/_00_ ;
 wire \u_ser_clk/_02_ ;
 wire \u_ser_clk/_03_ ;
 wire \u_ser_clk/_04_ ;
 wire \u_ser_clk/_05_ ;
 wire \u_ser_clk/_06_ ;
 wire \u_ser_clk/_07_ ;
 wire \u_ser_clk/_08_ ;
 wire \u_ser_clk/_09_ ;
 wire \u_ser_clk/_10_ ;
 wire \u_ser_clk/_11_ ;
 wire \u_ser_clk/_12_ ;
 wire \u_ser_clk/_13_ ;
 wire \u_ser_clk/_14_ ;
 wire \u_ser_clk/_15_ ;
 wire \u_ser_clk/_16_ ;
 wire \u_ser_clk/_17_ ;
 wire \u_ser_clk/_18_ ;
 wire \u_enc_0/net556 ;
 wire \u_ser_clk/_20_ ;
 wire \u_ser_clk/div_fb_q ;
 wire \u_ser_clk/pix_d ;
 wire \u_ser_clk/pix_dd ;
 wire \u_enc_2/net1 ;
 wire \u_enc_2/net2 ;
 wire \u_enc_2/net3 ;
 wire \u_enc_1/net4 ;
 wire \u_enc_1/net5 ;
 wire \u_enc_1/net6 ;
 wire \u_enc_0/net7 ;
 wire \u_enc_0/net8 ;
 wire \u_enc_0/net9 ;
 wire \u_enc_1/net430 ;
 wire \u_enc_0/net434 ;
 wire \u_enc_2/net438 ;
 wire \u_enc_2/net13 ;
 wire \u_enc_2/net14 ;
 wire \u_enc_2/net15 ;
 wire \u_enc_2/net16 ;
 wire \u_enc_2/net288 ;
 wire \u_enc_1/net441 ;
 wire clknet_leaf_11_clk_pix_regs;
 wire \u_enc_1/net20 ;
 wire \u_enc_1/net21 ;
 wire \u_enc_1/net22 ;
 wire \u_enc_1/net23 ;
 wire \u_enc_0/net442 ;
 wire \u_enc_0/net443 ;
 wire \u_enc_0/net444 ;
 wire \u_enc_0/net27 ;
 wire \u_enc_0/net28 ;
 wire \u_enc_0/net29 ;
 wire \u_enc_0/net30 ;
 wire \u_enc_2/net562 ;
 wire \u_enc_2/net445 ;
 wire \u_enc_2/net446 ;
 wire \u_enc_2/net453 ;
 wire clknet_leaf_1_clk_pix_regs;
 wire \u_enc_2/net561 ;
 wire clknet_leaf_9_clk_pix_regs;
 wire clknet_leaf_10_clk_pix_regs;
 wire \u_enc_1/net447 ;
 wire \u_enc_1/net448 ;
 wire clknet_leaf_8_clk_pix_regs;
 wire \u_enc_2/net470 ;
 wire \u_enc_0/net436 ;
 wire \u_enc_1/net563 ;
 wire \u_enc_1/net457 ;
 wire clknet_0_clk_half_clk;
 wire \u_enc_0/net560 ;
 wire clknet_leaf_6_clk_pix_regs;
 wire clknet_leaf_7_clk_pix_regs;
 wire \u_enc_1/net559 ;
 wire \u_enc_0/net449 ;
 wire \u_enc_0/net450 ;
 wire \u_enc_1/net478 ;
 wire \u_enc_1/net534 ;
 wire \u_enc_0/net420 ;
 wire \u_enc_0/net461 ;
 wire clknet_1_1__leaf_clk_half_0;
 wire \u_enc_2/net558 ;
 wire clknet_leaf_4_clk_pix_regs;
 wire clknet_leaf_5_clk_pix_regs;
 wire \u_enc_0/net557 ;
 wire \u_enc_2/net451 ;
 wire clknet_leaf_3_clk_pix_regs;
 wire \u_enc_0/net486 ;
 wire \u_enc_2/net503 ;
 wire \u_enc_2/net412 ;
 wire \u_enc_2/net452 ;
 wire \u_enc_2/net454 ;
 wire clknet_leaf_0_clk_pix_regs;
 wire \u_enc_0/net497 ;
 wire clknet_0_clk_pix;
 wire clknet_1_0__leaf_clk_pix;
 wire clknet_1_1__leaf_clk_pix;
 wire \u_enc_1/net564 ;
 wire \u_enc_1/net565 ;
 wire \u_enc_0/net567 ;
 wire \u_enc_1/net455 ;
 wire clknet_1_1__leaf_clk_half_clk;
 wire \u_enc_1/net456 ;
 wire \u_enc_1/net458 ;
 wire clknet_1_1__leaf_clk_half_2;
 wire \u_enc_2/net468 ;
 wire clknet_1_1__leaf_clk_half_1;
 wire clknet_0_clk_half_2;
 wire clknet_1_0__leaf_clk_half_2;
 wire \u_enc_0/net421 ;
 wire net422;
 wire \u_enc_1/net424 ;
 wire \u_enc_0/net459 ;
 wire clknet_1_0__leaf_clk_half_1;
 wire \u_enc_0/net460 ;
 wire \u_enc_0/net462 ;
 wire clknet_1_0__leaf_clk_half_0;
 wire \u_enc_2/net463 ;
 wire clknet_1_0__leaf_clk_bit;
 wire clknet_1_1__leaf_clk_bit;
 wire clknet_0_clk_half_0;
 wire \u_enc_2/net553 ;
 wire \u_enc_1/net508 ;
 wire \u_enc_1/net510 ;
 wire \u_enc_2/net464 ;
 wire clknet_0_clk_bit;
 wire \u_enc_0/net407 ;
 wire \u_ser_1/net489 ;
 wire \u_enc_2/net500 ;
 wire \u_ser_0/net490 ;
 wire \u_enc_1/net403 ;
 wire \u_enc_0/net405 ;
 wire \u_enc_0/net404 ;
 wire \u_enc_2/net491 ;
 wire \u_enc_0/net546 ;
 wire \u_enc_0/net548 ;
 wire \u_enc_2/net401 ;
 wire \u_enc_1/net535 ;
 wire \u_enc_2/net492 ;
 wire \u_enc_1/net533 ;
 wire \u_enc_0/net543 ;
 wire \u_enc_0/net542 ;
 wire \u_enc_2/net465 ;
 wire \u_enc_2/net466 ;
 wire \u_enc_2/net467 ;
 wire \u_enc_1/net476 ;
 wire \u_enc_2/net469 ;
 wire \u_enc_1/net471 ;
 wire \u_enc_1/net472 ;
 wire \u_enc_2/net426 ;
 wire \u_enc_1/net473 ;
 wire \u_enc_1/net474 ;
 wire \u_enc_1/net475 ;
 wire \u_enc_0/net484 ;
 wire \u_enc_1/net477 ;
 wire \u_enc_0/net479 ;
 wire \u_enc_0/net480 ;
 wire \u_enc_0/net516 ;
 wire \u_enc_0/net481 ;
 wire \u_enc_0/net482 ;
 wire \u_enc_0/net483 ;
 wire \u_enc_1/net494 ;
 wire \u_enc_0/net485 ;
 wire \u_ser_clk/net487 ;
 wire \u_ser_2/net488 ;
 wire \u_enc_2/net501 ;
 wire \u_enc_2/net493 ;
 wire \u_enc_1/net532 ;
 wire \u_enc_1/net495 ;
 wire \u_enc_1/net531 ;
 wire \u_enc_2/net526 ;
 wire \u_enc_1/net496 ;
 wire \u_enc_2/net524 ;
 wire \u_enc_0/net498 ;
 wire \u_enc_2/net523 ;
 wire \u_enc_2/net521 ;
 wire \u_enc_2/net522 ;
 wire \u_enc_0/net499 ;
 wire \u_enc_0/net518 ;
 wire \u_enc_1/net554 ;
 wire \u_enc_1/net512 ;
 wire \u_enc_2/net505 ;
 wire \u_enc_2/net159 ;
 wire \u_enc_2/net160 ;
 wire \u_enc_2/net161 ;
 wire \u_enc_2/net162 ;
 wire \u_enc_1/net555 ;
 wire \u_enc_2/net502 ;
 wire \u_enc_2/net165 ;
 wire \u_enc_2/net166 ;
 wire \u_enc_2/net167 ;
 wire \u_enc_2/net525 ;
 wire \u_enc_1/net529 ;
 wire \u_enc_2/net527 ;
 wire \u_enc_2/net504 ;
 wire \u_enc_2/net506 ;
 wire \u_enc_2/net173 ;
 wire \u_enc_2/net174 ;
 wire \u_enc_2/net175 ;
 wire \u_enc_2/net176 ;
 wire \u_enc_2/net177 ;
 wire \u_enc_2/net178 ;
 wire \u_enc_2/net179 ;
 wire \u_enc_2/net180 ;
 wire \u_enc_1/net507 ;
 wire \u_enc_0/net545 ;
 wire \u_enc_2/net183 ;
 wire \u_enc_2/net184 ;
 wire \u_enc_2/net185 ;
 wire \u_enc_2/net186 ;
 wire \u_enc_2/net187 ;
 wire \u_enc_2/net188 ;
 wire \u_enc_2/net189 ;
 wire \u_enc_2/net190 ;
 wire \u_enc_1/net191 ;
 wire \u_enc_1/net192 ;
 wire \u_enc_1/net193 ;
 wire \u_enc_1/net194 ;
 wire \u_enc_0/net550 ;
 wire \u_enc_0/net551 ;
 wire \u_enc_1/net197 ;
 wire \u_enc_1/net198 ;
 wire \u_enc_1/net199 ;
 wire \u_enc_0/net540 ;
 wire \u_enc_1/net536 ;
 wire \u_enc_1/net538 ;
 wire \u_enc_1/net511 ;
 wire \u_enc_1/net513 ;
 wire \u_enc_1/net205 ;
 wire \u_enc_1/net206 ;
 wire \u_enc_1/net207 ;
 wire \u_enc_1/net208 ;
 wire \u_enc_1/net209 ;
 wire \u_enc_1/net210 ;
 wire \u_enc_1/net211 ;
 wire \u_enc_1/net212 ;
 wire \u_enc_1/net539 ;
 wire \u_enc_0/net517 ;
 wire \u_enc_1/net215 ;
 wire \u_enc_1/net216 ;
 wire \u_enc_1/net217 ;
 wire \u_enc_1/net218 ;
 wire \u_enc_1/net219 ;
 wire \u_enc_1/net220 ;
 wire \u_enc_1/net221 ;
 wire \u_enc_1/net222 ;
 wire \u_enc_0/net223 ;
 wire \u_enc_0/net224 ;
 wire \u_enc_0/net225 ;
 wire \u_enc_1/net537 ;
 wire \u_enc_0/net515 ;
 wire \u_enc_0/net228 ;
 wire \u_enc_0/net229 ;
 wire \u_enc_0/net230 ;
 wire \u_enc_0/net547 ;
 wire \u_enc_0/net549 ;
 wire \u_enc_2/net552 ;
 wire \u_enc_2/net528 ;
 wire \u_enc_0/net235 ;
 wire \u_enc_0/net236 ;
 wire \u_enc_0/net237 ;
 wire \u_enc_0/net238 ;
 wire \u_enc_0/net239 ;
 wire \u_enc_0/net240 ;
 wire \u_enc_0/net241 ;
 wire \u_enc_0/net242 ;
 wire \u_enc_2/net519 ;
 wire \u_enc_2/net520 ;
 wire \u_enc_0/net245 ;
 wire \u_enc_0/net246 ;
 wire \u_enc_0/net247 ;
 wire \u_enc_0/net248 ;
 wire \u_enc_0/net249 ;
 wire \u_enc_0/net250 ;
 wire \u_enc_0/net251 ;
 wire \u_enc_0/net252 ;
 wire \u_ser_clk/net253 ;
 wire \u_ser_clk/net254 ;
 wire \u_ser_clk/net255 ;
 wire \u_ser_2/net256 ;
 wire \u_ser_2/net257 ;
 wire \u_ser_2/net258 ;
 wire \u_ser_1/net259 ;
 wire \u_ser_1/net260 ;
 wire \u_ser_1/net261 ;
 wire \u_ser_0/net262 ;
 wire clk_pix_regs;
 wire \u_ser_0/net264 ;
 wire \u_enc_2/net265 ;
 wire \u_enc_2/net266 ;
 wire \u_enc_1/net267 ;
 wire \u_enc_1/net268 ;
 wire \u_enc_0/net269 ;
 wire \u_enc_0/net270 ;
 wire net271;
 wire net272;
 wire net273;
 wire net274;
 wire \u_enc_2/net427 ;
 wire \u_enc_2/net428 ;
 wire \u_enc_2/net429 ;
 wire \u_enc_1/net431 ;
 wire \u_enc_1/net432 ;
 wire \u_enc_1/net433 ;
 wire \u_enc_0/net435 ;
 wire \u_enc_0/net437 ;
 wire \u_enc_2/net439 ;
 wire \u_enc_1/net440 ;
 wire clknet_leaf_12_clk_pix_regs;
 wire clknet_leaf_13_clk_pix_regs;
 wire clknet_leaf_14_clk_pix_regs;
 wire clknet_leaf_15_clk_pix_regs;
 wire clknet_leaf_16_clk_pix_regs;
 wire clknet_leaf_17_clk_pix_regs;
 wire clknet_leaf_18_clk_pix_regs;
 wire clknet_leaf_19_clk_pix_regs;
 wire clknet_leaf_20_clk_pix_regs;
 wire clknet_leaf_21_clk_pix_regs;
 wire clknet_leaf_22_clk_pix_regs;
 wire clknet_leaf_23_clk_pix_regs;
 wire clknet_leaf_24_clk_pix_regs;
 wire clknet_leaf_25_clk_pix_regs;
 wire clknet_leaf_26_clk_pix_regs;
 wire clknet_leaf_27_clk_pix_regs;
 wire clknet_leaf_28_clk_pix_regs;
 wire clknet_leaf_29_clk_pix_regs;
 wire clknet_0_clk_pix_regs;
 wire clknet_2_0__leaf_clk_pix_regs;
 wire clknet_2_1__leaf_clk_pix_regs;
 wire clknet_2_2__leaf_clk_pix_regs;
 wire clknet_2_3__leaf_clk_pix_regs;
 wire \u_enc_2/net572 ;
 wire \u_enc_1/net573 ;
 wire \u_enc_1/net574 ;
 wire \u_enc_1/net575 ;
 wire \u_enc_2/net576 ;
 wire \u_enc_1/net577 ;
 wire \u_enc_2/net578 ;
 wire \u_enc_2/net579 ;
 wire \u_enc_0/net580 ;
 wire \u_enc_2/net581 ;
 wire \u_enc_0/net582 ;
 wire \u_enc_0/net583 ;
 wire \u_enc_0/net584 ;
 wire \u_enc_2/net585 ;
 wire \u_enc_0/net586 ;
 wire \u_enc_2/net587 ;
 wire \u_enc_0/net588 ;
 wire \u_enc_0/net589 ;
 wire \u_enc_0/net590 ;
 wire \u_enc_2/net591 ;
 wire \u_enc_2/net592 ;
 wire \u_enc_1/net593 ;
 wire \u_enc_0/net594 ;
 wire \u_enc_1/net595 ;
 wire net596;
 wire \u_enc_2/net597 ;
 wire \u_enc_0/net598 ;
 wire \u_enc_1/net599 ;
 wire \u_enc_1/net600 ;
 wire \u_enc_1/net601 ;
 wire \u_enc_2/net602 ;
 wire \u_enc_0/net603 ;
 wire net604;
 wire \u_enc_1/net605 ;
 wire \u_enc_1/net606 ;
 wire net607;
 wire [9:0] char_0;
 wire [9:0] char_1;
 wire [9:0] char_2;
 wire [9:0] \u_enc_0/_000_ ;
 wire [7:0] \u_enc_0/cnt ;
 wire [2:0] \u_enc_0/ctrl_code ;
 wire [1:0] \u_enc_0/ctrl_s1 ;
 wire [1:0] \u_enc_0/ctrl_s2 ;
 wire [1:0] \u_enc_0/ctrl_s3 ;
 wire [7:0] \u_enc_0/d_s1 ;
 wire [4:0] \u_enc_0/delta_invert_next ;
 wire [6:0] \u_enc_0/delta_invert_s3 ;
 wire [4:0] \u_enc_0/delta_keep_next ;
 wire [6:0] \u_enc_0/delta_keep_s3 ;
 wire [5:0] \u_enc_0/disparity ;
 wire [6:0] \u_enc_0/p ;
 wire [8:0] \u_enc_0/qm_s2 ;
 wire [9:0] \u_enc_0/word_invert_s3 ;
 wire [7:0] \u_enc_0/word_keep_s3 ;
 wire [9:0] \u_enc_1/_000_ ;
 wire [7:0] \u_enc_1/cnt ;
 wire [2:0] \u_enc_1/ctrl_code ;
 wire [1:0] \u_enc_1/ctrl_s1 ;
 wire [1:0] \u_enc_1/ctrl_s2 ;
 wire [1:0] \u_enc_1/ctrl_s3 ;
 wire [7:0] \u_enc_1/d_s1 ;
 wire [4:0] \u_enc_1/delta_invert_next ;
 wire [6:0] \u_enc_1/delta_invert_s3 ;
 wire [4:0] \u_enc_1/delta_keep_next ;
 wire [6:0] \u_enc_1/delta_keep_s3 ;
 wire [5:0] \u_enc_1/disparity ;
 wire [6:0] \u_enc_1/p ;
 wire [8:0] \u_enc_1/qm_s2 ;
 wire [9:0] \u_enc_1/word_invert_s3 ;
 wire [7:0] \u_enc_1/word_keep_s3 ;
 wire [9:0] \u_enc_2/_000_ ;
 wire [7:0] \u_enc_2/cnt ;
 wire [2:0] \u_enc_2/ctrl_code ;
 wire [1:0] \u_enc_2/ctrl_s1 ;
 wire [1:0] \u_enc_2/ctrl_s2 ;
 wire [1:0] \u_enc_2/ctrl_s3 ;
 wire [7:0] \u_enc_2/d_s1 ;
 wire [4:0] \u_enc_2/delta_invert_next ;
 wire [6:0] \u_enc_2/delta_invert_s3 ;
 wire [4:0] \u_enc_2/delta_keep_next ;
 wire [6:0] \u_enc_2/delta_keep_s3 ;
 wire [5:0] \u_enc_2/disparity ;
 wire [6:0] \u_enc_2/p ;
 wire [8:0] \u_enc_2/qm_s2 ;
 wire [9:0] \u_enc_2/word_invert_s3 ;
 wire [7:0] \u_enc_2/word_keep_s3 ;
 wire [9:0] \u_ser_0/_01_ ;
 wire [9:0] \u_ser_0/sh ;
 wire [9:0] \u_ser_1/_01_ ;
 wire [9:0] \u_ser_1/sh ;
 wire [9:0] \u_ser_2/_01_ ;
 wire [9:0] \u_ser_2/sh ;
 wire [9:0] \u_ser_clk/_01_ ;
 wire [9:0] \u_ser_clk/sh ;

 sky130_fd_sc_hd__diode_2 ANTENNA_1 (.DIODE(ctrl_2[0]));
 sky130_fd_sc_hd__conb_1 _10_ (.HI(_00_));
 sky130_fd_sc_hd__conb_1 _11_ (.HI(_01_));
 sky130_fd_sc_hd__conb_1 _12_ (.HI(_02_));
 sky130_fd_sc_hd__conb_1 _13_ (.HI(_03_));
 sky130_fd_sc_hd__conb_1 _14_ (.HI(_04_));
 sky130_fd_sc_hd__conb_1 _15_ (.LO(_05_));
 sky130_fd_sc_hd__conb_1 _16_ (.LO(_06_));
 sky130_fd_sc_hd__conb_1 _17_ (.LO(_07_));
 sky130_fd_sc_hd__conb_1 _18_ (.LO(_08_));
 sky130_fd_sc_hd__conb_1 _19_ (.LO(_09_));
 sky130_fd_sc_hd__buf_4 clkbuf_0_clk_bit (.A(clk_bit),
    .X(clknet_0_clk_bit));
 sky130_fd_sc_hd__buf_4 clkbuf_0_clk_half_0 (.A(clk_half_0),
    .X(clknet_0_clk_half_0));
 sky130_fd_sc_hd__buf_4 clkbuf_0_clk_half_1 (.A(clk_half_1),
    .X(clknet_0_clk_half_1));
 sky130_fd_sc_hd__buf_4 clkbuf_0_clk_half_2 (.A(clk_half_2),
    .X(clknet_0_clk_half_2));
 sky130_fd_sc_hd__buf_4 clkbuf_0_clk_half_clk (.A(clk_half_clk),
    .X(clknet_0_clk_half_clk));
 sky130_fd_sc_hd__buf_4 clkbuf_0_clk_pix (.A(clk_pix),
    .X(clknet_0_clk_pix));
 sky130_fd_sc_hd__buf_4 clkbuf_0_clk_pix_regs (.A(clk_pix_regs),
    .X(clknet_0_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_1_0__f_clk_bit (.A(clknet_0_clk_bit),
    .X(clknet_1_0__leaf_clk_bit));
 sky130_fd_sc_hd__buf_4 clkbuf_1_0__f_clk_half_0 (.A(clknet_0_clk_half_0),
    .X(clknet_1_0__leaf_clk_half_0));
 sky130_fd_sc_hd__buf_4 clkbuf_1_0__f_clk_half_1 (.A(clknet_0_clk_half_1),
    .X(clknet_1_0__leaf_clk_half_1));
 sky130_fd_sc_hd__buf_4 clkbuf_1_0__f_clk_half_2 (.A(clknet_0_clk_half_2),
    .X(clknet_1_0__leaf_clk_half_2));
 sky130_fd_sc_hd__buf_4 clkbuf_1_0__f_clk_half_clk (.A(clknet_0_clk_half_clk),
    .X(clknet_1_0__leaf_clk_half_clk));
 sky130_fd_sc_hd__buf_4 clkbuf_1_0__f_clk_pix (.A(clknet_0_clk_pix),
    .X(clknet_1_0__leaf_clk_pix));
 sky130_fd_sc_hd__buf_4 clkbuf_1_1__f_clk_bit (.A(clknet_0_clk_bit),
    .X(clknet_1_1__leaf_clk_bit));
 sky130_fd_sc_hd__buf_4 clkbuf_1_1__f_clk_half_0 (.A(clknet_0_clk_half_0),
    .X(clknet_1_1__leaf_clk_half_0));
 sky130_fd_sc_hd__buf_4 clkbuf_1_1__f_clk_half_1 (.A(clknet_0_clk_half_1),
    .X(clknet_1_1__leaf_clk_half_1));
 sky130_fd_sc_hd__buf_4 clkbuf_1_1__f_clk_half_2 (.A(clknet_0_clk_half_2),
    .X(clknet_1_1__leaf_clk_half_2));
 sky130_fd_sc_hd__buf_4 clkbuf_1_1__f_clk_half_clk (.A(clknet_0_clk_half_clk),
    .X(clknet_1_1__leaf_clk_half_clk));
 sky130_fd_sc_hd__buf_4 clkbuf_1_1__f_clk_pix (.A(clknet_0_clk_pix),
    .X(clknet_1_1__leaf_clk_pix));
 sky130_fd_sc_hd__buf_4 clkbuf_2_0__f_clk_pix_regs (.A(clknet_0_clk_pix_regs),
    .X(clknet_2_0__leaf_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_2_1__f_clk_pix_regs (.A(clknet_0_clk_pix_regs),
    .X(clknet_2_1__leaf_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_2_2__f_clk_pix_regs (.A(clknet_0_clk_pix_regs),
    .X(clknet_2_2__leaf_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_2_3__f_clk_pix_regs (.A(clknet_0_clk_pix_regs),
    .X(clknet_2_3__leaf_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_0_clk_pix_regs (.A(clknet_2_0__leaf_clk_pix_regs),
    .X(clknet_leaf_0_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_10_clk_pix_regs (.A(clknet_2_2__leaf_clk_pix_regs),
    .X(clknet_leaf_10_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_11_clk_pix_regs (.A(clknet_2_2__leaf_clk_pix_regs),
    .X(clknet_leaf_11_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_12_clk_pix_regs (.A(clknet_2_3__leaf_clk_pix_regs),
    .X(clknet_leaf_12_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_13_clk_pix_regs (.A(clknet_2_3__leaf_clk_pix_regs),
    .X(clknet_leaf_13_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_14_clk_pix_regs (.A(clknet_2_3__leaf_clk_pix_regs),
    .X(clknet_leaf_14_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_15_clk_pix_regs (.A(clknet_2_3__leaf_clk_pix_regs),
    .X(clknet_leaf_15_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_16_clk_pix_regs (.A(clknet_2_3__leaf_clk_pix_regs),
    .X(clknet_leaf_16_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_17_clk_pix_regs (.A(clknet_2_3__leaf_clk_pix_regs),
    .X(clknet_leaf_17_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_18_clk_pix_regs (.A(clknet_2_3__leaf_clk_pix_regs),
    .X(clknet_leaf_18_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_19_clk_pix_regs (.A(clknet_2_1__leaf_clk_pix_regs),
    .X(clknet_leaf_19_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_1_clk_pix_regs (.A(clknet_2_0__leaf_clk_pix_regs),
    .X(clknet_leaf_1_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_20_clk_pix_regs (.A(clknet_2_1__leaf_clk_pix_regs),
    .X(clknet_leaf_20_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_21_clk_pix_regs (.A(clknet_2_1__leaf_clk_pix_regs),
    .X(clknet_leaf_21_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_22_clk_pix_regs (.A(clknet_2_1__leaf_clk_pix_regs),
    .X(clknet_leaf_22_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_23_clk_pix_regs (.A(clknet_2_1__leaf_clk_pix_regs),
    .X(clknet_leaf_23_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_24_clk_pix_regs (.A(clknet_2_1__leaf_clk_pix_regs),
    .X(clknet_leaf_24_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_25_clk_pix_regs (.A(clknet_2_1__leaf_clk_pix_regs),
    .X(clknet_leaf_25_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_26_clk_pix_regs (.A(clknet_2_0__leaf_clk_pix_regs),
    .X(clknet_leaf_26_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_27_clk_pix_regs (.A(clknet_2_0__leaf_clk_pix_regs),
    .X(clknet_leaf_27_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_28_clk_pix_regs (.A(clknet_2_0__leaf_clk_pix_regs),
    .X(clknet_leaf_28_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_29_clk_pix_regs (.A(clknet_2_0__leaf_clk_pix_regs),
    .X(clknet_leaf_29_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_2_clk_pix_regs (.A(clknet_2_0__leaf_clk_pix_regs),
    .X(clknet_leaf_2_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_3_clk_pix_regs (.A(clknet_2_0__leaf_clk_pix_regs),
    .X(clknet_leaf_3_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_4_clk_pix_regs (.A(clknet_2_2__leaf_clk_pix_regs),
    .X(clknet_leaf_4_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_5_clk_pix_regs (.A(clknet_2_2__leaf_clk_pix_regs),
    .X(clknet_leaf_5_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_6_clk_pix_regs (.A(clknet_2_2__leaf_clk_pix_regs),
    .X(clknet_leaf_6_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_7_clk_pix_regs (.A(clknet_2_2__leaf_clk_pix_regs),
    .X(clknet_leaf_7_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_8_clk_pix_regs (.A(clknet_2_2__leaf_clk_pix_regs),
    .X(clknet_leaf_8_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_leaf_9_clk_pix_regs (.A(clknet_2_2__leaf_clk_pix_regs),
    .X(clknet_leaf_9_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkbuf_regs_0_ (.A(clk_pix),
    .X(clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkload0 (.A(clknet_2_1__leaf_clk_pix_regs));
 sky130_fd_sc_hd__buf_4 clkload1 (.A(clknet_2_3__leaf_clk_pix_regs));
 sky130_fd_sc_hd__inv_1 clkload10 (.A(clknet_leaf_5_clk_pix_regs));
 sky130_fd_sc_hd__clkinv_1 clkload11 (.A(clknet_leaf_7_clk_pix_regs));
 sky130_fd_sc_hd__clkinv_1 clkload12 (.A(clknet_leaf_8_clk_pix_regs));
 sky130_fd_sc_hd__clkinvlp_2 clkload13 (.A(clknet_leaf_12_clk_pix_regs));
 sky130_fd_sc_hd__clkinv_1 clkload14 (.A(clknet_leaf_13_clk_pix_regs));
 sky130_fd_sc_hd__clkinv_1 clkload15 (.A(clknet_leaf_14_clk_pix_regs));
 sky130_fd_sc_hd__clkinv_1 clkload16 (.A(clknet_leaf_15_clk_pix_regs));
 sky130_fd_sc_hd__clkinvlp_2 clkload17 (.A(clknet_leaf_17_clk_pix_regs));
 sky130_fd_sc_hd__inv_1 clkload18 (.A(clknet_leaf_18_clk_pix_regs));
 sky130_fd_sc_hd__inv_1 clkload2 (.A(clknet_leaf_3_clk_pix_regs));
 sky130_fd_sc_hd__inv_1 clkload3 (.A(clknet_leaf_27_clk_pix_regs));
 sky130_fd_sc_hd__clkinv_4 clkload4 (.A(clknet_leaf_29_clk_pix_regs));
 sky130_fd_sc_hd__inv_1 clkload5 (.A(clknet_leaf_20_clk_pix_regs));
 sky130_fd_sc_hd__inv_1 clkload6 (.A(clknet_leaf_21_clk_pix_regs));
 sky130_fd_sc_hd__inv_1 clkload7 (.A(clknet_leaf_24_clk_pix_regs));
 sky130_fd_sc_hd__inv_1 clkload8 (.A(clknet_leaf_25_clk_pix_regs));
 sky130_fd_sc_hd__inv_1 clkload9 (.A(clknet_leaf_4_clk_pix_regs));
 sky130_fd_sc_hd__clkbuf_4 fanout271 (.A(rst),
    .X(net271));
 sky130_fd_sc_hd__buf_2 fanout272 (.A(rst),
    .X(net272));
 sky130_fd_sc_hd__buf_4 fanout273 (.A(rst),
    .X(net273));
 sky130_fd_sc_hd__buf_2 fanout274 (.A(rst),
    .X(net274));
 sky130_fd_sc_hd__clkbuf_2 hold596 (.A(net272),
    .X(net596));
 sky130_fd_sc_hd__clkbuf_2 hold604 (.A(net271),
    .X(net604));
 sky130_fd_sc_hd__dlygate4sd3_1 hold607 (.A(net273),
    .X(net607));
 sky130_fd_sc_hd__buf_1 \u_enc_0/_205_  (.A(net273),
    .X(\u_enc_0/_072_ ));
 sky130_fd_sc_hd__clkinv_1 \u_enc_0/_206_  (.A(\u_enc_0/net269 ),
    .Y(\u_enc_0/_000_ [9]));
 sky130_fd_sc_hd__buf_1 \u_enc_0/_207_  (.A(\u_enc_0/net269 ),
    .X(\u_enc_0/_073_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_208_  (.A(\u_enc_0/net252 ),
    .B(\u_enc_0/net551 ),
    .Y(\u_enc_0/_001_ ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/_209_  (.A(\u_enc_0/net270 ),
    .X(\u_enc_0/_074_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_210_  (.A(\u_enc_0/net245 ),
    .B_N(\u_enc_0/de_s1 ),
    .Y(\u_enc_0/_002_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_211_  (.A(\u_enc_0/net245 ),
    .B_N(\u_enc_0/ctrl_s1 [1]),
    .Y(\u_enc_0/_003_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_212_  (.A(\u_enc_0/net245 ),
    .B_N(\u_enc_0/net586 ),
    .Y(\u_enc_0/_004_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_0/_213_  (.A(data_0[0]),
    .B(data_0[1]),
    .C(data_0[3]),
    .X(\u_enc_0/_075_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_214_  (.A(data_0[0]),
    .B(data_0[1]),
    .Y(\u_enc_0/_076_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_215_  (.A(data_0[3]),
    .B(\u_enc_0/_076_ ),
    .Y(\u_enc_0/_077_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_0/_216_  (.A(data_0[6]),
    .B(data_0[5]),
    .C(\u_enc_0/net517 ),
    .X(\u_enc_0/_078_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_0/_217_  (.A(\u_enc_0/_075_ ),
    .B(\u_enc_0/_078_ ),
    .X(\u_enc_0/_079_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_0/_218_  (.A(\u_enc_0/net594 ),
    .Y(\u_enc_0/_080_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_219_  (.A(data_0[0]),
    .B(\u_enc_0/_080_ ),
    .Y(\u_enc_0/_081_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_220_  (.A(data_0[6]),
    .B(\u_enc_0/net517 ),
    .Y(\u_enc_0/_082_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_221_  (.A(data_0[5]),
    .B(\u_enc_0/net499 ),
    .Y(\u_enc_0/_083_ ));
 sky130_fd_sc_hd__o211a_1 \u_enc_0/_222_  (.A1(data_0[7]),
    .A2(\u_enc_0/_079_ ),
    .B1(\u_enc_0/net486 ),
    .C1(data_0[4]),
    .X(\u_enc_0/_084_ ));
 sky130_fd_sc_hd__o32a_1 \u_enc_0/_223_  (.A1(data_0[4]),
    .A2(data_0[7]),
    .A3(\u_enc_0/net486 ),
    .B1(\u_enc_0/_078_ ),
    .B2(\u_enc_0/_075_ ),
    .X(\u_enc_0/_085_ ));
 sky130_fd_sc_hd__o22ai_1 \u_enc_0/_224_  (.A1(\u_enc_0/_079_ ),
    .A2(\u_enc_0/_081_ ),
    .B1(\u_enc_0/_084_ ),
    .B2(\u_enc_0/_085_ ),
    .Y(\u_enc_0/_086_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_0/_225_  (.A1(data_0[4]),
    .A2(\u_enc_0/net486 ),
    .B1(data_0[7]),
    .Y(\u_enc_0/_087_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_226_  (.A1(data_0[4]),
    .A2(\u_enc_0/net486 ),
    .B1(\u_enc_0/_079_ ),
    .Y(\u_enc_0/_088_ ));
 sky130_fd_sc_hd__a22oi_1 \u_enc_0/_227_  (.A1(data_0[0]),
    .A2(\u_enc_0/_080_ ),
    .B1(\u_enc_0/_087_ ),
    .B2(\u_enc_0/_088_ ),
    .Y(\u_enc_0/_089_ ));
 sky130_fd_sc_hd__o22ai_1 \u_enc_0/_228_  (.A1(\u_enc_0/_075_ ),
    .A2(\u_enc_0/_078_ ),
    .B1(\u_enc_0/_084_ ),
    .B2(\u_enc_0/_089_ ),
    .Y(\u_enc_0/_090_ ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/_229_  (.A(\u_enc_0/net270 ),
    .X(\u_enc_0/_091_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_230_  (.A1(\u_enc_0/_086_ ),
    .A2(\u_enc_0/_090_ ),
    .B1(\u_enc_0/net240 ),
    .Y(\u_enc_0/_005_ ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/_231_  (.A(\u_enc_0/_072_ ),
    .X(\u_enc_0/_092_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_232_  (.A(\u_enc_0/net235 ),
    .B_N(\u_enc_0/net588 ),
    .Y(\u_enc_0/_006_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_233_  (.A(\u_enc_0/_092_ ),
    .B_N(\u_enc_0/net550 ),
    .Y(\u_enc_0/_007_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_234_  (.A(\u_enc_0/net249 ),
    .B(\u_enc_0/net547 ),
    .Y(\u_enc_0/_008_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_235_  (.A(\u_enc_0/net250 ),
    .B(\u_enc_0/net548 ),
    .Y(\u_enc_0/_009_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_236_  (.A(\u_enc_0/net249 ),
    .B(\u_enc_0/qm_s2 [5]),
    .Y(\u_enc_0/_010_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_237_  (.A(\u_enc_0/net250 ),
    .B(\u_enc_0/qm_s2 [4]),
    .Y(\u_enc_0/_011_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_238_  (.A(\u_enc_0/net251 ),
    .B(\u_enc_0/qm_s2 [3]),
    .Y(\u_enc_0/_012_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_239_  (.A(\u_enc_0/net249 ),
    .B(\u_enc_0/qm_s2 [2]),
    .Y(\u_enc_0/_013_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_240_  (.A(\u_enc_0/net251 ),
    .B(\u_enc_0/net549 ),
    .Y(\u_enc_0/_014_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_241_  (.A(\u_enc_0/_073_ ),
    .B(\u_enc_0/net550 ),
    .Y(\u_enc_0/_015_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_242_  (.A(\u_enc_0/net238 ),
    .B_N(\u_enc_0/ctrl_s2 [0]),
    .Y(\u_enc_0/_016_ ));
 sky130_fd_sc_hd__xor2_2 \u_enc_0/_243_  (.A(\u_enc_0/d_s1 [0]),
    .B(\u_enc_0/d_s1 [1]),
    .X(\u_enc_0/_093_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_244_  (.A(\u_enc_0/d_s1 [2]),
    .B(\u_enc_0/_093_ ),
    .Y(\u_enc_0/_094_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_0/_245_  (.A(\u_enc_0/net551 ),
    .B(\u_enc_0/d_s1 [3]),
    .X(\u_enc_0/_095_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_246_  (.A(\u_enc_0/net498 ),
    .B(\u_enc_0/_095_ ),
    .Y(\u_enc_0/_096_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_0/_247_  (.A(\u_enc_0/d_s1 [5]),
    .B(\u_enc_0/d_s1 [4]),
    .X(\u_enc_0/_097_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_248_  (.A(\u_enc_0/net485 ),
    .B(\u_enc_0/_097_ ),
    .Y(\u_enc_0/_098_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_249_  (.A(\u_enc_0/d_s1 [7]),
    .B(\u_enc_0/d_s1 [6]),
    .Y(\u_enc_0/_099_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_0/_250_  (.A1(\u_enc_0/net462 ),
    .A2(\u_enc_0/net568 ),
    .B1(\u_enc_0/net518 ),
    .Y(\u_enc_0/_100_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_251_  (.A1(\u_enc_0/net462 ),
    .A2(\u_enc_0/net568 ),
    .B1(\u_enc_0/_100_ ),
    .Y(\u_enc_0/_017_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_0/_253_  (.A(\u_enc_0/qm8_s3 ),
    .Y(\u_enc_0/_102_ ));
 sky130_fd_sc_hd__nor3_4 \u_enc_0/_254_  (.A(\u_enc_0/cnt [4]),
    .B(\u_enc_0/net542 ),
    .C(\u_enc_0/net541 ),
    .Y(\u_enc_0/_103_ ));
 sky130_fd_sc_hd__nor4_4 \u_enc_0/_255_  (.A(\u_enc_0/cnt [7]),
    .B(\u_enc_0/net540 ),
    .C(\u_enc_0/cnt [5]),
    .D(\u_enc_0/net543 ),
    .Y(\u_enc_0/_104_ ));
 sky130_fd_sc_hd__a21o_2 \u_enc_0/_256_  (.A1(\u_enc_0/net516 ),
    .A2(\u_enc_0/net229 ),
    .B1(\u_enc_0/disp_zero_s3 ),
    .X(\u_enc_0/_105_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_257_  (.A(\u_enc_0/cnt [7]),
    .B(\u_enc_0/disp_pos_s3 ),
    .Y(\u_enc_0/_106_ ));
 sky130_fd_sc_hd__a211oi_2 \u_enc_0/_258_  (.A1(\u_enc_0/net516 ),
    .A2(\u_enc_0/net228 ),
    .B1(\u_enc_0/net567 ),
    .C1(\u_enc_0/disp_zero_s3 ),
    .Y(\u_enc_0/_107_ ));
 sky130_fd_sc_hd__a21o_4 \u_enc_0/_259_  (.A1(\u_enc_0/_102_ ),
    .A2(\u_enc_0/_105_ ),
    .B1(\u_enc_0/net497 ),
    .X(\u_enc_0/_108_ ));
 sky130_fd_sc_hd__nand3_1 \u_enc_0/_262_  (.A(\u_enc_0/net544 ),
    .B(\u_enc_0/word_invert_s3 [9]),
    .C(\u_enc_0/net484 ),
    .Y(\u_enc_0/_111_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_263_  (.A(\u_enc_0/ctrl_s3 [0]),
    .B(\u_enc_0/net545 ),
    .Y(\u_enc_0/_112_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_0/_264_  (.A_N(\u_enc_0/net545 ),
    .B(\u_enc_0/ctrl_s3 [0]),
    .Y(\u_enc_0/_113_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_0/_265_  (.A(\u_enc_0/ctrl_s3 [1]),
    .B(\u_enc_0/net514 ),
    .Y(\u_enc_0/_114_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_0/_266_  (.A1(\u_enc_0/ctrl_s3 [1]),
    .A2(\u_enc_0/net515 ),
    .B1(\u_enc_0/_114_ ),
    .Y(\u_enc_0/_115_ ));
 sky130_fd_sc_hd__nand3_1 \u_enc_0/_267_  (.A(\u_enc_0/net518 ),
    .B(\u_enc_0/_111_ ),
    .C(\u_enc_0/_115_ ),
    .Y(\u_enc_0/_018_ ));
 sky130_fd_sc_hd__mux2_4 \u_enc_0/_268_  (.A0(\u_enc_0/delta_keep_s3 [2]),
    .A1(\u_enc_0/delta_invert_s3 [2]),
    .S(\u_enc_0/_108_ ),
    .X(\u_enc_0/_116_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_0/_269_  (.A(\u_enc_0/delta_invert_s3 [1]),
    .Y(\u_enc_0/_117_ ));
 sky130_fd_sc_hd__a211oi_2 \u_enc_0/_270_  (.A1(\u_enc_0/_102_ ),
    .A2(\u_enc_0/_105_ ),
    .B1(\u_enc_0/net497 ),
    .C1(\u_enc_0/delta_keep_s3 [1]),
    .Y(\u_enc_0/_118_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_0/_271_  (.A(\u_enc_0/net543 ),
    .Y(\u_enc_0/_119_ ));
 sky130_fd_sc_hd__a211oi_2 \u_enc_0/_272_  (.A1(\u_enc_0/_117_ ),
    .A2(\u_enc_0/_108_ ),
    .B1(\u_enc_0/net482 ),
    .C1(\u_enc_0/_119_ ),
    .Y(\u_enc_0/_120_ ));
 sky130_fd_sc_hd__maj3_2 \u_enc_0/_273_  (.A(\u_enc_0/net542 ),
    .B(\u_enc_0/_116_ ),
    .C(\u_enc_0/net461 ),
    .X(\u_enc_0/_121_ ));
 sky130_fd_sc_hd__mux2i_1 \u_enc_0/_274_  (.A0(\u_enc_0/delta_keep_s3 [3]),
    .A1(\u_enc_0/delta_invert_s3 [3]),
    .S(\u_enc_0/_108_ ),
    .Y(\u_enc_0/_122_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_275_  (.A(\u_enc_0/net541 ),
    .B(\u_enc_0/net460 ),
    .Y(\u_enc_0/_123_ ));
 sky130_fd_sc_hd__mux2_2 \u_enc_0/_276_  (.A0(\u_enc_0/delta_keep_s3 [6]),
    .A1(\u_enc_0/delta_invert_s3 [6]),
    .S(\u_enc_0/_108_ ),
    .X(\u_enc_0/_124_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_0/_277_  (.A(\u_enc_0/cnt [4]),
    .B(\u_enc_0/_124_ ),
    .X(\u_enc_0/_125_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_278_  (.A(\u_enc_0/net460 ),
    .B_N(\u_enc_0/net541 ),
    .Y(\u_enc_0/_126_ ));
 sky130_fd_sc_hd__a211o_1 \u_enc_0/_279_  (.A1(\u_enc_0/_121_ ),
    .A2(\u_enc_0/net450 ),
    .B1(\u_enc_0/_125_ ),
    .C1(\u_enc_0/_126_ ),
    .X(\u_enc_0/_127_ ));
 sky130_fd_sc_hd__o21ai_1 \u_enc_0/_280_  (.A1(\u_enc_0/cnt [5]),
    .A2(\u_enc_0/_127_ ),
    .B1(\u_enc_0/_124_ ),
    .Y(\u_enc_0/_128_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_0/_281_  (.A(\u_enc_0/net540 ),
    .Y(\u_enc_0/_129_ ));
 sky130_fd_sc_hd__mux2i_1 \u_enc_0/_282_  (.A0(\u_enc_0/delta_keep_s3 [6]),
    .A1(\u_enc_0/delta_invert_s3 [6]),
    .S(\u_enc_0/_108_ ),
    .Y(\u_enc_0/_130_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_0/_283_  (.A(\u_enc_0/_129_ ),
    .B(\u_enc_0/net449 ),
    .Y(\u_enc_0/_131_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_284_  (.A(\u_enc_0/cnt [5]),
    .B(\u_enc_0/net449 ),
    .Y(\u_enc_0/_132_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_0/_285_  (.A_N(\u_enc_0/cnt [4]),
    .B(\u_enc_0/net449 ),
    .Y(\u_enc_0/_133_ ));
 sky130_fd_sc_hd__a31o_1 \u_enc_0/_286_  (.A1(\u_enc_0/net444 ),
    .A2(\u_enc_0/_133_ ),
    .A3(\u_enc_0/_127_ ),
    .B1(\u_enc_0/_129_ ),
    .X(\u_enc_0/_134_ ));
 sky130_fd_sc_hd__a31oi_1 \u_enc_0/_287_  (.A1(\u_enc_0/net437 ),
    .A2(\u_enc_0/_131_ ),
    .A3(\u_enc_0/_134_ ),
    .B1(\u_enc_0/cnt [7]),
    .Y(\u_enc_0/_135_ ));
 sky130_fd_sc_hd__nand2_4 \u_enc_0/_288_  (.A(\u_enc_0/net518 ),
    .B(\u_enc_0/net545 ),
    .Y(\u_enc_0/_136_ ));
 sky130_fd_sc_hd__nand4_1 \u_enc_0/_289_  (.A(\u_enc_0/cnt [7]),
    .B(\u_enc_0/net437 ),
    .C(\u_enc_0/_131_ ),
    .D(\u_enc_0/_134_ ),
    .Y(\u_enc_0/_137_ ));
 sky130_fd_sc_hd__nor3b_1 \u_enc_0/_290_  (.A(\u_enc_0/_135_ ),
    .B(\u_enc_0/_136_ ),
    .C_N(\u_enc_0/_137_ ),
    .Y(\u_enc_0/_019_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_291_  (.A(\u_enc_0/d_s1 [3]),
    .B(\u_enc_0/d_s1 [4]),
    .Y(\u_enc_0/_138_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_292_  (.A(\u_enc_0/net498 ),
    .B(\u_enc_0/_138_ ),
    .Y(\u_enc_0/_139_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_293_  (.A(\u_enc_0/d_s1 [5]),
    .B(\u_enc_0/d_s1 [6]),
    .Y(\u_enc_0/_140_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_0/_294_  (.A1(\u_enc_0/net481 ),
    .A2(\u_enc_0/net566 ),
    .B1(\u_enc_0/net518 ),
    .Y(\u_enc_0/_141_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_295_  (.A1(\u_enc_0/net481 ),
    .A2(\u_enc_0/net566 ),
    .B1(\u_enc_0/_141_ ),
    .Y(\u_enc_0/_020_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_296_  (.A(\u_enc_0/net252 ),
    .B(\u_enc_0/net462 ),
    .Y(\u_enc_0/_021_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_297_  (.A(\u_enc_0/net241 ),
    .B(\u_enc_0/net481 ),
    .Y(\u_enc_0/_022_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_0/_298_  (.A(\u_enc_0/net518 ),
    .B(\u_enc_0/net485 ),
    .X(\u_enc_0/_023_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_299_  (.A(\u_enc_0/net241 ),
    .B(\u_enc_0/net498 ),
    .Y(\u_enc_0/_024_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_300_  (.A(\u_enc_0/net551 ),
    .B(\u_enc_0/_093_ ),
    .Y(\u_enc_0/_142_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_301_  (.A(\u_enc_0/net420 ),
    .B(\u_enc_0/_142_ ),
    .Y(\u_enc_0/_025_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_302_  (.A(\u_enc_0/net238 ),
    .B_N(\u_enc_0/d_s1 [0]),
    .Y(\u_enc_0/_026_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_303_  (.A(\u_enc_0/net237 ),
    .B_N(\u_enc_0/ctrl_s1 [0]),
    .Y(\u_enc_0/_027_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_304_  (.A(\u_enc_0/net235 ),
    .B_N(\u_enc_0/net583 ),
    .Y(\u_enc_0/_028_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_305_  (.A(\u_enc_0/net235 ),
    .B_N(\u_enc_0/net589 ),
    .Y(\u_enc_0/_029_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_306_  (.A(\u_enc_0/net237 ),
    .B_N(\u_enc_0/net598 ),
    .Y(\u_enc_0/_030_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_307_  (.A(\u_enc_0/net236 ),
    .B_N(\u_enc_0/net603 ),
    .Y(\u_enc_0/_031_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_308_  (.A(\u_enc_0/net240 ),
    .B(\u_enc_0/_080_ ),
    .Y(\u_enc_0/_032_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_309_  (.A(\u_enc_0/net236 ),
    .B_N(\u_enc_0/net584 ),
    .Y(\u_enc_0/_033_ ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/_310_  (.A(\u_enc_0/_072_ ),
    .X(\u_enc_0/_143_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_311_  (.A(\u_enc_0/net223 ),
    .B_N(\u_enc_0/net582 ),
    .Y(\u_enc_0/_034_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_0/_312_  (.A(\u_enc_0/qm8_s3 ),
    .B(\u_enc_0/net544 ),
    .Y(\u_enc_0/_144_ ));
 sky130_fd_sc_hd__nor2_2 \u_enc_0/_313_  (.A(\u_enc_0/net247 ),
    .B(\u_enc_0/net515 ),
    .Y(\u_enc_0/_145_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_0/_314_  (.A(\u_enc_0/_144_ ),
    .B(\u_enc_0/_145_ ),
    .Y(\u_enc_0/_035_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_0/_315_  (.A_N(\u_enc_0/word_invert_s3 [7]),
    .B(\u_enc_0/net484 ),
    .Y(\u_enc_0/_146_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_0/_316_  (.A1(\u_enc_0/word_keep_s3 [7]),
    .A2(\u_enc_0/net484 ),
    .B1(\u_enc_0/_146_ ),
    .C1(\u_enc_0/net544 ),
    .Y(\u_enc_0/_147_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_317_  (.A1(\u_enc_0/net514 ),
    .A2(\u_enc_0/net407 ),
    .B1(\u_enc_0/net242 ),
    .Y(\u_enc_0/_036_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_318_  (.A(\u_enc_0/word_invert_s3 [6]),
    .B_N(\u_enc_0/net483 ),
    .Y(\u_enc_0/_148_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_0/_319_  (.A1(\u_enc_0/word_keep_s3 [6]),
    .A2(\u_enc_0/net484 ),
    .B1(\u_enc_0/net544 ),
    .Y(\u_enc_0/_149_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_0/_320_  (.A1(\u_enc_0/_148_ ),
    .A2(\u_enc_0/_149_ ),
    .B1(\u_enc_0/_145_ ),
    .Y(\u_enc_0/_037_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_0/_321_  (.A_N(\u_enc_0/word_invert_s3 [5]),
    .B(\u_enc_0/net483 ),
    .Y(\u_enc_0/_150_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_0/_322_  (.A1(\u_enc_0/word_keep_s3 [5]),
    .A2(\u_enc_0/net483 ),
    .B1(\u_enc_0/_150_ ),
    .C1(\u_enc_0/net544 ),
    .Y(\u_enc_0/_151_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_323_  (.A1(\u_enc_0/net514 ),
    .A2(\u_enc_0/_151_ ),
    .B1(\u_enc_0/net247 ),
    .Y(\u_enc_0/_038_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_324_  (.A(\u_enc_0/word_invert_s3 [4]),
    .B_N(\u_enc_0/net484 ),
    .Y(\u_enc_0/_152_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_0/_325_  (.A1(\u_enc_0/word_keep_s3 [4]),
    .A2(\u_enc_0/net484 ),
    .B1(\u_enc_0/net544 ),
    .Y(\u_enc_0/_153_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_0/_326_  (.A1(\u_enc_0/_152_ ),
    .A2(\u_enc_0/_153_ ),
    .B1(\u_enc_0/_145_ ),
    .Y(\u_enc_0/_039_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_0/_327_  (.A_N(\u_enc_0/word_invert_s3 [3]),
    .B(\u_enc_0/net483 ),
    .Y(\u_enc_0/_154_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_0/_328_  (.A1(\u_enc_0/word_keep_s3 [3]),
    .A2(\u_enc_0/net483 ),
    .B1(\u_enc_0/_154_ ),
    .C1(\u_enc_0/net544 ),
    .Y(\u_enc_0/_155_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_329_  (.A1(\u_enc_0/net514 ),
    .A2(\u_enc_0/_155_ ),
    .B1(\u_enc_0/net246 ),
    .Y(\u_enc_0/_040_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_330_  (.A(\u_enc_0/word_invert_s3 [2]),
    .B_N(\u_enc_0/net484 ),
    .Y(\u_enc_0/_156_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_0/_331_  (.A1(\u_enc_0/word_keep_s3 [2]),
    .A2(\u_enc_0/net484 ),
    .B1(\u_enc_0/net544 ),
    .Y(\u_enc_0/_157_ ));
 sky130_fd_sc_hd__o21ai_1 \u_enc_0/_332_  (.A1(\u_enc_0/_156_ ),
    .A2(\u_enc_0/_157_ ),
    .B1(\u_enc_0/_145_ ),
    .Y(\u_enc_0/_041_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_0/_333_  (.A_N(\u_enc_0/word_invert_s3 [1]),
    .B(\u_enc_0/net483 ),
    .Y(\u_enc_0/_158_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_0/_334_  (.A1(\u_enc_0/word_keep_s3 [1]),
    .A2(\u_enc_0/net483 ),
    .B1(\u_enc_0/_158_ ),
    .C1(\u_enc_0/net544 ),
    .Y(\u_enc_0/_159_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_335_  (.A1(\u_enc_0/net514 ),
    .A2(\u_enc_0/_159_ ),
    .B1(\u_enc_0/net246 ),
    .Y(\u_enc_0/_042_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_0/_336_  (.A_N(\u_enc_0/word_invert_s3 [0]),
    .B(\u_enc_0/net483 ),
    .Y(\u_enc_0/_160_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_0/_337_  (.A1(\u_enc_0/word_keep_s3 [0]),
    .A2(\u_enc_0/net483 ),
    .B1(\u_enc_0/_160_ ),
    .C1(\u_enc_0/net544 ),
    .Y(\u_enc_0/_161_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_338_  (.A1(\u_enc_0/net514 ),
    .A2(\u_enc_0/_161_ ),
    .B1(\u_enc_0/net246 ),
    .Y(\u_enc_0/_043_ ));
 sky130_fd_sc_hd__a32oi_1 \u_enc_0/_339_  (.A1(\u_enc_0/net444 ),
    .A2(\u_enc_0/_133_ ),
    .A3(\u_enc_0/_127_ ),
    .B1(\u_enc_0/_124_ ),
    .B2(\u_enc_0/cnt [5]),
    .Y(\u_enc_0/_162_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_0/_340_  (.A(\u_enc_0/net540 ),
    .B(\u_enc_0/_124_ ),
    .Y(\u_enc_0/_163_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_0/_341_  (.A(\u_enc_0/_131_ ),
    .B(\u_enc_0/_163_ ),
    .Y(\u_enc_0/_164_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_342_  (.A(\u_enc_0/net436 ),
    .B(\u_enc_0/_164_ ),
    .Y(\u_enc_0/_165_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_343_  (.A(\u_enc_0/_136_ ),
    .B(\u_enc_0/_165_ ),
    .Y(\u_enc_0/_044_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_344_  (.A1(\u_enc_0/_133_ ),
    .A2(\u_enc_0/_127_ ),
    .B1(\u_enc_0/net444 ),
    .Y(\u_enc_0/_166_ ));
 sky130_fd_sc_hd__a311oi_1 \u_enc_0/_345_  (.A1(\u_enc_0/net444 ),
    .A2(\u_enc_0/_133_ ),
    .A3(\u_enc_0/_127_ ),
    .B1(\u_enc_0/_136_ ),
    .C1(\u_enc_0/_166_ ),
    .Y(\u_enc_0/_045_ ));
 sky130_fd_sc_hd__a21o_2 \u_enc_0/_346_  (.A1(\u_enc_0/_121_ ),
    .A2(\u_enc_0/net450 ),
    .B1(\u_enc_0/_126_ ),
    .X(\u_enc_0/_167_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_347_  (.A(\u_enc_0/_125_ ),
    .B_N(\u_enc_0/_133_ ),
    .Y(\u_enc_0/_168_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_348_  (.A(\u_enc_0/_167_ ),
    .B(\u_enc_0/_168_ ),
    .Y(\u_enc_0/_169_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_349_  (.A(\u_enc_0/_136_ ),
    .B(\u_enc_0/_169_ ),
    .Y(\u_enc_0/_046_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_350_  (.A1(\u_enc_0/_121_ ),
    .A2(\u_enc_0/net450 ),
    .B1(\u_enc_0/_136_ ),
    .Y(\u_enc_0/_170_ ));
 sky130_fd_sc_hd__o21a_1 \u_enc_0/_351_  (.A1(\u_enc_0/_121_ ),
    .A2(\u_enc_0/net450 ),
    .B1(\u_enc_0/_170_ ),
    .X(\u_enc_0/_047_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_0/_352_  (.A(\u_enc_0/net542 ),
    .B(\u_enc_0/_116_ ),
    .X(\u_enc_0/_171_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_353_  (.A1(\u_enc_0/net461 ),
    .A2(\u_enc_0/_171_ ),
    .B1(\u_enc_0/_136_ ),
    .Y(\u_enc_0/_172_ ));
 sky130_fd_sc_hd__o21a_1 \u_enc_0/_354_  (.A1(\u_enc_0/net461 ),
    .A2(\u_enc_0/_171_ ),
    .B1(\u_enc_0/_172_ ),
    .X(\u_enc_0/_048_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_355_  (.A1(\u_enc_0/_117_ ),
    .A2(\u_enc_0/_108_ ),
    .B1(\u_enc_0/net482 ),
    .Y(\u_enc_0/_173_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_356_  (.A(\u_enc_0/net543 ),
    .B(\u_enc_0/_173_ ),
    .Y(\u_enc_0/_174_ ));
 sky130_fd_sc_hd__nor3_1 \u_enc_0/_357_  (.A(\u_enc_0/net461 ),
    .B(\u_enc_0/_136_ ),
    .C(\u_enc_0/_174_ ),
    .Y(\u_enc_0/_049_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_358_  (.A(\u_enc_0/net223 ),
    .B_N(\u_enc_0/net580 ),
    .Y(\u_enc_0/_050_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_359_  (.A(\u_enc_0/net224 ),
    .B_N(\u_enc_0/net547 ),
    .Y(\u_enc_0/_051_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_360_  (.A(\u_enc_0/net225 ),
    .B_N(\u_enc_0/net548 ),
    .Y(\u_enc_0/_052_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_361_  (.A(\u_enc_0/net223 ),
    .B_N(\u_enc_0/net590 ),
    .Y(\u_enc_0/_053_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_362_  (.A(\u_enc_0/net225 ),
    .B_N(\u_enc_0/qm_s2 [5]),
    .Y(\u_enc_0/_054_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_0/_363_  (.A(\u_enc_0/qm_s2 [2]),
    .Y(\u_enc_0/_175_ ));
 sky130_fd_sc_hd__xor3_1 \u_enc_0/_364_  (.A(\u_enc_0/net550 ),
    .B(\u_enc_0/net549 ),
    .C(\u_enc_0/qm_s2 [3]),
    .X(\u_enc_0/_176_ ));
 sky130_fd_sc_hd__xor3_1 \u_enc_0/_365_  (.A(\u_enc_0/qm_s2 [5]),
    .B(\u_enc_0/net548 ),
    .C(\u_enc_0/_176_ ),
    .X(\u_enc_0/_177_ ));
 sky130_fd_sc_hd__xnor3_1 \u_enc_0/_366_  (.A(\u_enc_0/qm_s2 [4]),
    .B(\u_enc_0/net547 ),
    .C(\u_enc_0/_177_ ),
    .X(\u_enc_0/_178_ ));
 sky130_fd_sc_hd__or2_0 \u_enc_0/_367_  (.A(\u_enc_0/_175_ ),
    .B(\u_enc_0/_178_ ),
    .X(\u_enc_0/_179_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_0/_369_  (.A(\u_enc_0/qm_s2 [4]),
    .B(\u_enc_0/net547 ),
    .C(\u_enc_0/_177_ ),
    .X(\u_enc_0/_181_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_0/_370_  (.A(\u_enc_0/net550 ),
    .B(\u_enc_0/net549 ),
    .C(\u_enc_0/qm_s2 [3]),
    .X(\u_enc_0/_182_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_0/_371_  (.A(\u_enc_0/qm_s2 [5]),
    .B(\u_enc_0/net548 ),
    .C(\u_enc_0/_176_ ),
    .X(\u_enc_0/_183_ ));
 sky130_fd_sc_hd__xor2_2 \u_enc_0/_372_  (.A(\u_enc_0/_182_ ),
    .B(\u_enc_0/_183_ ),
    .X(\u_enc_0/_184_ ));
 sky130_fd_sc_hd__xnor2_4 \u_enc_0/_373_  (.A(\u_enc_0/net480 ),
    .B(\u_enc_0/net479 ),
    .Y(\u_enc_0/_185_ ));
 sky130_fd_sc_hd__xor2_2 \u_enc_0/_374_  (.A(\u_enc_0/net459 ),
    .B(\u_enc_0/net560 ),
    .X(\u_enc_0/_186_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_0/_375_  (.A(\u_enc_0/_175_ ),
    .B(\u_enc_0/_178_ ),
    .Y(\u_enc_0/_187_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_0/_376_  (.A(\u_enc_0/net459 ),
    .B(\u_enc_0/_187_ ),
    .Y(\u_enc_0/_188_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_377_  (.A(\u_enc_0/net546 ),
    .B(\u_enc_0/_188_ ),
    .Y(\u_enc_0/_189_ ));
 sky130_fd_sc_hd__nor2_2 \u_enc_0/_378_  (.A(\u_enc_0/net443 ),
    .B(\u_enc_0/_189_ ),
    .Y(\u_enc_0/_190_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_0/_379_  (.A(\u_enc_0/_182_ ),
    .B(\u_enc_0/_183_ ),
    .Y(\u_enc_0/_191_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_0/_380_  (.A(\u_enc_0/net480 ),
    .B(\u_enc_0/net479 ),
    .Y(\u_enc_0/_192_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_0/_381_  (.A1(\u_enc_0/net459 ),
    .A2(\u_enc_0/_185_ ),
    .B1(\u_enc_0/_192_ ),
    .C1(\u_enc_0/_191_ ),
    .Y(\u_enc_0/_193_ ));
 sky130_fd_sc_hd__o31a_2 \u_enc_0/_382_  (.A1(\u_enc_0/net459 ),
    .A2(\u_enc_0/_191_ ),
    .A3(\u_enc_0/_185_ ),
    .B1(\u_enc_0/net29 ),
    .X(\u_enc_0/_194_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_0/_383_  (.A(\u_enc_0/net518 ),
    .B(\u_enc_0/net27 ),
    .Y(\u_enc_0/_195_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_384_  (.A1(\u_enc_0/net425 ),
    .A2(\u_enc_0/_194_ ),
    .B1(\u_enc_0/_195_ ),
    .Y(\u_enc_0/_055_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_0/_385_  (.A1(\u_enc_0/net425 ),
    .A2(\u_enc_0/_194_ ),
    .B1(\u_enc_0/net518 ),
    .Y(\u_enc_0/_196_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_386_  (.A1(\u_enc_0/net425 ),
    .A2(\u_enc_0/_194_ ),
    .B1(\u_enc_0/_196_ ),
    .Y(\u_enc_0/_056_ ));
 sky130_fd_sc_hd__nor3_1 \u_enc_0/_387_  (.A(\u_enc_0/net546 ),
    .B(\u_enc_0/net560 ),
    .C(\u_enc_0/_188_ ),
    .Y(\u_enc_0/_197_ ));
 sky130_fd_sc_hd__nor3_1 \u_enc_0/_388_  (.A(\u_enc_0/net248 ),
    .B(\u_enc_0/net425 ),
    .C(\u_enc_0/_197_ ),
    .Y(\u_enc_0/_057_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_0/_389_  (.A(\u_enc_0/net546 ),
    .B(\u_enc_0/_188_ ),
    .X(\u_enc_0/_198_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_390_  (.A(\u_enc_0/net239 ),
    .B(\u_enc_0/net435 ),
    .Y(\u_enc_0/_058_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_391_  (.A1(\u_enc_0/net459 ),
    .A2(\u_enc_0/_187_ ),
    .B1(\u_enc_0/net546 ),
    .Y(\u_enc_0/_199_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_392_  (.A(\u_enc_0/net443 ),
    .B_N(\u_enc_0/net442 ),
    .Y(\u_enc_0/_200_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_0/_393_  (.A(\u_enc_0/_194_ ),
    .B(\u_enc_0/net434 ),
    .Y(\u_enc_0/_201_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_0/_394_  (.A1(\u_enc_0/net28 ),
    .A2(\u_enc_0/_201_ ),
    .B1(\u_enc_0/net248 ),
    .Y(\u_enc_0/_059_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_0/_395_  (.A(\u_enc_0/_194_ ),
    .B(\u_enc_0/net434 ),
    .X(\u_enc_0/_202_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_396_  (.A(\u_enc_0/net239 ),
    .B(\u_enc_0/_202_ ),
    .Y(\u_enc_0/_060_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_0/_397_  (.A(\u_enc_0/net443 ),
    .B(\u_enc_0/net442 ),
    .Y(\u_enc_0/_203_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_398_  (.A(\u_enc_0/net239 ),
    .B(\u_enc_0/_203_ ),
    .Y(\u_enc_0/_061_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_0/_399_  (.A(\u_enc_0/net518 ),
    .B(\u_enc_0/net435 ),
    .X(\u_enc_0/_062_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_400_  (.A(\u_enc_0/net224 ),
    .B_N(\u_enc_0/qm_s2 [4]),
    .Y(\u_enc_0/_063_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_401_  (.A(\u_enc_0/net225 ),
    .B_N(\u_enc_0/qm_s2 [3]),
    .Y(\u_enc_0/_064_ ));
 sky130_fd_sc_hd__and3b_1 \u_enc_0/_402_  (.A_N(\u_enc_0/net443 ),
    .B(\u_enc_0/_188_ ),
    .C(\u_enc_0/_194_ ),
    .X(\u_enc_0/_204_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_0/_403_  (.A(\u_enc_0/net518 ),
    .B(\u_enc_0/_204_ ),
    .X(\u_enc_0/_065_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_404_  (.A(\u_enc_0/_195_ ),
    .B(\u_enc_0/_204_ ),
    .Y(\u_enc_0/_066_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_405_  (.A(\u_enc_0/net224 ),
    .B_N(\u_enc_0/net546 ),
    .Y(\u_enc_0/_067_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_406_  (.A(\u_enc_0/_143_ ),
    .B_N(\u_enc_0/de_s2 ),
    .Y(\u_enc_0/_068_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_407_  (.A(\u_enc_0/net270 ),
    .B_N(\u_enc_0/ctrl_s2 [1]),
    .Y(\u_enc_0/_069_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_0/_408_  (.A(\u_enc_0/net242 ),
    .B(\u_enc_0/_175_ ),
    .Y(\u_enc_0/_070_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_0/_409_  (.A(\u_enc_0/net269 ),
    .B_N(\u_enc_0/net549 ),
    .Y(\u_enc_0/_071_ ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_410_  (.CLK(clknet_leaf_16_clk_pix_regs),
    .D(\u_enc_0/_062_ ),
    .Q(\u_enc_0/delta_keep_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_411_  (.CLK(clknet_leaf_16_clk_pix_regs),
    .D(\u_enc_0/_061_ ),
    .Q(\u_enc_0/delta_keep_s3 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_412_  (.CLK(clknet_leaf_16_clk_pix_regs),
    .D(\u_enc_0/_060_ ),
    .Q(\u_enc_0/delta_keep_s3 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_413_  (.CLK(clknet_leaf_15_clk_pix_regs),
    .D(\u_enc_0/_059_ ),
    .Q(\u_enc_0/delta_keep_s3 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_414_  (.CLK(clknet_leaf_16_clk_pix_regs),
    .D(\u_enc_0/_058_ ),
    .Q(\u_enc_0/delta_invert_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_415_  (.CLK(clknet_leaf_16_clk_pix_regs),
    .D(\u_enc_0/_057_ ),
    .Q(\u_enc_0/delta_invert_s3 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_416_  (.CLK(clknet_leaf_17_clk_pix_regs),
    .D(\u_enc_0/_056_ ),
    .Q(\u_enc_0/delta_invert_s3 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_417_  (.CLK(clknet_leaf_15_clk_pix_regs),
    .D(\u_enc_0/_055_ ),
    .Q(\u_enc_0/delta_invert_s3 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_418_  (.CLK(clknet_leaf_23_clk_pix_regs),
    .D(\u_enc_0/_006_ ),
    .Q(\u_enc_0/de_s1 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_419_  (.CLK(clknet_leaf_23_clk_pix_regs),
    .D(\u_enc_0/_005_ ),
    .Q(\u_enc_0/use_xnor_s1 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_420_  (.CLK(clknet_leaf_23_clk_pix_regs),
    .D(\u_enc_0/_034_ ),
    .Q(\u_enc_0/d_s1 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_421_  (.CLK(clknet_leaf_23_clk_pix_regs),
    .D(\u_enc_0/_033_ ),
    .Q(\u_enc_0/d_s1 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_422_  (.CLK(clknet_leaf_23_clk_pix_regs),
    .D(\u_enc_0/_032_ ),
    .Q(\u_enc_0/d_s1 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_423_  (.CLK(clknet_leaf_25_clk_pix_regs),
    .D(\u_enc_0/_031_ ),
    .Q(\u_enc_0/d_s1 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_424_  (.CLK(clknet_leaf_25_clk_pix_regs),
    .D(\u_enc_0/_030_ ),
    .Q(\u_enc_0/d_s1 [4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_425_  (.CLK(clknet_leaf_25_clk_pix_regs),
    .D(\u_enc_0/_029_ ),
    .Q(\u_enc_0/d_s1 [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_426_  (.CLK(clknet_leaf_25_clk_pix_regs),
    .D(\u_enc_0/_028_ ),
    .Q(\u_enc_0/d_s1 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_427_  (.CLK(clknet_leaf_24_clk_pix_regs),
    .D(\u_enc_0/_004_ ),
    .Q(\u_enc_0/d_s1 [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_428_  (.CLK(clknet_leaf_23_clk_pix_regs),
    .D(\u_enc_0/_027_ ),
    .Q(\u_enc_0/ctrl_s2 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_429_  (.CLK(clknet_leaf_24_clk_pix_regs),
    .D(\u_enc_0/_003_ ),
    .Q(\u_enc_0/ctrl_s2 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_430_  (.CLK(clknet_leaf_24_clk_pix_regs),
    .D(\u_enc_0/_002_ ),
    .Q(\u_enc_0/de_s2 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_431_  (.CLK(clknet_leaf_24_clk_pix_regs),
    .D(\u_enc_0/_026_ ),
    .Q(\u_enc_0/qm_s2 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_432_  (.CLK(clknet_leaf_24_clk_pix_regs),
    .D(\u_enc_0/_025_ ),
    .Q(\u_enc_0/qm_s2 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_433_  (.CLK(clknet_leaf_19_clk_pix_regs),
    .D(\u_enc_0/_024_ ),
    .Q(\u_enc_0/qm_s2 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_434_  (.CLK(clknet_leaf_24_clk_pix_regs),
    .D(\u_enc_0/_023_ ),
    .Q(\u_enc_0/qm_s2 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_435_  (.CLK(clknet_leaf_19_clk_pix_regs),
    .D(\u_enc_0/_022_ ),
    .Q(\u_enc_0/qm_s2 [4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_436_  (.CLK(clknet_leaf_19_clk_pix_regs),
    .D(\u_enc_0/_021_ ),
    .Q(\u_enc_0/qm_s2 [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_437_  (.CLK(clknet_leaf_18_clk_pix_regs),
    .D(\u_enc_0/_020_ ),
    .Q(\u_enc_0/qm_s2 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_438_  (.CLK(clknet_leaf_18_clk_pix_regs),
    .D(\u_enc_0/_017_ ),
    .Q(\u_enc_0/qm_s2 [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_439_  (.CLK(clknet_leaf_17_clk_pix_regs),
    .D(\u_enc_0/_001_ ),
    .Q(\u_enc_0/qm_s2 [8]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_440_  (.CLK(clknet_leaf_22_clk_pix_regs),
    .D(\u_enc_0/_016_ ),
    .Q(\u_enc_0/ctrl_s3 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_441_  (.CLK(clknet_leaf_24_clk_pix_regs),
    .D(\u_enc_0/_069_ ),
    .Q(\u_enc_0/ctrl_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_442_  (.CLK(clknet_leaf_22_clk_pix_regs),
    .D(\u_enc_0/_068_ ),
    .Q(\u_enc_0/de_s3 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_443_  (.CLK(clknet_leaf_17_clk_pix_regs),
    .D(\u_enc_0/_067_ ),
    .Q(\u_enc_0/qm8_s3 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_444_  (.CLK(clknet_leaf_15_clk_pix_regs),
    .D(\u_enc_0/_066_ ),
    .Q(\u_enc_0/disp_pos_s3 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_445_  (.CLK(clknet_leaf_16_clk_pix_regs),
    .D(\u_enc_0/_065_ ),
    .Q(\u_enc_0/disp_zero_s3 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_446_  (.CLK(clknet_leaf_22_clk_pix_regs),
    .D(\u_enc_0/net518 ),
    .Q(\u_enc_0/word_invert_s3 [9]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_447_  (.CLK(clknet_leaf_22_clk_pix_regs),
    .D(\u_enc_0/_015_ ),
    .Q(\u_enc_0/word_invert_s3 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_448_  (.CLK(clknet_leaf_19_clk_pix_regs),
    .D(\u_enc_0/_014_ ),
    .Q(\u_enc_0/word_invert_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_449_  (.CLK(clknet_leaf_20_clk_pix_regs),
    .D(\u_enc_0/_013_ ),
    .Q(\u_enc_0/word_invert_s3 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_450_  (.CLK(clknet_leaf_19_clk_pix_regs),
    .D(\u_enc_0/_012_ ),
    .Q(\u_enc_0/word_invert_s3 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_451_  (.CLK(clknet_leaf_20_clk_pix_regs),
    .D(\u_enc_0/_011_ ),
    .Q(\u_enc_0/word_invert_s3 [4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_452_  (.CLK(clknet_leaf_19_clk_pix_regs),
    .D(\u_enc_0/_010_ ),
    .Q(\u_enc_0/word_invert_s3 [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_453_  (.CLK(clknet_leaf_20_clk_pix_regs),
    .D(\u_enc_0/_009_ ),
    .Q(\u_enc_0/word_invert_s3 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_454_  (.CLK(clknet_leaf_20_clk_pix_regs),
    .D(\u_enc_0/_008_ ),
    .Q(\u_enc_0/word_invert_s3 [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_455_  (.CLK(clknet_leaf_22_clk_pix_regs),
    .D(\u_enc_0/_007_ ),
    .Q(\u_enc_0/word_keep_s3 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_456_  (.CLK(clknet_leaf_19_clk_pix_regs),
    .D(\u_enc_0/_071_ ),
    .Q(\u_enc_0/word_keep_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_457_  (.CLK(clknet_leaf_17_clk_pix_regs),
    .D(\u_enc_0/_070_ ),
    .Q(\u_enc_0/word_keep_s3 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_458_  (.CLK(clknet_leaf_19_clk_pix_regs),
    .D(\u_enc_0/_064_ ),
    .Q(\u_enc_0/word_keep_s3 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_459_  (.CLK(clknet_leaf_20_clk_pix_regs),
    .D(\u_enc_0/_063_ ),
    .Q(\u_enc_0/word_keep_s3 [4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_460_  (.CLK(clknet_leaf_20_clk_pix_regs),
    .D(\u_enc_0/_054_ ),
    .Q(\u_enc_0/word_keep_s3 [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_461_  (.CLK(clknet_leaf_20_clk_pix_regs),
    .D(\u_enc_0/_052_ ),
    .Q(\u_enc_0/word_keep_s3 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_462_  (.CLK(clknet_leaf_17_clk_pix_regs),
    .D(\u_enc_0/_051_ ),
    .Q(\u_enc_0/word_keep_s3 [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_463_  (.CLK(clknet_leaf_16_clk_pix_regs),
    .D(\u_enc_0/_049_ ),
    .Q(\u_enc_0/cnt [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_464_  (.CLK(clknet_leaf_16_clk_pix_regs),
    .D(\u_enc_0/_048_ ),
    .Q(\u_enc_0/cnt [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_465_  (.CLK(clknet_leaf_16_clk_pix_regs),
    .D(\u_enc_0/_047_ ),
    .Q(\u_enc_0/cnt [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_466_  (.CLK(clknet_leaf_15_clk_pix_regs),
    .D(\u_enc_0/_046_ ),
    .Q(\u_enc_0/cnt [4]));
 sky130_fd_sc_hd__dfxtp_2 \u_enc_0/_467_  (.CLK(clknet_leaf_14_clk_pix_regs),
    .D(\u_enc_0/net7 ),
    .Q(\u_enc_0/cnt [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_468_  (.CLK(clknet_leaf_15_clk_pix_regs),
    .D(\u_enc_0/_044_ ),
    .Q(\u_enc_0/cnt [6]));
 sky130_fd_sc_hd__dfxtp_2 \u_enc_0/_469_  (.CLK(clknet_leaf_15_clk_pix_regs),
    .D(\u_enc_0/_019_ ),
    .Q(\u_enc_0/cnt [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_470_  (.CLK(clknet_leaf_22_clk_pix_regs),
    .D(\u_enc_0/_043_ ),
    .Q(char_0[0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_471_  (.CLK(clknet_leaf_22_clk_pix_regs),
    .D(\u_enc_0/_042_ ),
    .Q(char_0[1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_472_  (.CLK(clknet_leaf_21_clk_pix_regs),
    .D(\u_enc_0/_041_ ),
    .Q(char_0[2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_473_  (.CLK(clknet_leaf_21_clk_pix_regs),
    .D(\u_enc_0/_040_ ),
    .Q(char_0[3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_474_  (.CLK(clknet_leaf_21_clk_pix_regs),
    .D(\u_enc_0/_039_ ),
    .Q(char_0[4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_475_  (.CLK(clknet_leaf_21_clk_pix_regs),
    .D(\u_enc_0/_038_ ),
    .Q(char_0[5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_476_  (.CLK(clknet_leaf_21_clk_pix_regs),
    .D(\u_enc_0/_037_ ),
    .Q(char_0[6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_477_  (.CLK(clknet_leaf_21_clk_pix_regs),
    .D(\u_enc_0/_036_ ),
    .Q(char_0[7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_478_  (.CLK(clknet_leaf_21_clk_pix_regs),
    .D(\u_enc_0/_035_ ),
    .Q(char_0[8]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_479_  (.CLK(clknet_leaf_22_clk_pix_regs),
    .D(\u_enc_0/_018_ ),
    .Q(char_0[9]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_480_  (.CLK(clknet_leaf_23_clk_pix_regs),
    .D(\u_enc_0/_050_ ),
    .Q(\u_enc_0/ctrl_s1 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_0/_481_  (.CLK(clknet_leaf_23_clk_pix_regs),
    .D(\u_enc_0/_053_ ),
    .Q(\u_enc_0/ctrl_s1 [1]));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_0/hold580  (.A(ctrl_0[0]),
    .X(\u_enc_0/net580 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_0/hold582  (.A(data_0[0]),
    .X(\u_enc_0/net582 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_0/hold583  (.A(data_0[6]),
    .X(\u_enc_0/net583 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_0/hold584  (.A(data_0[1]),
    .X(\u_enc_0/net584 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_0/hold586  (.A(data_0[7]),
    .X(\u_enc_0/net586 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_0/hold588  (.A(de_0),
    .X(\u_enc_0/net588 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_0/hold589  (.A(data_0[5]),
    .X(\u_enc_0/net589 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_0/hold590  (.A(ctrl_0[1]),
    .X(\u_enc_0/net590 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_0/hold594  (.A(data_0[2]),
    .X(\u_enc_0/net594 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_0/hold598  (.A(data_0[4]),
    .X(\u_enc_0/net598 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_0/hold603  (.A(data_0[3]),
    .X(\u_enc_0/net603 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew224  (.A(\u_enc_0/net225 ),
    .X(\u_enc_0/net224 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew235  (.A(\u_enc_0/net236 ),
    .X(\u_enc_0/net235 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew236  (.A(\u_enc_0/net237 ),
    .X(\u_enc_0/net236 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew237  (.A(\u_enc_0/net238 ),
    .X(\u_enc_0/net237 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew238  (.A(\u_enc_0/_092_ ),
    .X(\u_enc_0/net238 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew239  (.A(\u_enc_0/net242 ),
    .X(\u_enc_0/net239 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew240  (.A(\u_enc_0/net421 ),
    .X(\u_enc_0/net240 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew241  (.A(\u_enc_0/net420 ),
    .X(\u_enc_0/net241 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew248  (.A(\u_enc_0/_074_ ),
    .X(\u_enc_0/net248 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew249  (.A(\u_enc_0/net250 ),
    .X(\u_enc_0/net249 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew250  (.A(\u_enc_0/net251 ),
    .X(\u_enc_0/net250 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew251  (.A(\u_enc_0/_073_ ),
    .X(\u_enc_0/net251 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew252  (.A(\u_enc_0/_073_ ),
    .X(\u_enc_0/net252 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew269  (.A(\u_enc_0/net270 ),
    .X(\u_enc_0/net269 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew420  (.A(\u_enc_0/net421 ),
    .X(\u_enc_0/net420 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/load_slew421  (.A(\u_enc_0/_091_ ),
    .X(\u_enc_0/net421 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/max_cap229  (.A(\u_enc_0/net230 ),
    .X(\u_enc_0/net229 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/max_cap242  (.A(\u_enc_0/_091_ ),
    .X(\u_enc_0/net242 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/max_cap246  (.A(\u_enc_0/net247 ),
    .X(\u_enc_0/net246 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/max_cap247  (.A(\u_enc_0/net248 ),
    .X(\u_enc_0/net247 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/max_cap27  (.A(\u_enc_0/net28 ),
    .X(\u_enc_0/net27 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/max_cap29  (.A(\u_enc_0/net30 ),
    .X(\u_enc_0/net29 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/max_cap560  (.A(\u_enc_0/_185_ ),
    .X(\u_enc_0/net560 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place425  (.A(\u_enc_0/_190_ ),
    .X(\u_enc_0/net425 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place434  (.A(\u_enc_0/_200_ ),
    .X(\u_enc_0/net434 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place435  (.A(\u_enc_0/_198_ ),
    .X(\u_enc_0/net435 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place436  (.A(\u_enc_0/_162_ ),
    .X(\u_enc_0/net436 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place437  (.A(\u_enc_0/_128_ ),
    .X(\u_enc_0/net437 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place442  (.A(\u_enc_0/_199_ ),
    .X(\u_enc_0/net442 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place443  (.A(\u_enc_0/_186_ ),
    .X(\u_enc_0/net443 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place444  (.A(\u_enc_0/_132_ ),
    .X(\u_enc_0/net444 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place449  (.A(\u_enc_0/_130_ ),
    .X(\u_enc_0/net449 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place450  (.A(\u_enc_0/_123_ ),
    .X(\u_enc_0/net450 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place459  (.A(\u_enc_0/_179_ ),
    .X(\u_enc_0/net459 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place460  (.A(\u_enc_0/_122_ ),
    .X(\u_enc_0/net460 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place461  (.A(\u_enc_0/_120_ ),
    .X(\u_enc_0/net461 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place462  (.A(\u_enc_0/_098_ ),
    .X(\u_enc_0/net462 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place479  (.A(\u_enc_0/_184_ ),
    .X(\u_enc_0/net479 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place480  (.A(\u_enc_0/_181_ ),
    .X(\u_enc_0/net480 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place481  (.A(\u_enc_0/_139_ ),
    .X(\u_enc_0/net481 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place482  (.A(\u_enc_0/_118_ ),
    .X(\u_enc_0/net482 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place483  (.A(\u_enc_0/net484 ),
    .X(\u_enc_0/net483 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place484  (.A(\u_enc_0/_108_ ),
    .X(\u_enc_0/net484 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place485  (.A(\u_enc_0/_096_ ),
    .X(\u_enc_0/net485 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place486  (.A(\u_enc_0/_083_ ),
    .X(\u_enc_0/net486 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place497  (.A(\u_enc_0/_107_ ),
    .X(\u_enc_0/net497 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place498  (.A(\u_enc_0/_094_ ),
    .X(\u_enc_0/net498 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place499  (.A(\u_enc_0/_082_ ),
    .X(\u_enc_0/net499 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place514  (.A(\u_enc_0/_113_ ),
    .X(\u_enc_0/net514 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place515  (.A(\u_enc_0/_112_ ),
    .X(\u_enc_0/net515 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place516  (.A(\u_enc_0/_103_ ),
    .X(\u_enc_0/net516 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place517  (.A(\u_enc_0/_077_ ),
    .X(\u_enc_0/net517 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place518  (.A(\u_enc_0/_000_ [9]),
    .X(\u_enc_0/net518 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place540  (.A(\u_enc_0/cnt [6]),
    .X(\u_enc_0/net540 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place541  (.A(\u_enc_0/cnt [3]),
    .X(\u_enc_0/net541 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place542  (.A(\u_enc_0/cnt [2]),
    .X(\u_enc_0/net542 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place543  (.A(\u_enc_0/cnt [1]),
    .X(\u_enc_0/net543 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place544  (.A(\u_enc_0/net545 ),
    .X(\u_enc_0/net544 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place545  (.A(\u_enc_0/de_s3 ),
    .X(\u_enc_0/net545 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place546  (.A(\u_enc_0/qm_s2 [8]),
    .X(\u_enc_0/net546 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place547  (.A(\u_enc_0/qm_s2 [7]),
    .X(\u_enc_0/net547 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place548  (.A(\u_enc_0/qm_s2 [6]),
    .X(\u_enc_0/net548 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place549  (.A(\u_enc_0/qm_s2 [1]),
    .X(\u_enc_0/net549 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place550  (.A(\u_enc_0/qm_s2 [0]),
    .X(\u_enc_0/net550 ));
 sky130_fd_sc_hd__buf_4 \u_enc_0/place551  (.A(\u_enc_0/use_xnor_s1 ),
    .X(\u_enc_0/net551 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/wire223  (.A(\u_enc_0/_143_ ),
    .X(\u_enc_0/net223 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire225  (.A(\u_enc_0/_143_ ),
    .X(\u_enc_0/net225 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire228  (.A(\u_enc_0/net230 ),
    .X(\u_enc_0/net228 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire230  (.A(\u_enc_0/_104_ ),
    .X(\u_enc_0/net230 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/wire245  (.A(\u_enc_0/_074_ ),
    .X(\u_enc_0/net245 ));
 sky130_fd_sc_hd__buf_1 \u_enc_0/wire270  (.A(\u_enc_0/_072_ ),
    .X(\u_enc_0/net270 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire28  (.A(\u_enc_0/net30 ),
    .X(\u_enc_0/net28 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire30  (.A(\u_enc_0/_193_ ),
    .X(\u_enc_0/net30 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire404  (.A(\u_enc_0/net405 ),
    .X(\u_enc_0/net404 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire405  (.A(\u_enc_0/net556 ),
    .X(\u_enc_0/net405 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire407  (.A(\u_enc_0/_147_ ),
    .X(\u_enc_0/net407 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire556  (.A(\u_enc_0/net557 ),
    .X(\u_enc_0/net556 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire557  (.A(\u_enc_0/_045_ ),
    .X(\u_enc_0/net557 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire566  (.A(\u_enc_0/_140_ ),
    .X(\u_enc_0/net566 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire567  (.A(\u_enc_0/_106_ ),
    .X(\u_enc_0/net567 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire568  (.A(\u_enc_0/_099_ ),
    .X(\u_enc_0/net568 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire7  (.A(\u_enc_0/net8 ),
    .X(\u_enc_0/net7 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire8  (.A(\u_enc_0/net9 ),
    .X(\u_enc_0/net8 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_0/wire9  (.A(\u_enc_0/net404 ),
    .X(\u_enc_0/net9 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/_205_  (.A(net271),
    .X(\u_enc_1/_072_ ));
 sky130_fd_sc_hd__clkinv_1 \u_enc_1/_206_  (.A(\u_enc_1/net267 ),
    .Y(\u_enc_1/_000_ [9]));
 sky130_fd_sc_hd__buf_1 \u_enc_1/_207_  (.A(\u_enc_1/net267 ),
    .X(\u_enc_1/_073_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_208_  (.A(\u_enc_1/net222 ),
    .B(\u_enc_1/use_xnor_s1 ),
    .Y(\u_enc_1/_001_ ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/_209_  (.A(\u_enc_1/net268 ),
    .X(\u_enc_1/_074_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_210_  (.A(\u_enc_1/net218 ),
    .B_N(\u_enc_1/de_s1 ),
    .Y(\u_enc_1/_002_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_211_  (.A(\u_enc_1/net218 ),
    .B_N(\u_enc_1/ctrl_s1 [1]),
    .Y(\u_enc_1/_003_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_212_  (.A(\u_enc_1/net218 ),
    .B_N(\u_enc_1/net605 ),
    .Y(\u_enc_1/_004_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_1/_213_  (.A(data_1[0]),
    .B(data_1[1]),
    .C(data_1[3]),
    .X(\u_enc_1/_075_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_214_  (.A(data_1[0]),
    .B(data_1[1]),
    .Y(\u_enc_1/_076_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_215_  (.A(data_1[3]),
    .B(\u_enc_1/_076_ ),
    .Y(\u_enc_1/_077_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_1/_216_  (.A(data_1[6]),
    .B(data_1[5]),
    .C(\u_enc_1/net512 ),
    .X(\u_enc_1/_078_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_1/_217_  (.A(\u_enc_1/_075_ ),
    .B(\u_enc_1/_078_ ),
    .X(\u_enc_1/_079_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_1/_218_  (.A(\u_enc_1/net600 ),
    .Y(\u_enc_1/_080_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_219_  (.A(data_1[0]),
    .B(\u_enc_1/_080_ ),
    .Y(\u_enc_1/_081_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_220_  (.A(data_1[6]),
    .B(\u_enc_1/net512 ),
    .Y(\u_enc_1/_082_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_221_  (.A(data_1[5]),
    .B(\u_enc_1/net496 ),
    .Y(\u_enc_1/_083_ ));
 sky130_fd_sc_hd__o211a_1 \u_enc_1/_222_  (.A1(data_1[7]),
    .A2(\u_enc_1/_079_ ),
    .B1(\u_enc_1/net478 ),
    .C1(data_1[4]),
    .X(\u_enc_1/_084_ ));
 sky130_fd_sc_hd__o32a_1 \u_enc_1/_223_  (.A1(data_1[4]),
    .A2(data_1[7]),
    .A3(\u_enc_1/net478 ),
    .B1(\u_enc_1/_078_ ),
    .B2(\u_enc_1/_075_ ),
    .X(\u_enc_1/_085_ ));
 sky130_fd_sc_hd__o22ai_1 \u_enc_1/_224_  (.A1(\u_enc_1/_079_ ),
    .A2(\u_enc_1/_081_ ),
    .B1(\u_enc_1/_084_ ),
    .B2(\u_enc_1/_085_ ),
    .Y(\u_enc_1/_086_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_1/_225_  (.A1(data_1[4]),
    .A2(\u_enc_1/net478 ),
    .B1(data_1[7]),
    .Y(\u_enc_1/_087_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_226_  (.A1(data_1[4]),
    .A2(\u_enc_1/net478 ),
    .B1(\u_enc_1/_079_ ),
    .Y(\u_enc_1/_088_ ));
 sky130_fd_sc_hd__a22oi_1 \u_enc_1/_227_  (.A1(data_1[0]),
    .A2(\u_enc_1/_080_ ),
    .B1(\u_enc_1/_087_ ),
    .B2(\u_enc_1/_088_ ),
    .Y(\u_enc_1/_089_ ));
 sky130_fd_sc_hd__o22ai_1 \u_enc_1/_228_  (.A1(\u_enc_1/_075_ ),
    .A2(\u_enc_1/_078_ ),
    .B1(\u_enc_1/_084_ ),
    .B2(\u_enc_1/_089_ ),
    .Y(\u_enc_1/_090_ ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/_229_  (.A(\u_enc_1/net268 ),
    .X(\u_enc_1/_091_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_230_  (.A1(\u_enc_1/_086_ ),
    .A2(\u_enc_1/_090_ ),
    .B1(\u_enc_1/net209 ),
    .Y(\u_enc_1/_005_ ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/_231_  (.A(\u_enc_1/_072_ ),
    .X(\u_enc_1/_092_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_232_  (.A(\u_enc_1/net206 ),
    .B_N(\u_enc_1/net574 ),
    .Y(\u_enc_1/_006_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_233_  (.A(\u_enc_1/net208 ),
    .B_N(\u_enc_1/net539 ),
    .Y(\u_enc_1/_007_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_234_  (.A(\u_enc_1/net219 ),
    .B(\u_enc_1/net536 ),
    .Y(\u_enc_1/_008_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_235_  (.A(\u_enc_1/net220 ),
    .B(\u_enc_1/net537 ),
    .Y(\u_enc_1/_009_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_236_  (.A(\u_enc_1/net220 ),
    .B(\u_enc_1/qm_s2 [5]),
    .Y(\u_enc_1/_010_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_237_  (.A(\u_enc_1/net219 ),
    .B(\u_enc_1/qm_s2 [4]),
    .Y(\u_enc_1/_011_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_238_  (.A(\u_enc_1/net221 ),
    .B(\u_enc_1/qm_s2 [3]),
    .Y(\u_enc_1/_012_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_239_  (.A(\u_enc_1/net220 ),
    .B(\u_enc_1/qm_s2 [2]),
    .Y(\u_enc_1/_013_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_240_  (.A(\u_enc_1/net221 ),
    .B(\u_enc_1/net538 ),
    .Y(\u_enc_1/_014_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_241_  (.A(\u_enc_1/_073_ ),
    .B(\u_enc_1/net539 ),
    .Y(\u_enc_1/_015_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_242_  (.A(\u_enc_1/_092_ ),
    .B_N(\u_enc_1/ctrl_s2 [0]),
    .Y(\u_enc_1/_016_ ));
 sky130_fd_sc_hd__xor2_2 \u_enc_1/_243_  (.A(\u_enc_1/d_s1 [0]),
    .B(\u_enc_1/d_s1 [1]),
    .X(\u_enc_1/_093_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_244_  (.A(\u_enc_1/d_s1 [2]),
    .B(\u_enc_1/_093_ ),
    .Y(\u_enc_1/_094_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_1/_245_  (.A(\u_enc_1/use_xnor_s1 ),
    .B(\u_enc_1/d_s1 [3]),
    .X(\u_enc_1/_095_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_246_  (.A(\u_enc_1/net495 ),
    .B(\u_enc_1/net511 ),
    .Y(\u_enc_1/_096_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_1/_247_  (.A(\u_enc_1/d_s1 [5]),
    .B(\u_enc_1/d_s1 [4]),
    .X(\u_enc_1/_097_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_248_  (.A(\u_enc_1/net477 ),
    .B(\u_enc_1/net510 ),
    .Y(\u_enc_1/_098_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_249_  (.A(\u_enc_1/d_s1 [7]),
    .B(\u_enc_1/d_s1 [6]),
    .Y(\u_enc_1/_099_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_1/_250_  (.A1(\u_enc_1/net458 ),
    .A2(\u_enc_1/net565 ),
    .B1(\u_enc_1/net513 ),
    .Y(\u_enc_1/_100_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_251_  (.A1(\u_enc_1/net458 ),
    .A2(\u_enc_1/net565 ),
    .B1(\u_enc_1/_100_ ),
    .Y(\u_enc_1/_017_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_1/_253_  (.A(\u_enc_1/qm8_s3 ),
    .Y(\u_enc_1/_102_ ));
 sky130_fd_sc_hd__nor3_4 \u_enc_1/_254_  (.A(\u_enc_1/cnt [4]),
    .B(\u_enc_1/net531 ),
    .C(\u_enc_1/net530 ),
    .Y(\u_enc_1/_103_ ));
 sky130_fd_sc_hd__nor4_4 \u_enc_1/_255_  (.A(\u_enc_1/cnt [7]),
    .B(\u_enc_1/net529 ),
    .C(\u_enc_1/cnt [5]),
    .D(\u_enc_1/net532 ),
    .Y(\u_enc_1/_104_ ));
 sky130_fd_sc_hd__a21o_2 \u_enc_1/_256_  (.A1(\u_enc_1/net509 ),
    .A2(\u_enc_1/net198 ),
    .B1(\u_enc_1/disp_zero_s3 ),
    .X(\u_enc_1/_105_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_257_  (.A(\u_enc_1/cnt [7]),
    .B(\u_enc_1/disp_pos_s3 ),
    .Y(\u_enc_1/_106_ ));
 sky130_fd_sc_hd__a211oi_2 \u_enc_1/_258_  (.A1(\u_enc_1/net509 ),
    .A2(\u_enc_1/net197 ),
    .B1(\u_enc_1/net564 ),
    .C1(\u_enc_1/disp_zero_s3 ),
    .Y(\u_enc_1/_107_ ));
 sky130_fd_sc_hd__a21o_4 \u_enc_1/_259_  (.A1(\u_enc_1/_102_ ),
    .A2(\u_enc_1/_105_ ),
    .B1(\u_enc_1/net494 ),
    .X(\u_enc_1/_108_ ));
 sky130_fd_sc_hd__nand3_1 \u_enc_1/_262_  (.A(\u_enc_1/net533 ),
    .B(\u_enc_1/word_invert_s3 [9]),
    .C(\u_enc_1/net475 ),
    .Y(\u_enc_1/_111_ ));
 sky130_fd_sc_hd__nor2_2 \u_enc_1/_263_  (.A(\u_enc_1/ctrl_s3 [0]),
    .B(\u_enc_1/net533 ),
    .Y(\u_enc_1/_112_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_1/_264_  (.A_N(\u_enc_1/net533 ),
    .B(\u_enc_1/ctrl_s3 [0]),
    .Y(\u_enc_1/_113_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_1/_265_  (.A(\u_enc_1/ctrl_s3 [1]),
    .B(\u_enc_1/net508 ),
    .Y(\u_enc_1/_114_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_1/_266_  (.A1(\u_enc_1/ctrl_s3 [1]),
    .A2(\u_enc_1/_112_ ),
    .B1(\u_enc_1/_114_ ),
    .Y(\u_enc_1/_115_ ));
 sky130_fd_sc_hd__nand3_1 \u_enc_1/_267_  (.A(\u_enc_1/net513 ),
    .B(\u_enc_1/_111_ ),
    .C(\u_enc_1/_115_ ),
    .Y(\u_enc_1/_018_ ));
 sky130_fd_sc_hd__mux2_4 \u_enc_1/_268_  (.A0(\u_enc_1/delta_keep_s3 [2]),
    .A1(\u_enc_1/delta_invert_s3 [2]),
    .S(\u_enc_1/_108_ ),
    .X(\u_enc_1/_116_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_1/_269_  (.A(\u_enc_1/delta_invert_s3 [1]),
    .Y(\u_enc_1/_117_ ));
 sky130_fd_sc_hd__a211oi_2 \u_enc_1/_270_  (.A1(\u_enc_1/_102_ ),
    .A2(\u_enc_1/_105_ ),
    .B1(\u_enc_1/net494 ),
    .C1(\u_enc_1/delta_keep_s3 [1]),
    .Y(\u_enc_1/_118_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_1/_271_  (.A(\u_enc_1/net532 ),
    .Y(\u_enc_1/_119_ ));
 sky130_fd_sc_hd__a211oi_2 \u_enc_1/_272_  (.A1(\u_enc_1/_117_ ),
    .A2(\u_enc_1/_108_ ),
    .B1(\u_enc_1/net474 ),
    .C1(\u_enc_1/_119_ ),
    .Y(\u_enc_1/_120_ ));
 sky130_fd_sc_hd__maj3_2 \u_enc_1/_273_  (.A(\u_enc_1/net531 ),
    .B(\u_enc_1/_116_ ),
    .C(\u_enc_1/net457 ),
    .X(\u_enc_1/_121_ ));
 sky130_fd_sc_hd__mux2i_1 \u_enc_1/_274_  (.A0(\u_enc_1/delta_keep_s3 [3]),
    .A1(\u_enc_1/delta_invert_s3 [3]),
    .S(\u_enc_1/_108_ ),
    .Y(\u_enc_1/_122_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_275_  (.A(\u_enc_1/net530 ),
    .B(\u_enc_1/net456 ),
    .Y(\u_enc_1/_123_ ));
 sky130_fd_sc_hd__mux2_2 \u_enc_1/_276_  (.A0(\u_enc_1/delta_keep_s3 [6]),
    .A1(\u_enc_1/delta_invert_s3 [6]),
    .S(\u_enc_1/_108_ ),
    .X(\u_enc_1/_124_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_1/_277_  (.A(\u_enc_1/cnt [4]),
    .B(\u_enc_1/_124_ ),
    .X(\u_enc_1/_125_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_278_  (.A(\u_enc_1/net456 ),
    .B_N(\u_enc_1/net530 ),
    .Y(\u_enc_1/_126_ ));
 sky130_fd_sc_hd__a211o_1 \u_enc_1/_279_  (.A1(\u_enc_1/_121_ ),
    .A2(\u_enc_1/net448 ),
    .B1(\u_enc_1/_125_ ),
    .C1(\u_enc_1/_126_ ),
    .X(\u_enc_1/_127_ ));
 sky130_fd_sc_hd__o21ai_1 \u_enc_1/_280_  (.A1(\u_enc_1/cnt [5]),
    .A2(\u_enc_1/_127_ ),
    .B1(\u_enc_1/_124_ ),
    .Y(\u_enc_1/_128_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_1/_281_  (.A(\u_enc_1/net529 ),
    .Y(\u_enc_1/_129_ ));
 sky130_fd_sc_hd__mux2i_1 \u_enc_1/_282_  (.A0(\u_enc_1/delta_keep_s3 [6]),
    .A1(\u_enc_1/delta_invert_s3 [6]),
    .S(\u_enc_1/_108_ ),
    .Y(\u_enc_1/_130_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_1/_283_  (.A(\u_enc_1/_129_ ),
    .B(\u_enc_1/net447 ),
    .Y(\u_enc_1/_131_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_284_  (.A(\u_enc_1/cnt [5]),
    .B(\u_enc_1/net447 ),
    .Y(\u_enc_1/_132_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_1/_285_  (.A_N(\u_enc_1/cnt [4]),
    .B(\u_enc_1/net447 ),
    .Y(\u_enc_1/_133_ ));
 sky130_fd_sc_hd__a31o_1 \u_enc_1/_286_  (.A1(\u_enc_1/net441 ),
    .A2(\u_enc_1/_133_ ),
    .A3(\u_enc_1/_127_ ),
    .B1(\u_enc_1/_129_ ),
    .X(\u_enc_1/_134_ ));
 sky130_fd_sc_hd__a31oi_1 \u_enc_1/_287_  (.A1(\u_enc_1/net433 ),
    .A2(\u_enc_1/_131_ ),
    .A3(\u_enc_1/_134_ ),
    .B1(\u_enc_1/cnt [7]),
    .Y(\u_enc_1/_135_ ));
 sky130_fd_sc_hd__nand2_4 \u_enc_1/_288_  (.A(\u_enc_1/_000_ [9]),
    .B(\u_enc_1/net534 ),
    .Y(\u_enc_1/_136_ ));
 sky130_fd_sc_hd__nand4_1 \u_enc_1/_289_  (.A(\u_enc_1/cnt [7]),
    .B(\u_enc_1/net433 ),
    .C(\u_enc_1/_131_ ),
    .D(\u_enc_1/_134_ ),
    .Y(\u_enc_1/_137_ ));
 sky130_fd_sc_hd__nor3b_1 \u_enc_1/_290_  (.A(\u_enc_1/_135_ ),
    .B(\u_enc_1/_136_ ),
    .C_N(\u_enc_1/_137_ ),
    .Y(\u_enc_1/_019_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_291_  (.A(\u_enc_1/d_s1 [3]),
    .B(\u_enc_1/d_s1 [4]),
    .Y(\u_enc_1/_138_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_292_  (.A(\u_enc_1/net495 ),
    .B(\u_enc_1/net563 ),
    .Y(\u_enc_1/_139_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_293_  (.A(\u_enc_1/d_s1 [5]),
    .B(\u_enc_1/d_s1 [6]),
    .Y(\u_enc_1/_140_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_1/_294_  (.A1(\u_enc_1/net473 ),
    .A2(\u_enc_1/net507 ),
    .B1(\u_enc_1/net513 ),
    .Y(\u_enc_1/_141_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_295_  (.A1(\u_enc_1/net473 ),
    .A2(\u_enc_1/net507 ),
    .B1(\u_enc_1/_141_ ),
    .Y(\u_enc_1/_020_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_296_  (.A(\u_enc_1/net222 ),
    .B(\u_enc_1/net458 ),
    .Y(\u_enc_1/_021_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_297_  (.A(\u_enc_1/net211 ),
    .B(\u_enc_1/net473 ),
    .Y(\u_enc_1/_022_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_1/_298_  (.A(\u_enc_1/net513 ),
    .B(\u_enc_1/net477 ),
    .X(\u_enc_1/_023_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_299_  (.A(\u_enc_1/net212 ),
    .B(\u_enc_1/net495 ),
    .Y(\u_enc_1/_024_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_300_  (.A(\u_enc_1/use_xnor_s1 ),
    .B(\u_enc_1/_093_ ),
    .Y(\u_enc_1/_142_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_301_  (.A(\u_enc_1/net212 ),
    .B(\u_enc_1/_142_ ),
    .Y(\u_enc_1/_025_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_302_  (.A(\u_enc_1/net208 ),
    .B_N(\u_enc_1/d_s1 [0]),
    .Y(\u_enc_1/_026_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_303_  (.A(\u_enc_1/net207 ),
    .B_N(\u_enc_1/ctrl_s1 [0]),
    .Y(\u_enc_1/_027_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_304_  (.A(\u_enc_1/net205 ),
    .B_N(\u_enc_1/net593 ),
    .Y(\u_enc_1/_028_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_305_  (.A(\u_enc_1/net205 ),
    .B_N(\u_enc_1/net595 ),
    .Y(\u_enc_1/_029_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_306_  (.A(\u_enc_1/net207 ),
    .B_N(\u_enc_1/net599 ),
    .Y(\u_enc_1/_030_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_307_  (.A(\u_enc_1/net206 ),
    .B_N(\u_enc_1/net601 ),
    .Y(\u_enc_1/_031_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_308_  (.A(\u_enc_1/net209 ),
    .B(\u_enc_1/_080_ ),
    .Y(\u_enc_1/_032_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_309_  (.A(\u_enc_1/net205 ),
    .B_N(\u_enc_1/net577 ),
    .Y(\u_enc_1/_033_ ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/_310_  (.A(\u_enc_1/net268 ),
    .X(\u_enc_1/_143_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_311_  (.A(\u_enc_1/net194 ),
    .B_N(\u_enc_1/net606 ),
    .Y(\u_enc_1/_034_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_1/_312_  (.A(\u_enc_1/qm8_s3 ),
    .B(\u_enc_1/net534 ),
    .Y(\u_enc_1/_144_ ));
 sky130_fd_sc_hd__nor2_2 \u_enc_1/_313_  (.A(\u_enc_1/net216 ),
    .B(\u_enc_1/_112_ ),
    .Y(\u_enc_1/_145_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_1/_314_  (.A(\u_enc_1/_144_ ),
    .B(\u_enc_1/_145_ ),
    .Y(\u_enc_1/_035_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_1/_315_  (.A_N(\u_enc_1/word_invert_s3 [7]),
    .B(\u_enc_1/net476 ),
    .Y(\u_enc_1/_146_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_1/_316_  (.A1(\u_enc_1/word_keep_s3 [7]),
    .A2(\u_enc_1/net476 ),
    .B1(\u_enc_1/_146_ ),
    .C1(\u_enc_1/net534 ),
    .Y(\u_enc_1/_147_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_317_  (.A1(\u_enc_1/net508 ),
    .A2(\u_enc_1/net406 ),
    .B1(\u_enc_1/_091_ ),
    .Y(\u_enc_1/_036_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_318_  (.A(\u_enc_1/word_invert_s3 [6]),
    .B_N(\u_enc_1/net476 ),
    .Y(\u_enc_1/_148_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_1/_319_  (.A1(\u_enc_1/word_keep_s3 [6]),
    .A2(\u_enc_1/net476 ),
    .B1(\u_enc_1/net533 ),
    .Y(\u_enc_1/_149_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_1/_320_  (.A1(\u_enc_1/_148_ ),
    .A2(\u_enc_1/_149_ ),
    .B1(\u_enc_1/_145_ ),
    .Y(\u_enc_1/_037_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_1/_321_  (.A_N(\u_enc_1/word_invert_s3 [5]),
    .B(\u_enc_1/net476 ),
    .Y(\u_enc_1/_150_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_1/_322_  (.A1(\u_enc_1/word_keep_s3 [5]),
    .A2(\u_enc_1/net475 ),
    .B1(\u_enc_1/_150_ ),
    .C1(\u_enc_1/net533 ),
    .Y(\u_enc_1/_151_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_323_  (.A1(\u_enc_1/net508 ),
    .A2(\u_enc_1/_151_ ),
    .B1(\u_enc_1/net216 ),
    .Y(\u_enc_1/_038_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_324_  (.A(\u_enc_1/word_invert_s3 [4]),
    .B_N(\u_enc_1/net476 ),
    .Y(\u_enc_1/_152_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_1/_325_  (.A1(\u_enc_1/word_keep_s3 [4]),
    .A2(\u_enc_1/net476 ),
    .B1(\u_enc_1/net533 ),
    .Y(\u_enc_1/_153_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_1/_326_  (.A1(\u_enc_1/_152_ ),
    .A2(\u_enc_1/_153_ ),
    .B1(\u_enc_1/_145_ ),
    .Y(\u_enc_1/_039_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_1/_327_  (.A_N(\u_enc_1/word_invert_s3 [3]),
    .B(\u_enc_1/net475 ),
    .Y(\u_enc_1/_154_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_1/_328_  (.A1(\u_enc_1/word_keep_s3 [3]),
    .A2(\u_enc_1/net475 ),
    .B1(\u_enc_1/_154_ ),
    .C1(\u_enc_1/net533 ),
    .Y(\u_enc_1/_155_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_329_  (.A1(\u_enc_1/net508 ),
    .A2(\u_enc_1/_155_ ),
    .B1(\u_enc_1/net217 ),
    .Y(\u_enc_1/_040_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_330_  (.A(\u_enc_1/word_invert_s3 [2]),
    .B_N(\u_enc_1/net476 ),
    .Y(\u_enc_1/_156_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_1/_331_  (.A1(\u_enc_1/word_keep_s3 [2]),
    .A2(\u_enc_1/net476 ),
    .B1(\u_enc_1/net534 ),
    .Y(\u_enc_1/_157_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_1/_332_  (.A1(\u_enc_1/_156_ ),
    .A2(\u_enc_1/_157_ ),
    .B1(\u_enc_1/_145_ ),
    .Y(\u_enc_1/_041_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_1/_333_  (.A_N(\u_enc_1/word_invert_s3 [1]),
    .B(\u_enc_1/net475 ),
    .Y(\u_enc_1/_158_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_1/_334_  (.A1(\u_enc_1/word_keep_s3 [1]),
    .A2(\u_enc_1/net475 ),
    .B1(\u_enc_1/_158_ ),
    .C1(\u_enc_1/net533 ),
    .Y(\u_enc_1/_159_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_335_  (.A1(\u_enc_1/net508 ),
    .A2(\u_enc_1/_159_ ),
    .B1(\u_enc_1/net217 ),
    .Y(\u_enc_1/_042_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_1/_336_  (.A_N(\u_enc_1/word_invert_s3 [0]),
    .B(\u_enc_1/net475 ),
    .Y(\u_enc_1/_160_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_1/_337_  (.A1(\u_enc_1/word_keep_s3 [0]),
    .A2(\u_enc_1/net475 ),
    .B1(\u_enc_1/_160_ ),
    .C1(\u_enc_1/net533 ),
    .Y(\u_enc_1/_161_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_338_  (.A1(\u_enc_1/net508 ),
    .A2(\u_enc_1/_161_ ),
    .B1(\u_enc_1/_074_ ),
    .Y(\u_enc_1/_043_ ));
 sky130_fd_sc_hd__a32oi_1 \u_enc_1/_339_  (.A1(\u_enc_1/net441 ),
    .A2(\u_enc_1/_133_ ),
    .A3(\u_enc_1/_127_ ),
    .B1(\u_enc_1/_124_ ),
    .B2(\u_enc_1/cnt [5]),
    .Y(\u_enc_1/_162_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_1/_340_  (.A(\u_enc_1/net529 ),
    .B(\u_enc_1/_124_ ),
    .Y(\u_enc_1/_163_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_1/_341_  (.A(\u_enc_1/_131_ ),
    .B(\u_enc_1/_163_ ),
    .Y(\u_enc_1/_164_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_342_  (.A(\u_enc_1/net432 ),
    .B(\u_enc_1/_164_ ),
    .Y(\u_enc_1/_165_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_343_  (.A(\u_enc_1/_136_ ),
    .B(\u_enc_1/_165_ ),
    .Y(\u_enc_1/_044_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_344_  (.A1(\u_enc_1/_133_ ),
    .A2(\u_enc_1/_127_ ),
    .B1(\u_enc_1/net441 ),
    .Y(\u_enc_1/_166_ ));
 sky130_fd_sc_hd__a311oi_1 \u_enc_1/_345_  (.A1(\u_enc_1/net441 ),
    .A2(\u_enc_1/_133_ ),
    .A3(\u_enc_1/_127_ ),
    .B1(\u_enc_1/_136_ ),
    .C1(\u_enc_1/_166_ ),
    .Y(\u_enc_1/_045_ ));
 sky130_fd_sc_hd__a21o_2 \u_enc_1/_346_  (.A1(\u_enc_1/_121_ ),
    .A2(\u_enc_1/net448 ),
    .B1(\u_enc_1/_126_ ),
    .X(\u_enc_1/_167_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_347_  (.A(\u_enc_1/_125_ ),
    .B_N(\u_enc_1/_133_ ),
    .Y(\u_enc_1/_168_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_348_  (.A(\u_enc_1/_167_ ),
    .B(\u_enc_1/_168_ ),
    .Y(\u_enc_1/_169_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_349_  (.A(\u_enc_1/_136_ ),
    .B(\u_enc_1/_169_ ),
    .Y(\u_enc_1/_046_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_350_  (.A1(\u_enc_1/_121_ ),
    .A2(\u_enc_1/net448 ),
    .B1(\u_enc_1/_136_ ),
    .Y(\u_enc_1/_170_ ));
 sky130_fd_sc_hd__o21a_1 \u_enc_1/_351_  (.A1(\u_enc_1/_121_ ),
    .A2(\u_enc_1/net448 ),
    .B1(\u_enc_1/_170_ ),
    .X(\u_enc_1/_047_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_1/_352_  (.A(\u_enc_1/net531 ),
    .B(\u_enc_1/_116_ ),
    .X(\u_enc_1/_171_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_353_  (.A1(\u_enc_1/net457 ),
    .A2(\u_enc_1/_171_ ),
    .B1(\u_enc_1/_136_ ),
    .Y(\u_enc_1/_172_ ));
 sky130_fd_sc_hd__o21a_1 \u_enc_1/_354_  (.A1(\u_enc_1/net457 ),
    .A2(\u_enc_1/_171_ ),
    .B1(\u_enc_1/_172_ ),
    .X(\u_enc_1/_048_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_355_  (.A1(\u_enc_1/_117_ ),
    .A2(\u_enc_1/_108_ ),
    .B1(\u_enc_1/net474 ),
    .Y(\u_enc_1/_173_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_356_  (.A(\u_enc_1/net532 ),
    .B(\u_enc_1/_173_ ),
    .Y(\u_enc_1/_174_ ));
 sky130_fd_sc_hd__nor3_1 \u_enc_1/_357_  (.A(\u_enc_1/net457 ),
    .B(\u_enc_1/_136_ ),
    .C(\u_enc_1/_174_ ),
    .Y(\u_enc_1/_049_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_358_  (.A(\u_enc_1/net193 ),
    .B_N(\u_enc_1/net573 ),
    .Y(\u_enc_1/_050_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_359_  (.A(\u_enc_1/net191 ),
    .B_N(\u_enc_1/net536 ),
    .Y(\u_enc_1/_051_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_360_  (.A(\u_enc_1/net192 ),
    .B_N(\u_enc_1/net537 ),
    .Y(\u_enc_1/_052_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_361_  (.A(\u_enc_1/net193 ),
    .B_N(\u_enc_1/net575 ),
    .Y(\u_enc_1/_053_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_362_  (.A(\u_enc_1/net192 ),
    .B_N(\u_enc_1/qm_s2 [5]),
    .Y(\u_enc_1/_054_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_1/_363_  (.A(\u_enc_1/qm_s2 [2]),
    .Y(\u_enc_1/_175_ ));
 sky130_fd_sc_hd__xor3_1 \u_enc_1/_364_  (.A(\u_enc_1/net539 ),
    .B(\u_enc_1/net538 ),
    .C(\u_enc_1/qm_s2 [3]),
    .X(\u_enc_1/_176_ ));
 sky130_fd_sc_hd__xor3_1 \u_enc_1/_365_  (.A(\u_enc_1/qm_s2 [5]),
    .B(\u_enc_1/net537 ),
    .C(\u_enc_1/_176_ ),
    .X(\u_enc_1/_177_ ));
 sky130_fd_sc_hd__xnor3_1 \u_enc_1/_366_  (.A(\u_enc_1/qm_s2 [4]),
    .B(\u_enc_1/net536 ),
    .C(\u_enc_1/_177_ ),
    .X(\u_enc_1/_178_ ));
 sky130_fd_sc_hd__or2_0 \u_enc_1/_367_  (.A(\u_enc_1/_175_ ),
    .B(\u_enc_1/_178_ ),
    .X(\u_enc_1/_179_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_1/_369_  (.A(\u_enc_1/qm_s2 [4]),
    .B(\u_enc_1/net536 ),
    .C(\u_enc_1/_177_ ),
    .X(\u_enc_1/_181_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_1/_370_  (.A(\u_enc_1/net539 ),
    .B(\u_enc_1/net538 ),
    .C(\u_enc_1/qm_s2 [3]),
    .X(\u_enc_1/_182_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_1/_371_  (.A(\u_enc_1/qm_s2 [5]),
    .B(\u_enc_1/net537 ),
    .C(\u_enc_1/_176_ ),
    .X(\u_enc_1/_183_ ));
 sky130_fd_sc_hd__xor2_2 \u_enc_1/_372_  (.A(\u_enc_1/_182_ ),
    .B(\u_enc_1/_183_ ),
    .X(\u_enc_1/_184_ ));
 sky130_fd_sc_hd__xnor2_4 \u_enc_1/_373_  (.A(\u_enc_1/net472 ),
    .B(\u_enc_1/net471 ),
    .Y(\u_enc_1/_185_ ));
 sky130_fd_sc_hd__xor2_2 \u_enc_1/_374_  (.A(\u_enc_1/net455 ),
    .B(\u_enc_1/net559 ),
    .X(\u_enc_1/_186_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_1/_375_  (.A(\u_enc_1/_175_ ),
    .B(\u_enc_1/_178_ ),
    .Y(\u_enc_1/_187_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_1/_376_  (.A(\u_enc_1/net455 ),
    .B(\u_enc_1/_187_ ),
    .Y(\u_enc_1/_188_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_377_  (.A(\u_enc_1/net535 ),
    .B(\u_enc_1/_188_ ),
    .Y(\u_enc_1/_189_ ));
 sky130_fd_sc_hd__nor2_2 \u_enc_1/_378_  (.A(\u_enc_1/net440 ),
    .B(\u_enc_1/_189_ ),
    .Y(\u_enc_1/_190_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_1/_379_  (.A(\u_enc_1/_182_ ),
    .B(\u_enc_1/_183_ ),
    .Y(\u_enc_1/_191_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_1/_380_  (.A(\u_enc_1/net472 ),
    .B(\u_enc_1/net471 ),
    .Y(\u_enc_1/_192_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_1/_381_  (.A1(\u_enc_1/net455 ),
    .A2(\u_enc_1/net559 ),
    .B1(\u_enc_1/_192_ ),
    .C1(\u_enc_1/_191_ ),
    .Y(\u_enc_1/_193_ ));
 sky130_fd_sc_hd__o31a_2 \u_enc_1/_382_  (.A1(\u_enc_1/net455 ),
    .A2(\u_enc_1/_191_ ),
    .A3(\u_enc_1/net559 ),
    .B1(\u_enc_1/net22 ),
    .X(\u_enc_1/_194_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_1/_383_  (.A(\u_enc_1/net513 ),
    .B(\u_enc_1/net21 ),
    .Y(\u_enc_1/_195_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_384_  (.A1(\u_enc_1/net424 ),
    .A2(\u_enc_1/_194_ ),
    .B1(\u_enc_1/_195_ ),
    .Y(\u_enc_1/_055_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_1/_385_  (.A1(\u_enc_1/net424 ),
    .A2(\u_enc_1/_194_ ),
    .B1(\u_enc_1/net513 ),
    .Y(\u_enc_1/_196_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_386_  (.A1(\u_enc_1/net424 ),
    .A2(\u_enc_1/_194_ ),
    .B1(\u_enc_1/_196_ ),
    .Y(\u_enc_1/_056_ ));
 sky130_fd_sc_hd__nor3_1 \u_enc_1/_387_  (.A(\u_enc_1/net535 ),
    .B(\u_enc_1/_185_ ),
    .C(\u_enc_1/_188_ ),
    .Y(\u_enc_1/_197_ ));
 sky130_fd_sc_hd__nor3_1 \u_enc_1/_388_  (.A(\u_enc_1/net215 ),
    .B(\u_enc_1/net424 ),
    .C(\u_enc_1/_197_ ),
    .Y(\u_enc_1/_057_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_1/_389_  (.A(\u_enc_1/net535 ),
    .B(\u_enc_1/_188_ ),
    .X(\u_enc_1/_198_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_390_  (.A(\u_enc_1/net210 ),
    .B(\u_enc_1/net431 ),
    .Y(\u_enc_1/_058_ ));
 sky130_fd_sc_hd__a21oi_2 \u_enc_1/_391_  (.A1(\u_enc_1/net455 ),
    .A2(\u_enc_1/_187_ ),
    .B1(\u_enc_1/net535 ),
    .Y(\u_enc_1/_199_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_392_  (.A(\u_enc_1/net440 ),
    .B_N(\u_enc_1/_199_ ),
    .Y(\u_enc_1/_200_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_1/_393_  (.A(\u_enc_1/_194_ ),
    .B(\u_enc_1/net430 ),
    .Y(\u_enc_1/_201_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_1/_394_  (.A1(\u_enc_1/net20 ),
    .A2(\u_enc_1/_201_ ),
    .B1(\u_enc_1/net215 ),
    .Y(\u_enc_1/_059_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_1/_395_  (.A(\u_enc_1/_194_ ),
    .B(\u_enc_1/net430 ),
    .X(\u_enc_1/_202_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_396_  (.A(\u_enc_1/net210 ),
    .B(\u_enc_1/_202_ ),
    .Y(\u_enc_1/_060_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_1/_397_  (.A(\u_enc_1/net440 ),
    .B(\u_enc_1/_199_ ),
    .Y(\u_enc_1/_203_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_398_  (.A(\u_enc_1/net210 ),
    .B(\u_enc_1/_203_ ),
    .Y(\u_enc_1/_061_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_1/_399_  (.A(\u_enc_1/net513 ),
    .B(\u_enc_1/net431 ),
    .X(\u_enc_1/_062_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_400_  (.A(\u_enc_1/net191 ),
    .B_N(\u_enc_1/qm_s2 [4]),
    .Y(\u_enc_1/_063_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_401_  (.A(\u_enc_1/_143_ ),
    .B_N(\u_enc_1/qm_s2 [3]),
    .Y(\u_enc_1/_064_ ));
 sky130_fd_sc_hd__and3b_1 \u_enc_1/_402_  (.A_N(\u_enc_1/net440 ),
    .B(\u_enc_1/_188_ ),
    .C(\u_enc_1/_194_ ),
    .X(\u_enc_1/_204_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_1/_403_  (.A(\u_enc_1/net513 ),
    .B(\u_enc_1/_204_ ),
    .X(\u_enc_1/_065_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_404_  (.A(\u_enc_1/_195_ ),
    .B(\u_enc_1/_204_ ),
    .Y(\u_enc_1/_066_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_405_  (.A(\u_enc_1/net191 ),
    .B_N(\u_enc_1/net535 ),
    .Y(\u_enc_1/_067_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_406_  (.A(\u_enc_1/net194 ),
    .B_N(\u_enc_1/de_s2 ),
    .Y(\u_enc_1/_068_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_407_  (.A(\u_enc_1/_072_ ),
    .B_N(\u_enc_1/ctrl_s2 [1]),
    .Y(\u_enc_1/_069_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_1/_408_  (.A(\u_enc_1/net211 ),
    .B(\u_enc_1/_175_ ),
    .Y(\u_enc_1/_070_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_1/_409_  (.A(\u_enc_1/net267 ),
    .B_N(\u_enc_1/net538 ),
    .Y(\u_enc_1/_071_ ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_410_  (.CLK(clknet_leaf_6_clk_pix_regs),
    .D(\u_enc_1/_062_ ),
    .Q(\u_enc_1/delta_keep_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_411_  (.CLK(clknet_leaf_6_clk_pix_regs),
    .D(\u_enc_1/_061_ ),
    .Q(\u_enc_1/delta_keep_s3 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_412_  (.CLK(clknet_leaf_6_clk_pix_regs),
    .D(\u_enc_1/_060_ ),
    .Q(\u_enc_1/delta_keep_s3 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_413_  (.CLK(clknet_leaf_7_clk_pix_regs),
    .D(\u_enc_1/_059_ ),
    .Q(\u_enc_1/delta_keep_s3 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_414_  (.CLK(clknet_leaf_6_clk_pix_regs),
    .D(\u_enc_1/_058_ ),
    .Q(\u_enc_1/delta_invert_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_415_  (.CLK(clknet_leaf_6_clk_pix_regs),
    .D(\u_enc_1/_057_ ),
    .Q(\u_enc_1/delta_invert_s3 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_416_  (.CLK(clknet_leaf_7_clk_pix_regs),
    .D(\u_enc_1/_056_ ),
    .Q(\u_enc_1/delta_invert_s3 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_417_  (.CLK(clknet_leaf_7_clk_pix_regs),
    .D(\u_enc_1/_055_ ),
    .Q(\u_enc_1/delta_invert_s3 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_418_  (.CLK(clknet_leaf_27_clk_pix_regs),
    .D(\u_enc_1/_006_ ),
    .Q(\u_enc_1/de_s1 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_419_  (.CLK(clknet_leaf_29_clk_pix_regs),
    .D(\u_enc_1/_005_ ),
    .Q(\u_enc_1/use_xnor_s1 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_420_  (.CLK(clknet_leaf_28_clk_pix_regs),
    .D(\u_enc_1/_034_ ),
    .Q(\u_enc_1/d_s1 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_421_  (.CLK(clknet_leaf_28_clk_pix_regs),
    .D(\u_enc_1/_033_ ),
    .Q(\u_enc_1/d_s1 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_422_  (.CLK(clknet_leaf_28_clk_pix_regs),
    .D(\u_enc_1/_032_ ),
    .Q(\u_enc_1/d_s1 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_423_  (.CLK(clknet_leaf_28_clk_pix_regs),
    .D(\u_enc_1/_031_ ),
    .Q(\u_enc_1/d_s1 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_424_  (.CLK(clknet_leaf_28_clk_pix_regs),
    .D(\u_enc_1/_030_ ),
    .Q(\u_enc_1/d_s1 [4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_425_  (.CLK(clknet_leaf_28_clk_pix_regs),
    .D(\u_enc_1/_029_ ),
    .Q(\u_enc_1/d_s1 [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_426_  (.CLK(clknet_leaf_28_clk_pix_regs),
    .D(\u_enc_1/_028_ ),
    .Q(\u_enc_1/d_s1 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_427_  (.CLK(clknet_leaf_28_clk_pix_regs),
    .D(\u_enc_1/_004_ ),
    .Q(\u_enc_1/d_s1 [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_428_  (.CLK(clknet_leaf_27_clk_pix_regs),
    .D(\u_enc_1/_027_ ),
    .Q(\u_enc_1/ctrl_s2 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_429_  (.CLK(clknet_leaf_26_clk_pix_regs),
    .D(\u_enc_1/_003_ ),
    .Q(\u_enc_1/ctrl_s2 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_430_  (.CLK(clknet_leaf_27_clk_pix_regs),
    .D(\u_enc_1/_002_ ),
    .Q(\u_enc_1/de_s2 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_431_  (.CLK(clknet_leaf_29_clk_pix_regs),
    .D(\u_enc_1/_026_ ),
    .Q(\u_enc_1/qm_s2 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_432_  (.CLK(clknet_leaf_0_clk_pix_regs),
    .D(\u_enc_1/_025_ ),
    .Q(\u_enc_1/qm_s2 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_433_  (.CLK(clknet_leaf_1_clk_pix_regs),
    .D(\u_enc_1/_024_ ),
    .Q(\u_enc_1/qm_s2 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_434_  (.CLK(clknet_leaf_0_clk_pix_regs),
    .D(\u_enc_1/_023_ ),
    .Q(\u_enc_1/qm_s2 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_435_  (.CLK(clknet_leaf_1_clk_pix_regs),
    .D(\u_enc_1/_022_ ),
    .Q(\u_enc_1/qm_s2 [4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_436_  (.CLK(clknet_leaf_1_clk_pix_regs),
    .D(\u_enc_1/_021_ ),
    .Q(\u_enc_1/qm_s2 [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_437_  (.CLK(clknet_leaf_1_clk_pix_regs),
    .D(\u_enc_1/_020_ ),
    .Q(\u_enc_1/qm_s2 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_438_  (.CLK(clknet_leaf_1_clk_pix_regs),
    .D(\u_enc_1/_017_ ),
    .Q(\u_enc_1/qm_s2 [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_439_  (.CLK(clknet_leaf_2_clk_pix_regs),
    .D(\u_enc_1/_001_ ),
    .Q(\u_enc_1/qm_s2 [8]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_440_  (.CLK(clknet_leaf_27_clk_pix_regs),
    .D(\u_enc_1/_016_ ),
    .Q(\u_enc_1/ctrl_s3 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_441_  (.CLK(clknet_leaf_27_clk_pix_regs),
    .D(\u_enc_1/_069_ ),
    .Q(\u_enc_1/ctrl_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_442_  (.CLK(clknet_leaf_27_clk_pix_regs),
    .D(\u_enc_1/_068_ ),
    .Q(\u_enc_1/de_s3 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_443_  (.CLK(clknet_leaf_2_clk_pix_regs),
    .D(\u_enc_1/_067_ ),
    .Q(\u_enc_1/qm8_s3 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_444_  (.CLK(clknet_leaf_7_clk_pix_regs),
    .D(\u_enc_1/_066_ ),
    .Q(\u_enc_1/disp_pos_s3 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_445_  (.CLK(clknet_leaf_7_clk_pix_regs),
    .D(\u_enc_1/_065_ ),
    .Q(\u_enc_1/disp_zero_s3 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_446_  (.CLK(clknet_leaf_27_clk_pix_regs),
    .D(\u_enc_1/net513 ),
    .Q(\u_enc_1/word_invert_s3 [9]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_447_  (.CLK(clknet_leaf_0_clk_pix_regs),
    .D(\u_enc_1/_015_ ),
    .Q(\u_enc_1/word_invert_s3 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_448_  (.CLK(clknet_leaf_0_clk_pix_regs),
    .D(\u_enc_1/_014_ ),
    .Q(\u_enc_1/word_invert_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_449_  (.CLK(clknet_leaf_1_clk_pix_regs),
    .D(\u_enc_1/_013_ ),
    .Q(\u_enc_1/word_invert_s3 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_450_  (.CLK(clknet_leaf_0_clk_pix_regs),
    .D(\u_enc_1/_012_ ),
    .Q(\u_enc_1/word_invert_s3 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_451_  (.CLK(clknet_leaf_2_clk_pix_regs),
    .D(\u_enc_1/_011_ ),
    .Q(\u_enc_1/word_invert_s3 [4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_452_  (.CLK(clknet_leaf_1_clk_pix_regs),
    .D(\u_enc_1/_010_ ),
    .Q(\u_enc_1/word_invert_s3 [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_453_  (.CLK(clknet_leaf_2_clk_pix_regs),
    .D(\u_enc_1/_009_ ),
    .Q(\u_enc_1/word_invert_s3 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_454_  (.CLK(clknet_leaf_2_clk_pix_regs),
    .D(\u_enc_1/_008_ ),
    .Q(\u_enc_1/word_invert_s3 [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_455_  (.CLK(clknet_leaf_0_clk_pix_regs),
    .D(\u_enc_1/_007_ ),
    .Q(\u_enc_1/word_keep_s3 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_456_  (.CLK(clknet_leaf_0_clk_pix_regs),
    .D(\u_enc_1/_071_ ),
    .Q(\u_enc_1/word_keep_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_457_  (.CLK(clknet_leaf_2_clk_pix_regs),
    .D(\u_enc_1/_070_ ),
    .Q(\u_enc_1/word_keep_s3 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_458_  (.CLK(clknet_leaf_0_clk_pix_regs),
    .D(\u_enc_1/_064_ ),
    .Q(\u_enc_1/word_keep_s3 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_459_  (.CLK(clknet_leaf_2_clk_pix_regs),
    .D(\u_enc_1/_063_ ),
    .Q(\u_enc_1/word_keep_s3 [4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_460_  (.CLK(clknet_leaf_1_clk_pix_regs),
    .D(\u_enc_1/_054_ ),
    .Q(\u_enc_1/word_keep_s3 [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_461_  (.CLK(clknet_leaf_3_clk_pix_regs),
    .D(\u_enc_1/_052_ ),
    .Q(\u_enc_1/word_keep_s3 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_462_  (.CLK(clknet_leaf_2_clk_pix_regs),
    .D(\u_enc_1/_051_ ),
    .Q(\u_enc_1/word_keep_s3 [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_463_  (.CLK(clknet_leaf_5_clk_pix_regs),
    .D(\u_enc_1/_049_ ),
    .Q(\u_enc_1/cnt [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_464_  (.CLK(clknet_leaf_8_clk_pix_regs),
    .D(\u_enc_1/_048_ ),
    .Q(\u_enc_1/cnt [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_465_  (.CLK(clknet_leaf_8_clk_pix_regs),
    .D(\u_enc_1/_047_ ),
    .Q(\u_enc_1/cnt [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_466_  (.CLK(clknet_leaf_8_clk_pix_regs),
    .D(\u_enc_1/_046_ ),
    .Q(\u_enc_1/cnt [4]));
 sky130_fd_sc_hd__dfxtp_2 \u_enc_1/_467_  (.CLK(clknet_leaf_8_clk_pix_regs),
    .D(\u_enc_1/net4 ),
    .Q(\u_enc_1/cnt [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_468_  (.CLK(clknet_leaf_8_clk_pix_regs),
    .D(\u_enc_1/_044_ ),
    .Q(\u_enc_1/cnt [6]));
 sky130_fd_sc_hd__dfxtp_2 \u_enc_1/_469_  (.CLK(clknet_leaf_7_clk_pix_regs),
    .D(\u_enc_1/_019_ ),
    .Q(\u_enc_1/cnt [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_470_  (.CLK(clknet_leaf_26_clk_pix_regs),
    .D(\u_enc_1/_043_ ),
    .Q(char_1[0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_471_  (.CLK(clknet_leaf_25_clk_pix_regs),
    .D(\u_enc_1/_042_ ),
    .Q(char_1[1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_472_  (.CLK(clknet_leaf_3_clk_pix_regs),
    .D(\u_enc_1/_041_ ),
    .Q(char_1[2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_473_  (.CLK(clknet_leaf_26_clk_pix_regs),
    .D(\u_enc_1/_040_ ),
    .Q(char_1[3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_474_  (.CLK(clknet_leaf_3_clk_pix_regs),
    .D(\u_enc_1/_039_ ),
    .Q(char_1[4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_475_  (.CLK(clknet_leaf_26_clk_pix_regs),
    .D(\u_enc_1/_038_ ),
    .Q(char_1[5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_476_  (.CLK(clknet_leaf_3_clk_pix_regs),
    .D(\u_enc_1/_037_ ),
    .Q(char_1[6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_477_  (.CLK(clknet_leaf_26_clk_pix_regs),
    .D(\u_enc_1/_036_ ),
    .Q(char_1[7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_478_  (.CLK(clknet_leaf_3_clk_pix_regs),
    .D(\u_enc_1/_035_ ),
    .Q(char_1[8]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_479_  (.CLK(clknet_leaf_26_clk_pix_regs),
    .D(\u_enc_1/_018_ ),
    .Q(char_1[9]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_480_  (.CLK(clknet_leaf_26_clk_pix_regs),
    .D(\u_enc_1/_050_ ),
    .Q(\u_enc_1/ctrl_s1 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_1/_481_  (.CLK(clknet_leaf_26_clk_pix_regs),
    .D(\u_enc_1/_053_ ),
    .Q(\u_enc_1/ctrl_s1 [1]));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_1/hold573  (.A(ctrl_1[0]),
    .X(\u_enc_1/net573 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_1/hold574  (.A(de_1),
    .X(\u_enc_1/net574 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_1/hold575  (.A(ctrl_1[1]),
    .X(\u_enc_1/net575 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_1/hold577  (.A(data_1[1]),
    .X(\u_enc_1/net577 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_1/hold593  (.A(data_1[6]),
    .X(\u_enc_1/net593 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_1/hold595  (.A(data_1[5]),
    .X(\u_enc_1/net595 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_1/hold599  (.A(data_1[4]),
    .X(\u_enc_1/net599 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_1/hold600  (.A(data_1[2]),
    .X(\u_enc_1/net600 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_1/hold601  (.A(data_1[3]),
    .X(\u_enc_1/net601 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_1/hold605  (.A(data_1[7]),
    .X(\u_enc_1/net605 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_1/hold606  (.A(data_1[0]),
    .X(\u_enc_1/net606 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew191  (.A(\u_enc_1/net192 ),
    .X(\u_enc_1/net191 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew192  (.A(\u_enc_1/_143_ ),
    .X(\u_enc_1/net192 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew193  (.A(\u_enc_1/net194 ),
    .X(\u_enc_1/net193 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew206  (.A(\u_enc_1/net207 ),
    .X(\u_enc_1/net206 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew207  (.A(\u_enc_1/_092_ ),
    .X(\u_enc_1/net207 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew208  (.A(\u_enc_1/_092_ ),
    .X(\u_enc_1/net208 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew209  (.A(\u_enc_1/_091_ ),
    .X(\u_enc_1/net209 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew210  (.A(\u_enc_1/net211 ),
    .X(\u_enc_1/net210 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew211  (.A(\u_enc_1/net212 ),
    .X(\u_enc_1/net211 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew212  (.A(\u_enc_1/_091_ ),
    .X(\u_enc_1/net212 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew215  (.A(\u_enc_1/net216 ),
    .X(\u_enc_1/net215 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew216  (.A(\u_enc_1/net217 ),
    .X(\u_enc_1/net216 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew217  (.A(\u_enc_1/_074_ ),
    .X(\u_enc_1/net217 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew219  (.A(\u_enc_1/net220 ),
    .X(\u_enc_1/net219 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew221  (.A(\u_enc_1/net222 ),
    .X(\u_enc_1/net221 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew222  (.A(\u_enc_1/_073_ ),
    .X(\u_enc_1/net222 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew267  (.A(\u_enc_1/net268 ),
    .X(\u_enc_1/net267 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/load_slew268  (.A(\u_enc_1/_072_ ),
    .X(\u_enc_1/net268 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/max_cap194  (.A(\u_enc_1/_143_ ),
    .X(\u_enc_1/net194 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/max_cap198  (.A(\u_enc_1/net199 ),
    .X(\u_enc_1/net198 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/max_cap20  (.A(\u_enc_1/net21 ),
    .X(\u_enc_1/net20 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/max_cap205  (.A(\u_enc_1/net206 ),
    .X(\u_enc_1/net205 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/max_cap218  (.A(\u_enc_1/_074_ ),
    .X(\u_enc_1/net218 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/max_cap22  (.A(\u_enc_1/net23 ),
    .X(\u_enc_1/net22 ));
 sky130_fd_sc_hd__clkbuf_2 \u_enc_1/max_cap559  (.A(\u_enc_1/_185_ ),
    .X(\u_enc_1/net559 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place424  (.A(\u_enc_1/_190_ ),
    .X(\u_enc_1/net424 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place430  (.A(\u_enc_1/_200_ ),
    .X(\u_enc_1/net430 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place431  (.A(\u_enc_1/_198_ ),
    .X(\u_enc_1/net431 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place432  (.A(\u_enc_1/_162_ ),
    .X(\u_enc_1/net432 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place433  (.A(\u_enc_1/_128_ ),
    .X(\u_enc_1/net433 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place440  (.A(\u_enc_1/_186_ ),
    .X(\u_enc_1/net440 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place441  (.A(\u_enc_1/_132_ ),
    .X(\u_enc_1/net441 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place447  (.A(\u_enc_1/_130_ ),
    .X(\u_enc_1/net447 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place448  (.A(\u_enc_1/_123_ ),
    .X(\u_enc_1/net448 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place455  (.A(\u_enc_1/_179_ ),
    .X(\u_enc_1/net455 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place456  (.A(\u_enc_1/_122_ ),
    .X(\u_enc_1/net456 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place457  (.A(\u_enc_1/_120_ ),
    .X(\u_enc_1/net457 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place458  (.A(\u_enc_1/_098_ ),
    .X(\u_enc_1/net458 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place471  (.A(\u_enc_1/_184_ ),
    .X(\u_enc_1/net471 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place472  (.A(\u_enc_1/_181_ ),
    .X(\u_enc_1/net472 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place473  (.A(\u_enc_1/_139_ ),
    .X(\u_enc_1/net473 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place474  (.A(\u_enc_1/_118_ ),
    .X(\u_enc_1/net474 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place475  (.A(\u_enc_1/net476 ),
    .X(\u_enc_1/net475 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place476  (.A(\u_enc_1/_108_ ),
    .X(\u_enc_1/net476 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place477  (.A(\u_enc_1/_096_ ),
    .X(\u_enc_1/net477 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place478  (.A(\u_enc_1/_083_ ),
    .X(\u_enc_1/net478 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place494  (.A(\u_enc_1/_107_ ),
    .X(\u_enc_1/net494 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place495  (.A(\u_enc_1/_094_ ),
    .X(\u_enc_1/net495 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place496  (.A(\u_enc_1/_082_ ),
    .X(\u_enc_1/net496 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place507  (.A(\u_enc_1/_140_ ),
    .X(\u_enc_1/net507 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place508  (.A(\u_enc_1/_113_ ),
    .X(\u_enc_1/net508 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place509  (.A(\u_enc_1/_103_ ),
    .X(\u_enc_1/net509 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place510  (.A(\u_enc_1/_097_ ),
    .X(\u_enc_1/net510 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place511  (.A(\u_enc_1/_095_ ),
    .X(\u_enc_1/net511 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place512  (.A(\u_enc_1/_077_ ),
    .X(\u_enc_1/net512 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place513  (.A(\u_enc_1/_000_ [9]),
    .X(\u_enc_1/net513 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place529  (.A(\u_enc_1/cnt [6]),
    .X(\u_enc_1/net529 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place530  (.A(\u_enc_1/cnt [3]),
    .X(\u_enc_1/net530 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place531  (.A(\u_enc_1/cnt [2]),
    .X(\u_enc_1/net531 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place532  (.A(\u_enc_1/cnt [1]),
    .X(\u_enc_1/net532 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place533  (.A(\u_enc_1/net534 ),
    .X(\u_enc_1/net533 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place534  (.A(\u_enc_1/de_s3 ),
    .X(\u_enc_1/net534 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place535  (.A(\u_enc_1/qm_s2 [8]),
    .X(\u_enc_1/net535 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place536  (.A(\u_enc_1/qm_s2 [7]),
    .X(\u_enc_1/net536 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place537  (.A(\u_enc_1/qm_s2 [6]),
    .X(\u_enc_1/net537 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place538  (.A(\u_enc_1/qm_s2 [1]),
    .X(\u_enc_1/net538 ));
 sky130_fd_sc_hd__buf_4 \u_enc_1/place539  (.A(\u_enc_1/qm_s2 [0]),
    .X(\u_enc_1/net539 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire197  (.A(\u_enc_1/net199 ),
    .X(\u_enc_1/net197 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire199  (.A(\u_enc_1/_104_ ),
    .X(\u_enc_1/net199 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire21  (.A(\u_enc_1/net23 ),
    .X(\u_enc_1/net21 ));
 sky130_fd_sc_hd__buf_1 \u_enc_1/wire220  (.A(\u_enc_1/net221 ),
    .X(\u_enc_1/net220 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire23  (.A(\u_enc_1/_193_ ),
    .X(\u_enc_1/net23 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire4  (.A(\u_enc_1/net5 ),
    .X(\u_enc_1/net4 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire402  (.A(\u_enc_1/net403 ),
    .X(\u_enc_1/net402 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire403  (.A(\u_enc_1/net554 ),
    .X(\u_enc_1/net403 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire406  (.A(\u_enc_1/_147_ ),
    .X(\u_enc_1/net406 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire5  (.A(\u_enc_1/net6 ),
    .X(\u_enc_1/net5 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire554  (.A(\u_enc_1/net555 ),
    .X(\u_enc_1/net554 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire555  (.A(\u_enc_1/_045_ ),
    .X(\u_enc_1/net555 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire563  (.A(\u_enc_1/_138_ ),
    .X(\u_enc_1/net563 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire564  (.A(\u_enc_1/_106_ ),
    .X(\u_enc_1/net564 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire565  (.A(\u_enc_1/_099_ ),
    .X(\u_enc_1/net565 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_1/wire6  (.A(\u_enc_1/net402 ),
    .X(\u_enc_1/net6 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/_205_  (.A(net272),
    .X(\u_enc_2/_072_ ));
 sky130_fd_sc_hd__clkinv_1 \u_enc_2/_206_  (.A(\u_enc_2/net265 ),
    .Y(\u_enc_2/_000_ [9]));
 sky130_fd_sc_hd__buf_1 \u_enc_2/_207_  (.A(\u_enc_2/net265 ),
    .X(\u_enc_2/_073_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_208_  (.A(\u_enc_2/net190 ),
    .B(\u_enc_2/net528 ),
    .Y(\u_enc_2/_001_ ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/_209_  (.A(\u_enc_2/net266 ),
    .X(\u_enc_2/_074_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_210_  (.A(\u_enc_2/net183 ),
    .B_N(\u_enc_2/de_s1 ),
    .Y(\u_enc_2/_002_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_211_  (.A(\u_enc_2/net183 ),
    .B_N(\u_enc_2/ctrl_s1 [1]),
    .Y(\u_enc_2/_003_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_212_  (.A(\u_enc_2/net183 ),
    .B_N(\u_enc_2/net602 ),
    .Y(\u_enc_2/_004_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_2/_213_  (.A(data_2[0]),
    .B(data_2[1]),
    .C(data_2[3]),
    .X(\u_enc_2/_075_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_214_  (.A(data_2[0]),
    .B(data_2[1]),
    .Y(\u_enc_2/_076_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_215_  (.A(data_2[3]),
    .B(\u_enc_2/_076_ ),
    .Y(\u_enc_2/_077_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_2/_216_  (.A(data_2[6]),
    .B(data_2[5]),
    .C(\u_enc_2/net505 ),
    .X(\u_enc_2/_078_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_2/_217_  (.A(\u_enc_2/_075_ ),
    .B(\u_enc_2/_078_ ),
    .X(\u_enc_2/_079_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_2/_218_  (.A(\u_enc_2/net592 ),
    .Y(\u_enc_2/_080_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_219_  (.A(data_2[0]),
    .B(\u_enc_2/_080_ ),
    .Y(\u_enc_2/_081_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_220_  (.A(data_2[6]),
    .B(\u_enc_2/net505 ),
    .Y(\u_enc_2/_082_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_221_  (.A(data_2[5]),
    .B(\u_enc_2/net493 ),
    .Y(\u_enc_2/_083_ ));
 sky130_fd_sc_hd__o211a_1 \u_enc_2/_222_  (.A1(data_2[7]),
    .A2(\u_enc_2/_079_ ),
    .B1(\u_enc_2/net470 ),
    .C1(data_2[4]),
    .X(\u_enc_2/_084_ ));
 sky130_fd_sc_hd__o32a_1 \u_enc_2/_223_  (.A1(data_2[4]),
    .A2(data_2[7]),
    .A3(\u_enc_2/net470 ),
    .B1(\u_enc_2/_078_ ),
    .B2(\u_enc_2/_075_ ),
    .X(\u_enc_2/_085_ ));
 sky130_fd_sc_hd__o22ai_1 \u_enc_2/_224_  (.A1(\u_enc_2/_079_ ),
    .A2(\u_enc_2/_081_ ),
    .B1(\u_enc_2/_084_ ),
    .B2(\u_enc_2/_085_ ),
    .Y(\u_enc_2/_086_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_2/_225_  (.A1(data_2[4]),
    .A2(\u_enc_2/net470 ),
    .B1(data_2[7]),
    .Y(\u_enc_2/_087_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_226_  (.A1(data_2[4]),
    .A2(\u_enc_2/net470 ),
    .B1(\u_enc_2/_079_ ),
    .Y(\u_enc_2/_088_ ));
 sky130_fd_sc_hd__a22oi_1 \u_enc_2/_227_  (.A1(data_2[0]),
    .A2(\u_enc_2/_080_ ),
    .B1(\u_enc_2/_087_ ),
    .B2(\u_enc_2/_088_ ),
    .Y(\u_enc_2/_089_ ));
 sky130_fd_sc_hd__o22ai_1 \u_enc_2/_228_  (.A1(\u_enc_2/_075_ ),
    .A2(\u_enc_2/_078_ ),
    .B1(\u_enc_2/_084_ ),
    .B2(\u_enc_2/_089_ ),
    .Y(\u_enc_2/_090_ ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/_229_  (.A(\u_enc_2/net266 ),
    .X(\u_enc_2/_091_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_230_  (.A1(\u_enc_2/_086_ ),
    .A2(\u_enc_2/_090_ ),
    .B1(\u_enc_2/net179 ),
    .Y(\u_enc_2/_005_ ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/_231_  (.A(\u_enc_2/_072_ ),
    .X(\u_enc_2/_092_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_232_  (.A(\u_enc_2/net173 ),
    .B_N(\u_enc_2/net572 ),
    .Y(\u_enc_2/_006_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_233_  (.A(\u_enc_2/_092_ ),
    .B_N(\u_enc_2/net527 ),
    .Y(\u_enc_2/_007_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_234_  (.A(\u_enc_2/net187 ),
    .B(\u_enc_2/net525 ),
    .Y(\u_enc_2/_008_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_235_  (.A(\u_enc_2/net188 ),
    .B(\u_enc_2/net526 ),
    .Y(\u_enc_2/_009_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_236_  (.A(\u_enc_2/net187 ),
    .B(\u_enc_2/qm_s2 [5]),
    .Y(\u_enc_2/_010_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_237_  (.A(\u_enc_2/net187 ),
    .B(\u_enc_2/qm_s2 [4]),
    .Y(\u_enc_2/_011_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_238_  (.A(\u_enc_2/net189 ),
    .B(\u_enc_2/qm_s2 [3]),
    .Y(\u_enc_2/_012_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_239_  (.A(\u_enc_2/net188 ),
    .B(\u_enc_2/qm_s2 [2]),
    .Y(\u_enc_2/_013_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_240_  (.A(\u_enc_2/net189 ),
    .B(\u_enc_2/qm_s2 [1]),
    .Y(\u_enc_2/_014_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_241_  (.A(\u_enc_2/_073_ ),
    .B(\u_enc_2/net527 ),
    .Y(\u_enc_2/_015_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_242_  (.A(\u_enc_2/net176 ),
    .B_N(\u_enc_2/ctrl_s2 [0]),
    .Y(\u_enc_2/_016_ ));
 sky130_fd_sc_hd__xor2_2 \u_enc_2/_243_  (.A(\u_enc_2/d_s1 [0]),
    .B(\u_enc_2/d_s1 [1]),
    .X(\u_enc_2/_093_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_244_  (.A(\u_enc_2/d_s1 [2]),
    .B(\u_enc_2/_093_ ),
    .Y(\u_enc_2/_094_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_2/_245_  (.A(\u_enc_2/net528 ),
    .B(\u_enc_2/d_s1 [3]),
    .X(\u_enc_2/_095_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_246_  (.A(\u_enc_2/net492 ),
    .B(\u_enc_2/net504 ),
    .Y(\u_enc_2/_096_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_2/_247_  (.A(\u_enc_2/d_s1 [5]),
    .B(\u_enc_2/d_s1 [4]),
    .X(\u_enc_2/_097_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_248_  (.A(\u_enc_2/net469 ),
    .B(\u_enc_2/net503 ),
    .Y(\u_enc_2/_098_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_249_  (.A(\u_enc_2/d_s1 [7]),
    .B(\u_enc_2/d_s1 [6]),
    .Y(\u_enc_2/_099_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_2/_250_  (.A1(\u_enc_2/net454 ),
    .A2(\u_enc_2/net562 ),
    .B1(\u_enc_2/net506 ),
    .Y(\u_enc_2/_100_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_251_  (.A1(\u_enc_2/net454 ),
    .A2(\u_enc_2/net562 ),
    .B1(\u_enc_2/_100_ ),
    .Y(\u_enc_2/_017_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_2/_253_  (.A(\u_enc_2/qm8_s3 ),
    .Y(\u_enc_2/_102_ ));
 sky130_fd_sc_hd__nor3_4 \u_enc_2/_254_  (.A(\u_enc_2/cnt [4]),
    .B(\u_enc_2/net521 ),
    .C(\u_enc_2/net520 ),
    .Y(\u_enc_2/_103_ ));
 sky130_fd_sc_hd__nor4_4 \u_enc_2/_255_  (.A(\u_enc_2/cnt [7]),
    .B(\u_enc_2/net519 ),
    .C(\u_enc_2/cnt [5]),
    .D(\u_enc_2/cnt [1]),
    .Y(\u_enc_2/_104_ ));
 sky130_fd_sc_hd__a21o_2 \u_enc_2/_256_  (.A1(\u_enc_2/net502 ),
    .A2(\u_enc_2/net166 ),
    .B1(\u_enc_2/disp_zero_s3 ),
    .X(\u_enc_2/_105_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_257_  (.A(\u_enc_2/cnt [7]),
    .B(\u_enc_2/disp_pos_s3 ),
    .Y(\u_enc_2/_106_ ));
 sky130_fd_sc_hd__a211oi_2 \u_enc_2/_258_  (.A1(\u_enc_2/net502 ),
    .A2(\u_enc_2/net165 ),
    .B1(\u_enc_2/_106_ ),
    .C1(\u_enc_2/disp_zero_s3 ),
    .Y(\u_enc_2/_107_ ));
 sky130_fd_sc_hd__a21o_4 \u_enc_2/_259_  (.A1(\u_enc_2/_102_ ),
    .A2(\u_enc_2/_105_ ),
    .B1(\u_enc_2/net491 ),
    .X(\u_enc_2/_108_ ));
 sky130_fd_sc_hd__nand3_1 \u_enc_2/_262_  (.A(\u_enc_2/net522 ),
    .B(\u_enc_2/word_invert_s3 [9]),
    .C(\u_enc_2/net467 ),
    .Y(\u_enc_2/_111_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_263_  (.A(\u_enc_2/ctrl_s3 [0]),
    .B(\u_enc_2/net523 ),
    .Y(\u_enc_2/_112_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_2/_264_  (.A_N(\u_enc_2/net523 ),
    .B(\u_enc_2/ctrl_s3 [0]),
    .Y(\u_enc_2/_113_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_2/_265_  (.A(\u_enc_2/ctrl_s3 [1]),
    .B(\u_enc_2/net501 ),
    .Y(\u_enc_2/_114_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_2/_266_  (.A1(\u_enc_2/ctrl_s3 [1]),
    .A2(\u_enc_2/_112_ ),
    .B1(\u_enc_2/_114_ ),
    .Y(\u_enc_2/_115_ ));
 sky130_fd_sc_hd__nand3_1 \u_enc_2/_267_  (.A(\u_enc_2/net506 ),
    .B(\u_enc_2/_111_ ),
    .C(\u_enc_2/_115_ ),
    .Y(\u_enc_2/_018_ ));
 sky130_fd_sc_hd__mux2_4 \u_enc_2/_268_  (.A0(\u_enc_2/delta_keep_s3 [2]),
    .A1(\u_enc_2/delta_invert_s3 [2]),
    .S(\u_enc_2/_108_ ),
    .X(\u_enc_2/_116_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_2/_269_  (.A(\u_enc_2/delta_invert_s3 [1]),
    .Y(\u_enc_2/_117_ ));
 sky130_fd_sc_hd__a211oi_2 \u_enc_2/_270_  (.A1(\u_enc_2/_102_ ),
    .A2(\u_enc_2/_105_ ),
    .B1(\u_enc_2/net491 ),
    .C1(\u_enc_2/delta_keep_s3 [1]),
    .Y(\u_enc_2/_118_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_2/_271_  (.A(\u_enc_2/cnt [1]),
    .Y(\u_enc_2/_119_ ));
 sky130_fd_sc_hd__a211oi_2 \u_enc_2/_272_  (.A1(\u_enc_2/_117_ ),
    .A2(\u_enc_2/net468 ),
    .B1(\u_enc_2/net466 ),
    .C1(\u_enc_2/_119_ ),
    .Y(\u_enc_2/_120_ ));
 sky130_fd_sc_hd__maj3_2 \u_enc_2/_273_  (.A(\u_enc_2/net521 ),
    .B(\u_enc_2/_116_ ),
    .C(\u_enc_2/net453 ),
    .X(\u_enc_2/_121_ ));
 sky130_fd_sc_hd__mux2i_1 \u_enc_2/_274_  (.A0(\u_enc_2/delta_keep_s3 [3]),
    .A1(\u_enc_2/delta_invert_s3 [3]),
    .S(\u_enc_2/_108_ ),
    .Y(\u_enc_2/_122_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_275_  (.A(\u_enc_2/net520 ),
    .B(\u_enc_2/net452 ),
    .Y(\u_enc_2/_123_ ));
 sky130_fd_sc_hd__mux2_2 \u_enc_2/_276_  (.A0(\u_enc_2/delta_keep_s3 [6]),
    .A1(\u_enc_2/delta_invert_s3 [6]),
    .S(\u_enc_2/_108_ ),
    .X(\u_enc_2/_124_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_2/_277_  (.A(\u_enc_2/cnt [4]),
    .B(\u_enc_2/_124_ ),
    .X(\u_enc_2/_125_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_278_  (.A(\u_enc_2/net452 ),
    .B_N(\u_enc_2/net520 ),
    .Y(\u_enc_2/_126_ ));
 sky130_fd_sc_hd__a211o_1 \u_enc_2/_279_  (.A1(\u_enc_2/_121_ ),
    .A2(\u_enc_2/net446 ),
    .B1(\u_enc_2/_125_ ),
    .C1(\u_enc_2/_126_ ),
    .X(\u_enc_2/_127_ ));
 sky130_fd_sc_hd__o21ai_1 \u_enc_2/_280_  (.A1(\u_enc_2/cnt [5]),
    .A2(\u_enc_2/_127_ ),
    .B1(\u_enc_2/_124_ ),
    .Y(\u_enc_2/_128_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_2/_281_  (.A(\u_enc_2/net519 ),
    .Y(\u_enc_2/_129_ ));
 sky130_fd_sc_hd__mux2i_1 \u_enc_2/_282_  (.A0(\u_enc_2/delta_keep_s3 [6]),
    .A1(\u_enc_2/delta_invert_s3 [6]),
    .S(\u_enc_2/_108_ ),
    .Y(\u_enc_2/_130_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_2/_283_  (.A(\u_enc_2/_129_ ),
    .B(\u_enc_2/net445 ),
    .Y(\u_enc_2/_131_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_284_  (.A(\u_enc_2/cnt [5]),
    .B(\u_enc_2/net445 ),
    .Y(\u_enc_2/_132_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_2/_285_  (.A_N(\u_enc_2/cnt [4]),
    .B(\u_enc_2/net445 ),
    .Y(\u_enc_2/_133_ ));
 sky130_fd_sc_hd__a31o_1 \u_enc_2/_286_  (.A1(\u_enc_2/net288 ),
    .A2(\u_enc_2/_133_ ),
    .A3(\u_enc_2/_127_ ),
    .B1(\u_enc_2/_129_ ),
    .X(\u_enc_2/_134_ ));
 sky130_fd_sc_hd__a31oi_1 \u_enc_2/_287_  (.A1(\u_enc_2/net429 ),
    .A2(\u_enc_2/_131_ ),
    .A3(\u_enc_2/_134_ ),
    .B1(\u_enc_2/cnt [7]),
    .Y(\u_enc_2/_135_ ));
 sky130_fd_sc_hd__nand2_4 \u_enc_2/_288_  (.A(\u_enc_2/_000_ [9]),
    .B(\u_enc_2/net523 ),
    .Y(\u_enc_2/_136_ ));
 sky130_fd_sc_hd__nand4_1 \u_enc_2/_289_  (.A(\u_enc_2/cnt [7]),
    .B(\u_enc_2/net429 ),
    .C(\u_enc_2/_131_ ),
    .D(\u_enc_2/_134_ ),
    .Y(\u_enc_2/_137_ ));
 sky130_fd_sc_hd__nor3b_1 \u_enc_2/_290_  (.A(\u_enc_2/_135_ ),
    .B(\u_enc_2/_136_ ),
    .C_N(\u_enc_2/_137_ ),
    .Y(\u_enc_2/_019_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_291_  (.A(\u_enc_2/d_s1 [3]),
    .B(\u_enc_2/d_s1 [4]),
    .Y(\u_enc_2/_138_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_292_  (.A(\u_enc_2/net492 ),
    .B(\u_enc_2/_138_ ),
    .Y(\u_enc_2/_139_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_293_  (.A(\u_enc_2/d_s1 [5]),
    .B(\u_enc_2/d_s1 [6]),
    .Y(\u_enc_2/_140_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_2/_294_  (.A1(\u_enc_2/net465 ),
    .A2(\u_enc_2/net561 ),
    .B1(\u_enc_2/net506 ),
    .Y(\u_enc_2/_141_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_295_  (.A1(\u_enc_2/net465 ),
    .A2(\u_enc_2/net561 ),
    .B1(\u_enc_2/_141_ ),
    .Y(\u_enc_2/_020_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_296_  (.A(\u_enc_2/net190 ),
    .B(\u_enc_2/net454 ),
    .Y(\u_enc_2/_021_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_297_  (.A(\u_enc_2/net178 ),
    .B(\u_enc_2/net465 ),
    .Y(\u_enc_2/_022_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_2/_298_  (.A(\u_enc_2/net506 ),
    .B(\u_enc_2/net469 ),
    .X(\u_enc_2/_023_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_299_  (.A(\u_enc_2/net180 ),
    .B(\u_enc_2/net492 ),
    .Y(\u_enc_2/_024_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_300_  (.A(\u_enc_2/net528 ),
    .B(\u_enc_2/_093_ ),
    .Y(\u_enc_2/_142_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_301_  (.A(\u_enc_2/net179 ),
    .B(\u_enc_2/_142_ ),
    .Y(\u_enc_2/_025_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_302_  (.A(\u_enc_2/net176 ),
    .B_N(\u_enc_2/d_s1 [0]),
    .Y(\u_enc_2/_026_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_303_  (.A(\u_enc_2/net175 ),
    .B_N(\u_enc_2/ctrl_s1 [0]),
    .Y(\u_enc_2/_027_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_304_  (.A(\u_enc_2/net173 ),
    .B_N(\u_enc_2/net587 ),
    .Y(\u_enc_2/_028_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_305_  (.A(\u_enc_2/net174 ),
    .B_N(\u_enc_2/net585 ),
    .Y(\u_enc_2/_029_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_306_  (.A(\u_enc_2/net175 ),
    .B_N(\u_enc_2/net591 ),
    .Y(\u_enc_2/_030_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_307_  (.A(\u_enc_2/net174 ),
    .B_N(\u_enc_2/net597 ),
    .Y(\u_enc_2/_031_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_308_  (.A(\u_enc_2/net179 ),
    .B(\u_enc_2/_080_ ),
    .Y(\u_enc_2/_032_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_309_  (.A(\u_enc_2/net173 ),
    .B_N(\u_enc_2/net578 ),
    .Y(\u_enc_2/_033_ ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/_310_  (.A(\u_enc_2/net266 ),
    .X(\u_enc_2/_143_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_311_  (.A(\u_enc_2/net162 ),
    .B_N(\u_enc_2/net576 ),
    .Y(\u_enc_2/_034_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_2/_312_  (.A(\u_enc_2/qm8_s3 ),
    .B(\u_enc_2/net522 ),
    .Y(\u_enc_2/_144_ ));
 sky130_fd_sc_hd__nor2_2 \u_enc_2/_313_  (.A(\u_enc_2/net184 ),
    .B(\u_enc_2/_112_ ),
    .Y(\u_enc_2/_145_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_2/_314_  (.A(\u_enc_2/_144_ ),
    .B(\u_enc_2/_145_ ),
    .Y(\u_enc_2/_035_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_2/_315_  (.A_N(\u_enc_2/word_invert_s3 [7]),
    .B(\u_enc_2/net468 ),
    .Y(\u_enc_2/_146_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_2/_316_  (.A1(\u_enc_2/word_keep_s3 [7]),
    .A2(\u_enc_2/net467 ),
    .B1(\u_enc_2/_146_ ),
    .C1(\u_enc_2/net522 ),
    .Y(\u_enc_2/_147_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_317_  (.A1(\u_enc_2/net501 ),
    .A2(\u_enc_2/_147_ ),
    .B1(\u_enc_2/_091_ ),
    .Y(\u_enc_2/_036_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_318_  (.A(\u_enc_2/word_invert_s3 [6]),
    .B_N(\u_enc_2/net468 ),
    .Y(\u_enc_2/_148_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_2/_319_  (.A1(\u_enc_2/word_keep_s3 [6]),
    .A2(\u_enc_2/net468 ),
    .B1(\u_enc_2/net522 ),
    .Y(\u_enc_2/_149_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_2/_320_  (.A1(\u_enc_2/_148_ ),
    .A2(\u_enc_2/_149_ ),
    .B1(\u_enc_2/_145_ ),
    .Y(\u_enc_2/_037_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_2/_321_  (.A_N(\u_enc_2/word_invert_s3 [5]),
    .B(\u_enc_2/net467 ),
    .Y(\u_enc_2/_150_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_2/_322_  (.A1(\u_enc_2/word_keep_s3 [5]),
    .A2(\u_enc_2/net467 ),
    .B1(\u_enc_2/_150_ ),
    .C1(\u_enc_2/net522 ),
    .Y(\u_enc_2/_151_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_323_  (.A1(\u_enc_2/net501 ),
    .A2(\u_enc_2/_151_ ),
    .B1(\u_enc_2/net184 ),
    .Y(\u_enc_2/_038_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_324_  (.A(\u_enc_2/word_invert_s3 [4]),
    .B_N(\u_enc_2/net468 ),
    .Y(\u_enc_2/_152_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_2/_325_  (.A1(\u_enc_2/word_keep_s3 [4]),
    .A2(\u_enc_2/net468 ),
    .B1(\u_enc_2/net522 ),
    .Y(\u_enc_2/_153_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_2/_326_  (.A1(\u_enc_2/_152_ ),
    .A2(\u_enc_2/_153_ ),
    .B1(\u_enc_2/_145_ ),
    .Y(\u_enc_2/_039_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_2/_327_  (.A_N(\u_enc_2/word_invert_s3 [3]),
    .B(\u_enc_2/net467 ),
    .Y(\u_enc_2/_154_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_2/_328_  (.A1(\u_enc_2/word_keep_s3 [3]),
    .A2(\u_enc_2/net467 ),
    .B1(\u_enc_2/_154_ ),
    .C1(\u_enc_2/net522 ),
    .Y(\u_enc_2/_155_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_329_  (.A1(\u_enc_2/net501 ),
    .A2(\u_enc_2/_155_ ),
    .B1(\u_enc_2/net185 ),
    .Y(\u_enc_2/_040_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_330_  (.A(\u_enc_2/word_invert_s3 [2]),
    .B_N(\u_enc_2/net468 ),
    .Y(\u_enc_2/_156_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_2/_331_  (.A1(\u_enc_2/word_keep_s3 [2]),
    .A2(\u_enc_2/net468 ),
    .B1(\u_enc_2/net522 ),
    .Y(\u_enc_2/_157_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_2/_332_  (.A1(\u_enc_2/_156_ ),
    .A2(\u_enc_2/_157_ ),
    .B1(\u_enc_2/_145_ ),
    .Y(\u_enc_2/_041_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_2/_333_  (.A_N(\u_enc_2/word_invert_s3 [1]),
    .B(\u_enc_2/net467 ),
    .Y(\u_enc_2/_158_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_2/_334_  (.A1(\u_enc_2/word_keep_s3 [1]),
    .A2(\u_enc_2/net467 ),
    .B1(\u_enc_2/_158_ ),
    .C1(\u_enc_2/net522 ),
    .Y(\u_enc_2/_159_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_335_  (.A1(\u_enc_2/net501 ),
    .A2(\u_enc_2/_159_ ),
    .B1(\u_enc_2/net185 ),
    .Y(\u_enc_2/_042_ ));
 sky130_fd_sc_hd__nand2b_1 \u_enc_2/_336_  (.A_N(\u_enc_2/word_invert_s3 [0]),
    .B(\u_enc_2/net467 ),
    .Y(\u_enc_2/_160_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_2/_337_  (.A1(\u_enc_2/word_keep_s3 [0]),
    .A2(\u_enc_2/net467 ),
    .B1(\u_enc_2/_160_ ),
    .C1(\u_enc_2/net522 ),
    .Y(\u_enc_2/_161_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_338_  (.A1(\u_enc_2/net501 ),
    .A2(\u_enc_2/_161_ ),
    .B1(\u_enc_2/_074_ ),
    .Y(\u_enc_2/_043_ ));
 sky130_fd_sc_hd__a32oi_1 \u_enc_2/_339_  (.A1(\u_enc_2/net288 ),
    .A2(\u_enc_2/_133_ ),
    .A3(\u_enc_2/_127_ ),
    .B1(\u_enc_2/_124_ ),
    .B2(\u_enc_2/cnt [5]),
    .Y(\u_enc_2/_162_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_2/_340_  (.A(\u_enc_2/net519 ),
    .B(\u_enc_2/_124_ ),
    .Y(\u_enc_2/_163_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_2/_341_  (.A(\u_enc_2/_131_ ),
    .B(\u_enc_2/_163_ ),
    .Y(\u_enc_2/_164_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_342_  (.A(\u_enc_2/net428 ),
    .B(\u_enc_2/_164_ ),
    .Y(\u_enc_2/_165_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_343_  (.A(\u_enc_2/_136_ ),
    .B(\u_enc_2/_165_ ),
    .Y(\u_enc_2/_044_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_344_  (.A1(\u_enc_2/_133_ ),
    .A2(\u_enc_2/_127_ ),
    .B1(\u_enc_2/net288 ),
    .Y(\u_enc_2/_166_ ));
 sky130_fd_sc_hd__a311oi_1 \u_enc_2/_345_  (.A1(\u_enc_2/net288 ),
    .A2(\u_enc_2/_133_ ),
    .A3(\u_enc_2/_127_ ),
    .B1(\u_enc_2/_136_ ),
    .C1(\u_enc_2/_166_ ),
    .Y(\u_enc_2/_045_ ));
 sky130_fd_sc_hd__a21o_2 \u_enc_2/_346_  (.A1(\u_enc_2/_121_ ),
    .A2(\u_enc_2/net446 ),
    .B1(\u_enc_2/_126_ ),
    .X(\u_enc_2/_167_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_347_  (.A(\u_enc_2/_125_ ),
    .B_N(\u_enc_2/_133_ ),
    .Y(\u_enc_2/_168_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_348_  (.A(\u_enc_2/_167_ ),
    .B(\u_enc_2/_168_ ),
    .Y(\u_enc_2/_169_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_349_  (.A(\u_enc_2/_136_ ),
    .B(\u_enc_2/_169_ ),
    .Y(\u_enc_2/_046_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_350_  (.A1(\u_enc_2/_121_ ),
    .A2(\u_enc_2/net446 ),
    .B1(\u_enc_2/_136_ ),
    .Y(\u_enc_2/_170_ ));
 sky130_fd_sc_hd__o21a_1 \u_enc_2/_351_  (.A1(\u_enc_2/_121_ ),
    .A2(\u_enc_2/net446 ),
    .B1(\u_enc_2/_170_ ),
    .X(\u_enc_2/_047_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_2/_352_  (.A(\u_enc_2/net521 ),
    .B(\u_enc_2/_116_ ),
    .X(\u_enc_2/_171_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_353_  (.A1(\u_enc_2/net453 ),
    .A2(\u_enc_2/_171_ ),
    .B1(\u_enc_2/_136_ ),
    .Y(\u_enc_2/_172_ ));
 sky130_fd_sc_hd__o21a_1 \u_enc_2/_354_  (.A1(\u_enc_2/net453 ),
    .A2(\u_enc_2/_171_ ),
    .B1(\u_enc_2/_172_ ),
    .X(\u_enc_2/_048_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_355_  (.A1(\u_enc_2/_117_ ),
    .A2(\u_enc_2/net468 ),
    .B1(\u_enc_2/net466 ),
    .Y(\u_enc_2/_173_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_356_  (.A(\u_enc_2/cnt [1]),
    .B(\u_enc_2/_173_ ),
    .Y(\u_enc_2/_174_ ));
 sky130_fd_sc_hd__nor3_1 \u_enc_2/_357_  (.A(\u_enc_2/net453 ),
    .B(\u_enc_2/_136_ ),
    .C(\u_enc_2/_174_ ),
    .Y(\u_enc_2/_049_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_358_  (.A(\u_enc_2/net159 ),
    .B_N(\u_enc_2/net579 ),
    .Y(\u_enc_2/_050_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_359_  (.A(\u_enc_2/net160 ),
    .B_N(\u_enc_2/net525 ),
    .Y(\u_enc_2/_051_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_360_  (.A(\u_enc_2/net161 ),
    .B_N(\u_enc_2/net526 ),
    .Y(\u_enc_2/_052_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_361_  (.A(\u_enc_2/net159 ),
    .B_N(\u_enc_2/net581 ),
    .Y(\u_enc_2/_053_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_362_  (.A(\u_enc_2/net161 ),
    .B_N(\u_enc_2/qm_s2 [5]),
    .Y(\u_enc_2/_054_ ));
 sky130_fd_sc_hd__inv_1 \u_enc_2/_363_  (.A(\u_enc_2/qm_s2 [2]),
    .Y(\u_enc_2/_175_ ));
 sky130_fd_sc_hd__xor3_1 \u_enc_2/_364_  (.A(\u_enc_2/net527 ),
    .B(\u_enc_2/qm_s2 [1]),
    .C(\u_enc_2/qm_s2 [3]),
    .X(\u_enc_2/_176_ ));
 sky130_fd_sc_hd__xor3_1 \u_enc_2/_365_  (.A(\u_enc_2/qm_s2 [5]),
    .B(\u_enc_2/net526 ),
    .C(\u_enc_2/_176_ ),
    .X(\u_enc_2/_177_ ));
 sky130_fd_sc_hd__xnor3_1 \u_enc_2/_366_  (.A(\u_enc_2/qm_s2 [4]),
    .B(\u_enc_2/net525 ),
    .C(\u_enc_2/_177_ ),
    .X(\u_enc_2/_178_ ));
 sky130_fd_sc_hd__or2_0 \u_enc_2/_367_  (.A(\u_enc_2/_175_ ),
    .B(\u_enc_2/_178_ ),
    .X(\u_enc_2/_179_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_2/_369_  (.A(\u_enc_2/qm_s2 [4]),
    .B(\u_enc_2/net525 ),
    .C(\u_enc_2/_177_ ),
    .X(\u_enc_2/_181_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_2/_370_  (.A(\u_enc_2/net527 ),
    .B(\u_enc_2/qm_s2 [1]),
    .C(\u_enc_2/qm_s2 [3]),
    .X(\u_enc_2/_182_ ));
 sky130_fd_sc_hd__maj3_1 \u_enc_2/_371_  (.A(\u_enc_2/qm_s2 [5]),
    .B(\u_enc_2/net526 ),
    .C(\u_enc_2/_176_ ),
    .X(\u_enc_2/_183_ ));
 sky130_fd_sc_hd__xor2_2 \u_enc_2/_372_  (.A(\u_enc_2/net500 ),
    .B(\u_enc_2/_183_ ),
    .X(\u_enc_2/_184_ ));
 sky130_fd_sc_hd__xnor2_4 \u_enc_2/_373_  (.A(\u_enc_2/net464 ),
    .B(\u_enc_2/net463 ),
    .Y(\u_enc_2/_185_ ));
 sky130_fd_sc_hd__xor2_2 \u_enc_2/_374_  (.A(\u_enc_2/net451 ),
    .B(\u_enc_2/net558 ),
    .X(\u_enc_2/_186_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_2/_375_  (.A(\u_enc_2/_175_ ),
    .B(\u_enc_2/_178_ ),
    .Y(\u_enc_2/_187_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_2/_376_  (.A(\u_enc_2/net451 ),
    .B(\u_enc_2/_187_ ),
    .Y(\u_enc_2/_188_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_377_  (.A(\u_enc_2/net524 ),
    .B(\u_enc_2/_188_ ),
    .Y(\u_enc_2/_189_ ));
 sky130_fd_sc_hd__nor2_2 \u_enc_2/_378_  (.A(\u_enc_2/net439 ),
    .B(\u_enc_2/_189_ ),
    .Y(\u_enc_2/_190_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_2/_379_  (.A(\u_enc_2/net500 ),
    .B(\u_enc_2/_183_ ),
    .Y(\u_enc_2/_191_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_2/_380_  (.A(\u_enc_2/net464 ),
    .B(\u_enc_2/net463 ),
    .Y(\u_enc_2/_192_ ));
 sky130_fd_sc_hd__o211ai_1 \u_enc_2/_381_  (.A1(\u_enc_2/net451 ),
    .A2(\u_enc_2/_185_ ),
    .B1(\u_enc_2/_192_ ),
    .C1(\u_enc_2/_191_ ),
    .Y(\u_enc_2/_193_ ));
 sky130_fd_sc_hd__o31a_2 \u_enc_2/_382_  (.A1(\u_enc_2/net451 ),
    .A2(\u_enc_2/_191_ ),
    .A3(\u_enc_2/net558 ),
    .B1(\u_enc_2/net15 ),
    .X(\u_enc_2/_194_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_2/_383_  (.A(\u_enc_2/net506 ),
    .B(\u_enc_2/net14 ),
    .Y(\u_enc_2/_195_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_384_  (.A1(\u_enc_2/net423 ),
    .A2(\u_enc_2/_194_ ),
    .B1(\u_enc_2/_195_ ),
    .Y(\u_enc_2/_055_ ));
 sky130_fd_sc_hd__o21ai_0 \u_enc_2/_385_  (.A1(\u_enc_2/net423 ),
    .A2(\u_enc_2/_194_ ),
    .B1(\u_enc_2/net506 ),
    .Y(\u_enc_2/_196_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_386_  (.A1(\u_enc_2/net423 ),
    .A2(\u_enc_2/_194_ ),
    .B1(\u_enc_2/_196_ ),
    .Y(\u_enc_2/_056_ ));
 sky130_fd_sc_hd__nor3_1 \u_enc_2/_387_  (.A(\u_enc_2/net524 ),
    .B(\u_enc_2/net558 ),
    .C(\u_enc_2/_188_ ),
    .Y(\u_enc_2/_197_ ));
 sky130_fd_sc_hd__nor3_1 \u_enc_2/_388_  (.A(\u_enc_2/net186 ),
    .B(\u_enc_2/_190_ ),
    .C(\u_enc_2/_197_ ),
    .Y(\u_enc_2/_057_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_2/_389_  (.A(\u_enc_2/net524 ),
    .B(\u_enc_2/_188_ ),
    .X(\u_enc_2/_198_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_390_  (.A(\u_enc_2/net177 ),
    .B(\u_enc_2/net427 ),
    .Y(\u_enc_2/_058_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_391_  (.A1(\u_enc_2/net451 ),
    .A2(\u_enc_2/_187_ ),
    .B1(\u_enc_2/net524 ),
    .Y(\u_enc_2/_199_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_392_  (.A(\u_enc_2/net439 ),
    .B_N(\u_enc_2/net438 ),
    .Y(\u_enc_2/_200_ ));
 sky130_fd_sc_hd__nand2_1 \u_enc_2/_393_  (.A(\u_enc_2/_194_ ),
    .B(\u_enc_2/net426 ),
    .Y(\u_enc_2/_201_ ));
 sky130_fd_sc_hd__a21oi_1 \u_enc_2/_394_  (.A1(\u_enc_2/net13 ),
    .A2(\u_enc_2/_201_ ),
    .B1(\u_enc_2/net186 ),
    .Y(\u_enc_2/_059_ ));
 sky130_fd_sc_hd__xor2_1 \u_enc_2/_395_  (.A(\u_enc_2/_194_ ),
    .B(\u_enc_2/net426 ),
    .X(\u_enc_2/_202_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_396_  (.A(\u_enc_2/net177 ),
    .B(\u_enc_2/_202_ ),
    .Y(\u_enc_2/_060_ ));
 sky130_fd_sc_hd__xnor2_1 \u_enc_2/_397_  (.A(\u_enc_2/net439 ),
    .B(\u_enc_2/net438 ),
    .Y(\u_enc_2/_203_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_398_  (.A(\u_enc_2/net177 ),
    .B(\u_enc_2/_203_ ),
    .Y(\u_enc_2/_061_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_2/_399_  (.A(\u_enc_2/net506 ),
    .B(\u_enc_2/net427 ),
    .X(\u_enc_2/_062_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_400_  (.A(\u_enc_2/net160 ),
    .B_N(\u_enc_2/qm_s2 [4]),
    .Y(\u_enc_2/_063_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_401_  (.A(\u_enc_2/net161 ),
    .B_N(\u_enc_2/qm_s2 [3]),
    .Y(\u_enc_2/_064_ ));
 sky130_fd_sc_hd__and3b_1 \u_enc_2/_402_  (.A_N(\u_enc_2/net439 ),
    .B(\u_enc_2/_188_ ),
    .C(\u_enc_2/_194_ ),
    .X(\u_enc_2/_204_ ));
 sky130_fd_sc_hd__and2_1 \u_enc_2/_403_  (.A(\u_enc_2/net506 ),
    .B(\u_enc_2/_204_ ),
    .X(\u_enc_2/_065_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_404_  (.A(\u_enc_2/_195_ ),
    .B(\u_enc_2/_204_ ),
    .Y(\u_enc_2/_066_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_405_  (.A(\u_enc_2/net160 ),
    .B_N(\u_enc_2/net524 ),
    .Y(\u_enc_2/_067_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_406_  (.A(\u_enc_2/net162 ),
    .B_N(\u_enc_2/de_s2 ),
    .Y(\u_enc_2/_068_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_407_  (.A(\u_enc_2/_072_ ),
    .B_N(\u_enc_2/ctrl_s2 [1]),
    .Y(\u_enc_2/_069_ ));
 sky130_fd_sc_hd__nor2_1 \u_enc_2/_408_  (.A(\u_enc_2/net178 ),
    .B(\u_enc_2/_175_ ),
    .Y(\u_enc_2/_070_ ));
 sky130_fd_sc_hd__nor2b_1 \u_enc_2/_409_  (.A(\u_enc_2/net265 ),
    .B_N(\u_enc_2/qm_s2 [1]),
    .Y(\u_enc_2/_071_ ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_410_  (.CLK(clknet_leaf_10_clk_pix_regs),
    .D(\u_enc_2/_062_ ),
    .Q(\u_enc_2/delta_keep_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_411_  (.CLK(clknet_leaf_9_clk_pix_regs),
    .D(\u_enc_2/_061_ ),
    .Q(\u_enc_2/delta_keep_s3 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_412_  (.CLK(clknet_leaf_9_clk_pix_regs),
    .D(\u_enc_2/_060_ ),
    .Q(\u_enc_2/delta_keep_s3 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_413_  (.CLK(clknet_leaf_9_clk_pix_regs),
    .D(\u_enc_2/_059_ ),
    .Q(\u_enc_2/delta_keep_s3 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_414_  (.CLK(clknet_leaf_10_clk_pix_regs),
    .D(\u_enc_2/_058_ ),
    .Q(\u_enc_2/delta_invert_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_415_  (.CLK(clknet_leaf_9_clk_pix_regs),
    .D(\u_enc_2/_057_ ),
    .Q(\u_enc_2/delta_invert_s3 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_416_  (.CLK(clknet_leaf_9_clk_pix_regs),
    .D(\u_enc_2/_056_ ),
    .Q(\u_enc_2/delta_invert_s3 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_417_  (.CLK(clknet_leaf_9_clk_pix_regs),
    .D(\u_enc_2/_055_ ),
    .Q(\u_enc_2/delta_invert_s3 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_418_  (.CLK(clknet_leaf_4_clk_pix_regs),
    .D(\u_enc_2/_006_ ),
    .Q(\u_enc_2/de_s1 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_419_  (.CLK(clknet_leaf_5_clk_pix_regs),
    .D(\u_enc_2/_005_ ),
    .Q(\u_enc_2/use_xnor_s1 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_420_  (.CLK(clknet_leaf_4_clk_pix_regs),
    .D(\u_enc_2/_034_ ),
    .Q(\u_enc_2/d_s1 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_421_  (.CLK(clknet_leaf_4_clk_pix_regs),
    .D(\u_enc_2/_033_ ),
    .Q(\u_enc_2/d_s1 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_422_  (.CLK(clknet_leaf_4_clk_pix_regs),
    .D(\u_enc_2/_032_ ),
    .Q(\u_enc_2/d_s1 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_423_  (.CLK(clknet_leaf_6_clk_pix_regs),
    .D(\u_enc_2/_031_ ),
    .Q(\u_enc_2/d_s1 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_424_  (.CLK(clknet_leaf_6_clk_pix_regs),
    .D(\u_enc_2/_030_ ),
    .Q(\u_enc_2/d_s1 [4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_425_  (.CLK(clknet_leaf_6_clk_pix_regs),
    .D(\u_enc_2/_029_ ),
    .Q(\u_enc_2/d_s1 [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_426_  (.CLK(clknet_leaf_3_clk_pix_regs),
    .D(\u_enc_2/_028_ ),
    .Q(\u_enc_2/d_s1 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_427_  (.CLK(clknet_leaf_3_clk_pix_regs),
    .D(\u_enc_2/_004_ ),
    .Q(\u_enc_2/d_s1 [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_428_  (.CLK(clknet_leaf_18_clk_pix_regs),
    .D(\u_enc_2/_027_ ),
    .Q(\u_enc_2/ctrl_s2 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_429_  (.CLK(clknet_leaf_12_clk_pix_regs),
    .D(\u_enc_2/_003_ ),
    .Q(\u_enc_2/ctrl_s2 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_430_  (.CLK(clknet_leaf_4_clk_pix_regs),
    .D(\u_enc_2/_002_ ),
    .Q(\u_enc_2/de_s2 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_431_  (.CLK(clknet_leaf_4_clk_pix_regs),
    .D(\u_enc_2/_026_ ),
    .Q(\u_enc_2/qm_s2 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_432_  (.CLK(clknet_leaf_5_clk_pix_regs),
    .D(\u_enc_2/_025_ ),
    .Q(\u_enc_2/qm_s2 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_433_  (.CLK(clknet_leaf_11_clk_pix_regs),
    .D(\u_enc_2/_024_ ),
    .Q(\u_enc_2/qm_s2 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_434_  (.CLK(clknet_leaf_5_clk_pix_regs),
    .D(\u_enc_2/_023_ ),
    .Q(\u_enc_2/qm_s2 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_435_  (.CLK(clknet_leaf_5_clk_pix_regs),
    .D(\u_enc_2/_022_ ),
    .Q(\u_enc_2/qm_s2 [4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_436_  (.CLK(clknet_leaf_5_clk_pix_regs),
    .D(\u_enc_2/_021_ ),
    .Q(\u_enc_2/qm_s2 [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_437_  (.CLK(clknet_leaf_11_clk_pix_regs),
    .D(\u_enc_2/_020_ ),
    .Q(\u_enc_2/qm_s2 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_438_  (.CLK(clknet_leaf_5_clk_pix_regs),
    .D(\u_enc_2/_017_ ),
    .Q(\u_enc_2/qm_s2 [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_439_  (.CLK(clknet_leaf_8_clk_pix_regs),
    .D(\u_enc_2/_001_ ),
    .Q(\u_enc_2/qm_s2 [8]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_440_  (.CLK(clknet_leaf_18_clk_pix_regs),
    .D(\u_enc_2/_016_ ),
    .Q(\u_enc_2/ctrl_s3 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_441_  (.CLK(clknet_leaf_18_clk_pix_regs),
    .D(\u_enc_2/_069_ ),
    .Q(\u_enc_2/ctrl_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_442_  (.CLK(clknet_leaf_18_clk_pix_regs),
    .D(\u_enc_2/_068_ ),
    .Q(\u_enc_2/de_s3 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_443_  (.CLK(clknet_leaf_10_clk_pix_regs),
    .D(\u_enc_2/_067_ ),
    .Q(\u_enc_2/qm8_s3 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_444_  (.CLK(clknet_leaf_9_clk_pix_regs),
    .D(\u_enc_2/_066_ ),
    .Q(\u_enc_2/disp_pos_s3 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_445_  (.CLK(clknet_leaf_9_clk_pix_regs),
    .D(\u_enc_2/_065_ ),
    .Q(\u_enc_2/disp_zero_s3 ));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_446_  (.CLK(clknet_leaf_12_clk_pix_regs),
    .D(\u_enc_2/net506 ),
    .Q(\u_enc_2/word_invert_s3 [9]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_447_  (.CLK(clknet_leaf_4_clk_pix_regs),
    .D(\u_enc_2/_015_ ),
    .Q(\u_enc_2/word_invert_s3 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_448_  (.CLK(clknet_leaf_11_clk_pix_regs),
    .D(\u_enc_2/_014_ ),
    .Q(\u_enc_2/word_invert_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_449_  (.CLK(clknet_leaf_13_clk_pix_regs),
    .D(\u_enc_2/_013_ ),
    .Q(\u_enc_2/word_invert_s3 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_450_  (.CLK(clknet_leaf_11_clk_pix_regs),
    .D(\u_enc_2/_012_ ),
    .Q(\u_enc_2/word_invert_s3 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_451_  (.CLK(clknet_leaf_10_clk_pix_regs),
    .D(\u_enc_2/_011_ ),
    .Q(\u_enc_2/word_invert_s3 [4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_452_  (.CLK(clknet_leaf_11_clk_pix_regs),
    .D(\u_enc_2/_010_ ),
    .Q(\u_enc_2/word_invert_s3 [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_453_  (.CLK(clknet_leaf_13_clk_pix_regs),
    .D(\u_enc_2/_009_ ),
    .Q(\u_enc_2/word_invert_s3 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_454_  (.CLK(clknet_leaf_11_clk_pix_regs),
    .D(\u_enc_2/_008_ ),
    .Q(\u_enc_2/word_invert_s3 [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_455_  (.CLK(clknet_leaf_12_clk_pix_regs),
    .D(\u_enc_2/_007_ ),
    .Q(\u_enc_2/word_keep_s3 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_456_  (.CLK(clknet_leaf_12_clk_pix_regs),
    .D(\u_enc_2/_071_ ),
    .Q(\u_enc_2/word_keep_s3 [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_457_  (.CLK(clknet_leaf_10_clk_pix_regs),
    .D(\u_enc_2/_070_ ),
    .Q(\u_enc_2/word_keep_s3 [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_458_  (.CLK(clknet_leaf_11_clk_pix_regs),
    .D(\u_enc_2/_064_ ),
    .Q(\u_enc_2/word_keep_s3 [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_459_  (.CLK(clknet_leaf_10_clk_pix_regs),
    .D(\u_enc_2/_063_ ),
    .Q(\u_enc_2/word_keep_s3 [4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_460_  (.CLK(clknet_leaf_11_clk_pix_regs),
    .D(\u_enc_2/_054_ ),
    .Q(\u_enc_2/word_keep_s3 [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_461_  (.CLK(clknet_leaf_10_clk_pix_regs),
    .D(\u_enc_2/_052_ ),
    .Q(\u_enc_2/word_keep_s3 [6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_462_  (.CLK(clknet_leaf_10_clk_pix_regs),
    .D(\u_enc_2/_051_ ),
    .Q(\u_enc_2/word_keep_s3 [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_463_  (.CLK(clknet_leaf_14_clk_pix_regs),
    .D(\u_enc_2/_049_ ),
    .Q(\u_enc_2/cnt [1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_464_  (.CLK(clknet_leaf_13_clk_pix_regs),
    .D(\u_enc_2/_048_ ),
    .Q(\u_enc_2/cnt [2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_465_  (.CLK(clknet_leaf_14_clk_pix_regs),
    .D(\u_enc_2/_047_ ),
    .Q(\u_enc_2/cnt [3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_466_  (.CLK(clknet_leaf_14_clk_pix_regs),
    .D(\u_enc_2/_046_ ),
    .Q(\u_enc_2/cnt [4]));
 sky130_fd_sc_hd__dfxtp_2 \u_enc_2/_467_  (.CLK(clknet_leaf_14_clk_pix_regs),
    .D(\u_enc_2/net1 ),
    .Q(\u_enc_2/cnt [5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_468_  (.CLK(clknet_leaf_15_clk_pix_regs),
    .D(\u_enc_2/_044_ ),
    .Q(\u_enc_2/cnt [6]));
 sky130_fd_sc_hd__dfxtp_2 \u_enc_2/_469_  (.CLK(clknet_leaf_14_clk_pix_regs),
    .D(\u_enc_2/_019_ ),
    .Q(\u_enc_2/cnt [7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_470_  (.CLK(clknet_leaf_18_clk_pix_regs),
    .D(\u_enc_2/_043_ ),
    .Q(char_2[0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_471_  (.CLK(clknet_leaf_18_clk_pix_regs),
    .D(\u_enc_2/_042_ ),
    .Q(char_2[1]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_472_  (.CLK(clknet_leaf_13_clk_pix_regs),
    .D(\u_enc_2/_041_ ),
    .Q(char_2[2]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_473_  (.CLK(clknet_leaf_17_clk_pix_regs),
    .D(\u_enc_2/_040_ ),
    .Q(char_2[3]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_474_  (.CLK(clknet_leaf_14_clk_pix_regs),
    .D(\u_enc_2/_039_ ),
    .Q(char_2[4]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_475_  (.CLK(clknet_leaf_13_clk_pix_regs),
    .D(\u_enc_2/_038_ ),
    .Q(char_2[5]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_476_  (.CLK(clknet_leaf_13_clk_pix_regs),
    .D(\u_enc_2/_037_ ),
    .Q(char_2[6]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_477_  (.CLK(clknet_leaf_12_clk_pix_regs),
    .D(\u_enc_2/_036_ ),
    .Q(char_2[7]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_478_  (.CLK(clknet_leaf_13_clk_pix_regs),
    .D(\u_enc_2/_035_ ),
    .Q(char_2[8]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_479_  (.CLK(clknet_leaf_12_clk_pix_regs),
    .D(\u_enc_2/_018_ ),
    .Q(char_2[9]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_480_  (.CLK(clknet_leaf_25_clk_pix_regs),
    .D(\u_enc_2/_050_ ),
    .Q(\u_enc_2/ctrl_s1 [0]));
 sky130_fd_sc_hd__dfxtp_1 \u_enc_2/_481_  (.CLK(clknet_leaf_25_clk_pix_regs),
    .D(\u_enc_2/_053_ ),
    .Q(\u_enc_2/ctrl_s1 [1]));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_2/hold572  (.A(de_2),
    .X(\u_enc_2/net572 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_2/hold576  (.A(data_2[0]),
    .X(\u_enc_2/net576 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_2/hold578  (.A(data_2[1]),
    .X(\u_enc_2/net578 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_2/hold579  (.A(ctrl_2[0]),
    .X(\u_enc_2/net579 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_2/hold581  (.A(ctrl_2[1]),
    .X(\u_enc_2/net581 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_2/hold585  (.A(data_2[5]),
    .X(\u_enc_2/net585 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_2/hold587  (.A(data_2[6]),
    .X(\u_enc_2/net587 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_2/hold591  (.A(data_2[4]),
    .X(\u_enc_2/net591 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_2/hold592  (.A(data_2[2]),
    .X(\u_enc_2/net592 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_2/hold597  (.A(data_2[3]),
    .X(\u_enc_2/net597 ));
 sky130_fd_sc_hd__dlygate4sd3_1 \u_enc_2/hold602  (.A(data_2[7]),
    .X(\u_enc_2/net602 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew159  (.A(\u_enc_2/net162 ),
    .X(\u_enc_2/net159 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew160  (.A(\u_enc_2/net161 ),
    .X(\u_enc_2/net160 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew162  (.A(\u_enc_2/_143_ ),
    .X(\u_enc_2/net162 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew173  (.A(\u_enc_2/net174 ),
    .X(\u_enc_2/net173 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew174  (.A(\u_enc_2/net175 ),
    .X(\u_enc_2/net174 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew175  (.A(\u_enc_2/net176 ),
    .X(\u_enc_2/net175 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew176  (.A(\u_enc_2/_092_ ),
    .X(\u_enc_2/net176 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew177  (.A(\u_enc_2/net178 ),
    .X(\u_enc_2/net177 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew178  (.A(\u_enc_2/net180 ),
    .X(\u_enc_2/net178 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew180  (.A(\u_enc_2/_091_ ),
    .X(\u_enc_2/net180 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew184  (.A(\u_enc_2/net185 ),
    .X(\u_enc_2/net184 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew185  (.A(\u_enc_2/_074_ ),
    .X(\u_enc_2/net185 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew187  (.A(\u_enc_2/net188 ),
    .X(\u_enc_2/net187 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew188  (.A(\u_enc_2/net189 ),
    .X(\u_enc_2/net188 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew189  (.A(\u_enc_2/_073_ ),
    .X(\u_enc_2/net189 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew190  (.A(\u_enc_2/_073_ ),
    .X(\u_enc_2/net190 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew265  (.A(\u_enc_2/net266 ),
    .X(\u_enc_2/net265 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/load_slew266  (.A(\u_enc_2/_072_ ),
    .X(\u_enc_2/net266 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/max_cap13  (.A(\u_enc_2/net14 ),
    .X(\u_enc_2/net13 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/max_cap15  (.A(\u_enc_2/net16 ),
    .X(\u_enc_2/net15 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/max_cap166  (.A(\u_enc_2/net167 ),
    .X(\u_enc_2/net166 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/max_cap186  (.A(\u_enc_2/net412 ),
    .X(\u_enc_2/net186 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/max_cap412  (.A(\u_enc_2/_074_ ),
    .X(\u_enc_2/net412 ));
 sky130_fd_sc_hd__clkbuf_2 \u_enc_2/max_cap558  (.A(\u_enc_2/_185_ ),
    .X(\u_enc_2/net558 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place288  (.A(\u_enc_2/_132_ ),
    .X(\u_enc_2/net288 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place423  (.A(\u_enc_2/_190_ ),
    .X(\u_enc_2/net423 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place426  (.A(\u_enc_2/_200_ ),
    .X(\u_enc_2/net426 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place427  (.A(\u_enc_2/_198_ ),
    .X(\u_enc_2/net427 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place428  (.A(\u_enc_2/_162_ ),
    .X(\u_enc_2/net428 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place429  (.A(\u_enc_2/_128_ ),
    .X(\u_enc_2/net429 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place438  (.A(\u_enc_2/_199_ ),
    .X(\u_enc_2/net438 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place439  (.A(\u_enc_2/_186_ ),
    .X(\u_enc_2/net439 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place445  (.A(\u_enc_2/_130_ ),
    .X(\u_enc_2/net445 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place446  (.A(\u_enc_2/_123_ ),
    .X(\u_enc_2/net446 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place451  (.A(\u_enc_2/_179_ ),
    .X(\u_enc_2/net451 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place452  (.A(\u_enc_2/_122_ ),
    .X(\u_enc_2/net452 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place453  (.A(\u_enc_2/_120_ ),
    .X(\u_enc_2/net453 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place454  (.A(\u_enc_2/_098_ ),
    .X(\u_enc_2/net454 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place463  (.A(\u_enc_2/_184_ ),
    .X(\u_enc_2/net463 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place464  (.A(\u_enc_2/_181_ ),
    .X(\u_enc_2/net464 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place465  (.A(\u_enc_2/_139_ ),
    .X(\u_enc_2/net465 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place466  (.A(\u_enc_2/_118_ ),
    .X(\u_enc_2/net466 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place467  (.A(\u_enc_2/net468 ),
    .X(\u_enc_2/net467 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place468  (.A(\u_enc_2/_108_ ),
    .X(\u_enc_2/net468 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place469  (.A(\u_enc_2/_096_ ),
    .X(\u_enc_2/net469 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place470  (.A(\u_enc_2/_083_ ),
    .X(\u_enc_2/net470 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place491  (.A(\u_enc_2/_107_ ),
    .X(\u_enc_2/net491 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place492  (.A(\u_enc_2/_094_ ),
    .X(\u_enc_2/net492 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place493  (.A(\u_enc_2/_082_ ),
    .X(\u_enc_2/net493 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place500  (.A(\u_enc_2/_182_ ),
    .X(\u_enc_2/net500 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place501  (.A(\u_enc_2/_113_ ),
    .X(\u_enc_2/net501 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place502  (.A(\u_enc_2/_103_ ),
    .X(\u_enc_2/net502 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place503  (.A(\u_enc_2/_097_ ),
    .X(\u_enc_2/net503 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place504  (.A(\u_enc_2/_095_ ),
    .X(\u_enc_2/net504 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place505  (.A(\u_enc_2/_077_ ),
    .X(\u_enc_2/net505 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place506  (.A(\u_enc_2/_000_ [9]),
    .X(\u_enc_2/net506 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place519  (.A(\u_enc_2/cnt [6]),
    .X(\u_enc_2/net519 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place520  (.A(\u_enc_2/cnt [3]),
    .X(\u_enc_2/net520 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place521  (.A(\u_enc_2/cnt [2]),
    .X(\u_enc_2/net521 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place522  (.A(\u_enc_2/net523 ),
    .X(\u_enc_2/net522 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place523  (.A(\u_enc_2/de_s3 ),
    .X(\u_enc_2/net523 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place524  (.A(\u_enc_2/qm_s2 [8]),
    .X(\u_enc_2/net524 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place525  (.A(\u_enc_2/qm_s2 [7]),
    .X(\u_enc_2/net525 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place526  (.A(\u_enc_2/qm_s2 [6]),
    .X(\u_enc_2/net526 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place527  (.A(\u_enc_2/qm_s2 [0]),
    .X(\u_enc_2/net527 ));
 sky130_fd_sc_hd__buf_4 \u_enc_2/place528  (.A(\u_enc_2/use_xnor_s1 ),
    .X(\u_enc_2/net528 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/wire1  (.A(\u_enc_2/net2 ),
    .X(\u_enc_2/net1 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/wire14  (.A(\u_enc_2/net16 ),
    .X(\u_enc_2/net14 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/wire16  (.A(\u_enc_2/_193_ ),
    .X(\u_enc_2/net16 ));
 sky130_fd_sc_hd__clkdlybuf4s18_1 \u_enc_2/wire161  (.A(\u_enc_2/_143_ ),
    .X(\u_enc_2/net161 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/wire165  (.A(\u_enc_2/net167 ),
    .X(\u_enc_2/net165 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/wire167  (.A(\u_enc_2/_104_ ),
    .X(\u_enc_2/net167 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/wire179  (.A(\u_enc_2/net180 ),
    .X(\u_enc_2/net179 ));
 sky130_fd_sc_hd__buf_1 \u_enc_2/wire183  (.A(\u_enc_2/net412 ),
    .X(\u_enc_2/net183 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/wire2  (.A(\u_enc_2/net3 ),
    .X(\u_enc_2/net2 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/wire3  (.A(\u_enc_2/net400 ),
    .X(\u_enc_2/net3 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/wire400  (.A(\u_enc_2/net401 ),
    .X(\u_enc_2/net400 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/wire401  (.A(\u_enc_2/net552 ),
    .X(\u_enc_2/net401 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/wire552  (.A(\u_enc_2/net553 ),
    .X(\u_enc_2/net552 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/wire553  (.A(\u_enc_2/_045_ ),
    .X(\u_enc_2/net553 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/wire561  (.A(\u_enc_2/_140_ ),
    .X(\u_enc_2/net561 ));
 sky130_fd_sc_hd__clkbuf_1 \u_enc_2/wire562  (.A(\u_enc_2/_099_ ),
    .X(\u_enc_2/net562 ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_21_  (.A(\u_ser_0/div_fb_q ),
    .Y(\u_ser_0/_00_ ));
 sky130_fd_sc_hd__nor2b_1 \u_ser_0/_22_  (.A(\u_ser_0/pix_dd ),
    .B_N(\u_ser_0/pix_d ),
    .Y(\u_ser_0/_18_ ));
 sky130_fd_sc_hd__and2_1 \u_ser_0/_24_  (.A(char_0[8]),
    .B(\u_ser_0/net490 ),
    .X(\u_ser_0/_01_ [8]));
 sky130_fd_sc_hd__mux2_4 \u_ser_0/_25_  (.A0(\u_ser_0/sh [9]),
    .A1(char_0[7]),
    .S(\u_ser_0/net490 ),
    .X(\u_ser_0/_01_ [7]));
 sky130_fd_sc_hd__mux2_4 \u_ser_0/_26_  (.A0(\u_ser_0/sh [8]),
    .A1(char_0[6]),
    .S(\u_ser_0/net490 ),
    .X(\u_ser_0/_01_ [6]));
 sky130_fd_sc_hd__mux2_4 \u_ser_0/_27_  (.A0(\u_ser_0/sh [7]),
    .A1(char_0[5]),
    .S(\u_ser_0/net490 ),
    .X(\u_ser_0/_01_ [5]));
 sky130_fd_sc_hd__mux2_4 \u_ser_0/_28_  (.A0(\u_ser_0/sh [6]),
    .A1(char_0[4]),
    .S(\u_ser_0/net490 ),
    .X(\u_ser_0/_01_ [4]));
 sky130_fd_sc_hd__mux2_4 \u_ser_0/_29_  (.A0(\u_ser_0/sh [5]),
    .A1(char_0[3]),
    .S(\u_ser_0/net490 ),
    .X(\u_ser_0/_01_ [3]));
 sky130_fd_sc_hd__mux2_4 \u_ser_0/_30_  (.A0(\u_ser_0/sh [4]),
    .A1(char_0[2]),
    .S(\u_ser_0/net490 ),
    .X(\u_ser_0/_01_ [2]));
 sky130_fd_sc_hd__mux2_4 \u_ser_0/_31_  (.A0(\u_ser_0/sh [3]),
    .A1(char_0[1]),
    .S(\u_ser_0/net490 ),
    .X(\u_ser_0/_01_ [1]));
 sky130_fd_sc_hd__mux2_4 \u_ser_0/_32_  (.A0(\u_ser_0/sh [2]),
    .A1(char_0[0]),
    .S(\u_ser_0/net490 ),
    .X(\u_ser_0/_01_ [0]));
 sky130_fd_sc_hd__and2_1 \u_ser_0/_33_  (.A(char_0[9]),
    .B(\u_ser_0/net490 ),
    .X(\u_ser_0/_01_ [9]));
 sky130_fd_sc_hd__buf_1 \u_ser_0/_34_  (.A(net273),
    .X(\u_ser_0/_20_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_35_  (.A(\u_ser_0/net262 ),
    .Y(\u_ser_0/_02_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_36_  (.A(\u_ser_0/net262 ),
    .Y(\u_ser_0/_03_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_37_  (.A(\u_ser_0/net262 ),
    .Y(\u_ser_0/_04_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_38_  (.A(\u_ser_0/net262 ),
    .Y(\u_ser_0/_05_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_39_  (.A(\u_ser_0/net264 ),
    .Y(\u_ser_0/_06_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_40_  (.A(\u_ser_0/net264 ),
    .Y(\u_ser_0/_07_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_41_  (.A(\u_ser_0/net264 ),
    .Y(\u_ser_0/_08_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_42_  (.A(\u_ser_0/net264 ),
    .Y(\u_ser_0/_09_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_43_  (.A(\u_ser_0/net264 ),
    .Y(\u_ser_0/_10_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_44_  (.A(\u_ser_0/_20_ ),
    .Y(\u_ser_0/_11_ ));
 sky130_fd_sc_hd__nor2_1 \u_ser_0/_45_  (.A(\u_ser_0/div_fb_q ),
    .B(net273),
    .Y(\u_ser_0/_17_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_46_  (.A(net607),
    .Y(\u_ser_0/_12_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_47_  (.A(net607),
    .Y(\u_ser_0/_13_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_48_  (.A(net422),
    .Y(\u_ser_0/_14_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_49_  (.A(net607),
    .Y(\u_ser_0/_15_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_0/_50_  (.A(net422),
    .Y(\u_ser_0/_16_ ));
 sky130_fd_sc_hd__dfxtp_1 \u_ser_0/_51_  (.CLK(clknet_1_1__leaf_clk_bit),
    .D(\u_ser_0/_17_ ),
    .Q(clk_half_0));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_52_  (.CLK(clknet_1_0__leaf_clk_half_0),
    .D(clknet_1_0__leaf_clk_pix),
    .RESET_B(\u_ser_0/_10_ ),
    .Q(\u_ser_0/pix_d ));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_53_  (.CLK(clknet_1_0__leaf_clk_half_0),
    .D(\u_ser_0/pix_d ),
    .RESET_B(\u_ser_0/_08_ ),
    .Q(\u_ser_0/pix_dd ));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_54_  (.CLK(clknet_1_0__leaf_clk_half_0),
    .D(\u_ser_0/_01_ [0]),
    .RESET_B(\u_ser_0/_12_ ),
    .Q(\u_ser_0/sh [0]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_55_  (.CLK(clknet_1_0__leaf_clk_half_0),
    .D(\u_ser_0/_01_ [1]),
    .RESET_B(\u_ser_0/_07_ ),
    .Q(\u_ser_0/sh [1]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_56_  (.CLK(clknet_1_0__leaf_clk_half_0),
    .D(\u_ser_0/_01_ [2]),
    .RESET_B(\u_ser_0/_06_ ),
    .Q(\u_ser_0/sh [2]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_57_  (.CLK(clknet_1_1__leaf_clk_half_0),
    .D(\u_ser_0/_01_ [3]),
    .RESET_B(\u_ser_0/_05_ ),
    .Q(\u_ser_0/sh [3]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_58_  (.CLK(clknet_1_1__leaf_clk_half_0),
    .D(\u_ser_0/_01_ [4]),
    .RESET_B(\u_ser_0/_04_ ),
    .Q(\u_ser_0/sh [4]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_59_  (.CLK(clknet_1_1__leaf_clk_half_0),
    .D(\u_ser_0/_01_ [5]),
    .RESET_B(\u_ser_0/_03_ ),
    .Q(\u_ser_0/sh [5]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_60_  (.CLK(clknet_1_1__leaf_clk_half_0),
    .D(\u_ser_0/_01_ [6]),
    .RESET_B(\u_ser_0/_02_ ),
    .Q(\u_ser_0/sh [6]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_61_  (.CLK(clknet_1_1__leaf_clk_half_0),
    .D(\u_ser_0/_01_ [7]),
    .RESET_B(\u_ser_0/_15_ ),
    .Q(\u_ser_0/sh [7]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_62_  (.CLK(clknet_1_1__leaf_clk_half_0),
    .D(\u_ser_0/_01_ [8]),
    .RESET_B(\u_ser_0/_14_ ),
    .Q(\u_ser_0/sh [8]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_63_  (.CLK(clknet_1_1__leaf_clk_half_0),
    .D(\u_ser_0/_01_ [9]),
    .RESET_B(\u_ser_0/_16_ ),
    .Q(\u_ser_0/sh [9]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_64_  (.CLK(clknet_1_0__leaf_clk_half_0),
    .D(\u_ser_0/sh [0]),
    .RESET_B(\u_ser_0/_13_ ),
    .Q(ser_0[0]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_65_  (.CLK(clknet_1_0__leaf_clk_half_0),
    .D(\u_ser_0/sh [1]),
    .RESET_B(\u_ser_0/_09_ ),
    .Q(ser_0[1]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_0/_66_  (.CLK(clknet_1_1__leaf_clk_bit),
    .D(\u_ser_0/_00_ ),
    .RESET_B(\u_ser_0/_11_ ),
    .Q(\u_ser_0/div_fb_q ));
 sky130_fd_sc_hd__buf_1 \u_ser_0/load_slew264  (.A(\u_ser_0/_20_ ),
    .X(\u_ser_0/net264 ));
 sky130_fd_sc_hd__buf_4 \u_ser_0/place490  (.A(\u_ser_0/_18_ ),
    .X(\u_ser_0/net490 ));
 sky130_fd_sc_hd__buf_1 \u_ser_0/wire262  (.A(\u_ser_0/net264 ),
    .X(\u_ser_0/net262 ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_21_  (.A(\u_ser_1/div_fb_q ),
    .Y(\u_ser_1/_00_ ));
 sky130_fd_sc_hd__nor2b_1 \u_ser_1/_22_  (.A(\u_ser_1/pix_dd ),
    .B_N(\u_ser_1/pix_d ),
    .Y(\u_ser_1/_18_ ));
 sky130_fd_sc_hd__and2_1 \u_ser_1/_24_  (.A(char_1[8]),
    .B(\u_ser_1/net489 ),
    .X(\u_ser_1/_01_ [8]));
 sky130_fd_sc_hd__mux2_4 \u_ser_1/_25_  (.A0(\u_ser_1/sh [9]),
    .A1(char_1[7]),
    .S(\u_ser_1/net489 ),
    .X(\u_ser_1/_01_ [7]));
 sky130_fd_sc_hd__mux2_4 \u_ser_1/_26_  (.A0(\u_ser_1/sh [8]),
    .A1(char_1[6]),
    .S(\u_ser_1/net489 ),
    .X(\u_ser_1/_01_ [6]));
 sky130_fd_sc_hd__mux2_4 \u_ser_1/_27_  (.A0(\u_ser_1/sh [7]),
    .A1(char_1[5]),
    .S(\u_ser_1/net489 ),
    .X(\u_ser_1/_01_ [5]));
 sky130_fd_sc_hd__mux2_4 \u_ser_1/_28_  (.A0(\u_ser_1/sh [6]),
    .A1(char_1[4]),
    .S(\u_ser_1/net489 ),
    .X(\u_ser_1/_01_ [4]));
 sky130_fd_sc_hd__mux2_4 \u_ser_1/_29_  (.A0(\u_ser_1/sh [5]),
    .A1(char_1[3]),
    .S(\u_ser_1/net489 ),
    .X(\u_ser_1/_01_ [3]));
 sky130_fd_sc_hd__mux2_4 \u_ser_1/_30_  (.A0(\u_ser_1/sh [4]),
    .A1(char_1[2]),
    .S(\u_ser_1/net489 ),
    .X(\u_ser_1/_01_ [2]));
 sky130_fd_sc_hd__mux2_4 \u_ser_1/_31_  (.A0(\u_ser_1/sh [3]),
    .A1(char_1[1]),
    .S(\u_ser_1/net489 ),
    .X(\u_ser_1/_01_ [1]));
 sky130_fd_sc_hd__mux2_4 \u_ser_1/_32_  (.A0(\u_ser_1/sh [2]),
    .A1(char_1[0]),
    .S(\u_ser_1/net489 ),
    .X(\u_ser_1/_01_ [0]));
 sky130_fd_sc_hd__and2_1 \u_ser_1/_33_  (.A(char_1[9]),
    .B(\u_ser_1/net489 ),
    .X(\u_ser_1/_01_ [9]));
 sky130_fd_sc_hd__buf_1 \u_ser_1/_34_  (.A(net271),
    .X(\u_ser_1/_20_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_35_  (.A(\u_ser_1/net259 ),
    .Y(\u_ser_1/_02_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_36_  (.A(\u_ser_1/net259 ),
    .Y(\u_ser_1/_03_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_37_  (.A(\u_ser_1/net259 ),
    .Y(\u_ser_1/_04_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_38_  (.A(\u_ser_1/net260 ),
    .Y(\u_ser_1/_05_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_39_  (.A(\u_ser_1/net259 ),
    .Y(\u_ser_1/_06_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_40_  (.A(\u_ser_1/_20_ ),
    .Y(\u_ser_1/_07_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_41_  (.A(\u_ser_1/net260 ),
    .Y(\u_ser_1/_08_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_42_  (.A(\u_ser_1/net261 ),
    .Y(\u_ser_1/_09_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_43_  (.A(\u_ser_1/net260 ),
    .Y(\u_ser_1/_10_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_44_  (.A(\u_ser_1/net261 ),
    .Y(\u_ser_1/_11_ ));
 sky130_fd_sc_hd__nor2_1 \u_ser_1/_45_  (.A(\u_ser_1/div_fb_q ),
    .B(net271),
    .Y(\u_ser_1/_17_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_46_  (.A(net604),
    .Y(\u_ser_1/_12_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_47_  (.A(net604),
    .Y(\u_ser_1/_13_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_48_  (.A(net596),
    .Y(\u_ser_1/_14_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_49_  (.A(net596),
    .Y(\u_ser_1/_15_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_1/_50_  (.A(net596),
    .Y(\u_ser_1/_16_ ));
 sky130_fd_sc_hd__dfxtp_1 \u_ser_1/_51_  (.CLK(clknet_1_0__leaf_clk_bit),
    .D(\u_ser_1/_17_ ),
    .Q(clk_half_1));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_52_  (.CLK(clknet_1_1__leaf_clk_half_1),
    .D(clknet_1_1__leaf_clk_pix),
    .RESET_B(\u_ser_1/_10_ ),
    .Q(\u_ser_1/pix_d ));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_53_  (.CLK(clknet_1_1__leaf_clk_half_1),
    .D(\u_ser_1/pix_d ),
    .RESET_B(\u_ser_1/_08_ ),
    .Q(\u_ser_1/pix_dd ));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_54_  (.CLK(clknet_1_0__leaf_clk_half_1),
    .D(\u_ser_1/_01_ [0]),
    .RESET_B(\u_ser_1/_12_ ),
    .Q(\u_ser_1/sh [0]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_55_  (.CLK(clknet_1_0__leaf_clk_half_1),
    .D(\u_ser_1/_01_ [1]),
    .RESET_B(\u_ser_1/_07_ ),
    .Q(\u_ser_1/sh [1]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_56_  (.CLK(clknet_1_1__leaf_clk_half_1),
    .D(\u_ser_1/_01_ [2]),
    .RESET_B(\u_ser_1/_06_ ),
    .Q(\u_ser_1/sh [2]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_57_  (.CLK(clknet_1_0__leaf_clk_half_1),
    .D(\u_ser_1/_01_ [3]),
    .RESET_B(\u_ser_1/_05_ ),
    .Q(\u_ser_1/sh [3]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_58_  (.CLK(clknet_1_1__leaf_clk_half_1),
    .D(\u_ser_1/_01_ [4]),
    .RESET_B(\u_ser_1/_04_ ),
    .Q(\u_ser_1/sh [4]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_59_  (.CLK(clknet_1_1__leaf_clk_half_1),
    .D(\u_ser_1/_01_ [5]),
    .RESET_B(\u_ser_1/_03_ ),
    .Q(\u_ser_1/sh [5]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_60_  (.CLK(clknet_1_1__leaf_clk_half_1),
    .D(\u_ser_1/_01_ [6]),
    .RESET_B(\u_ser_1/_02_ ),
    .Q(\u_ser_1/sh [6]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_61_  (.CLK(clknet_1_0__leaf_clk_half_1),
    .D(\u_ser_1/_01_ [7]),
    .RESET_B(\u_ser_1/_15_ ),
    .Q(\u_ser_1/sh [7]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_62_  (.CLK(clknet_1_1__leaf_clk_half_1),
    .D(\u_ser_1/_01_ [8]),
    .RESET_B(\u_ser_1/_14_ ),
    .Q(\u_ser_1/sh [8]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_63_  (.CLK(clknet_1_0__leaf_clk_half_1),
    .D(\u_ser_1/_01_ [9]),
    .RESET_B(\u_ser_1/_16_ ),
    .Q(\u_ser_1/sh [9]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_64_  (.CLK(clknet_1_0__leaf_clk_half_1),
    .D(\u_ser_1/sh [0]),
    .RESET_B(\u_ser_1/_13_ ),
    .Q(ser_1[0]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_65_  (.CLK(clknet_1_0__leaf_clk_half_1),
    .D(\u_ser_1/sh [1]),
    .RESET_B(\u_ser_1/_09_ ),
    .Q(ser_1[1]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_1/_66_  (.CLK(clknet_1_0__leaf_clk_bit),
    .D(\u_ser_1/_00_ ),
    .RESET_B(\u_ser_1/_11_ ),
    .Q(\u_ser_1/div_fb_q ));
 sky130_fd_sc_hd__buf_1 \u_ser_1/load_slew259  (.A(\u_ser_1/net260 ),
    .X(\u_ser_1/net259 ));
 sky130_fd_sc_hd__buf_1 \u_ser_1/load_slew260  (.A(\u_ser_1/_20_ ),
    .X(\u_ser_1/net260 ));
 sky130_fd_sc_hd__buf_1 \u_ser_1/load_slew261  (.A(\u_ser_1/_20_ ),
    .X(\u_ser_1/net261 ));
 sky130_fd_sc_hd__buf_4 \u_ser_1/place489  (.A(\u_ser_1/_18_ ),
    .X(\u_ser_1/net489 ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_21_  (.A(\u_ser_2/div_fb_q ),
    .Y(\u_ser_2/_00_ ));
 sky130_fd_sc_hd__nor2b_1 \u_ser_2/_22_  (.A(\u_ser_2/pix_dd ),
    .B_N(\u_ser_2/pix_d ),
    .Y(\u_ser_2/_18_ ));
 sky130_fd_sc_hd__and2_1 \u_ser_2/_24_  (.A(char_2[8]),
    .B(\u_ser_2/net488 ),
    .X(\u_ser_2/_01_ [8]));
 sky130_fd_sc_hd__mux2_4 \u_ser_2/_25_  (.A0(\u_ser_2/sh [9]),
    .A1(char_2[7]),
    .S(\u_ser_2/net488 ),
    .X(\u_ser_2/_01_ [7]));
 sky130_fd_sc_hd__mux2_4 \u_ser_2/_26_  (.A0(\u_ser_2/sh [8]),
    .A1(char_2[6]),
    .S(\u_ser_2/net488 ),
    .X(\u_ser_2/_01_ [6]));
 sky130_fd_sc_hd__mux2_4 \u_ser_2/_27_  (.A0(\u_ser_2/sh [7]),
    .A1(char_2[5]),
    .S(\u_ser_2/net488 ),
    .X(\u_ser_2/_01_ [5]));
 sky130_fd_sc_hd__mux2_4 \u_ser_2/_28_  (.A0(\u_ser_2/sh [6]),
    .A1(char_2[4]),
    .S(\u_ser_2/net488 ),
    .X(\u_ser_2/_01_ [4]));
 sky130_fd_sc_hd__mux2_4 \u_ser_2/_29_  (.A0(\u_ser_2/sh [5]),
    .A1(char_2[3]),
    .S(\u_ser_2/net488 ),
    .X(\u_ser_2/_01_ [3]));
 sky130_fd_sc_hd__mux2_4 \u_ser_2/_30_  (.A0(\u_ser_2/sh [4]),
    .A1(char_2[2]),
    .S(\u_ser_2/net488 ),
    .X(\u_ser_2/_01_ [2]));
 sky130_fd_sc_hd__mux2_4 \u_ser_2/_31_  (.A0(\u_ser_2/sh [3]),
    .A1(char_2[1]),
    .S(\u_ser_2/net488 ),
    .X(\u_ser_2/_01_ [1]));
 sky130_fd_sc_hd__mux2_4 \u_ser_2/_32_  (.A0(\u_ser_2/sh [2]),
    .A1(char_2[0]),
    .S(\u_ser_2/net488 ),
    .X(\u_ser_2/_01_ [0]));
 sky130_fd_sc_hd__and2_1 \u_ser_2/_33_  (.A(char_2[9]),
    .B(\u_ser_2/net488 ),
    .X(\u_ser_2/_01_ [9]));
 sky130_fd_sc_hd__buf_1 \u_ser_2/_34_  (.A(net272),
    .X(\u_ser_2/_20_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_35_  (.A(\u_ser_2/net256 ),
    .Y(\u_ser_2/_02_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_36_  (.A(\u_ser_2/net256 ),
    .Y(\u_ser_2/_03_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_37_  (.A(\u_ser_2/net256 ),
    .Y(\u_ser_2/_04_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_38_  (.A(\u_ser_2/net257 ),
    .Y(\u_ser_2/_05_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_39_  (.A(\u_ser_2/net257 ),
    .Y(\u_ser_2/_06_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_40_  (.A(\u_ser_2/net258 ),
    .Y(\u_ser_2/_07_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_41_  (.A(\u_ser_2/_20_ ),
    .Y(\u_ser_2/_08_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_42_  (.A(\u_ser_2/net258 ),
    .Y(\u_ser_2/_09_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_43_  (.A(\u_ser_2/net257 ),
    .Y(\u_ser_2/_10_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_44_  (.A(\u_ser_2/net258 ),
    .Y(\u_ser_2/_11_ ));
 sky130_fd_sc_hd__nor2_2 \u_ser_2/_45_  (.A(\u_ser_2/div_fb_q ),
    .B(net273),
    .Y(\u_ser_2/_17_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_46_  (.A(net596),
    .Y(\u_ser_2/_12_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_47_  (.A(net604),
    .Y(\u_ser_2/_13_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_48_  (.A(net422),
    .Y(\u_ser_2/_14_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_49_  (.A(net422),
    .Y(\u_ser_2/_15_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_2/_50_  (.A(net422),
    .Y(\u_ser_2/_16_ ));
 sky130_fd_sc_hd__dfxtp_1 \u_ser_2/_51_  (.CLK(clknet_1_0__leaf_clk_bit),
    .D(\u_ser_2/_17_ ),
    .Q(clk_half_2));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_52_  (.CLK(clknet_1_1__leaf_clk_half_2),
    .D(clknet_1_1__leaf_clk_pix),
    .RESET_B(\u_ser_2/_10_ ),
    .Q(\u_ser_2/pix_d ));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_53_  (.CLK(clknet_1_1__leaf_clk_half_2),
    .D(\u_ser_2/pix_d ),
    .RESET_B(\u_ser_2/_08_ ),
    .Q(\u_ser_2/pix_dd ));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_54_  (.CLK(clknet_1_0__leaf_clk_half_2),
    .D(\u_ser_2/_01_ [0]),
    .RESET_B(\u_ser_2/_12_ ),
    .Q(\u_ser_2/sh [0]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_55_  (.CLK(clknet_1_1__leaf_clk_half_2),
    .D(\u_ser_2/_01_ [1]),
    .RESET_B(\u_ser_2/_07_ ),
    .Q(\u_ser_2/sh [1]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_56_  (.CLK(clknet_1_0__leaf_clk_half_2),
    .D(\u_ser_2/_01_ [2]),
    .RESET_B(\u_ser_2/_06_ ),
    .Q(\u_ser_2/sh [2]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_57_  (.CLK(clknet_1_1__leaf_clk_half_2),
    .D(\u_ser_2/_01_ [3]),
    .RESET_B(\u_ser_2/_05_ ),
    .Q(\u_ser_2/sh [3]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_58_  (.CLK(clknet_1_1__leaf_clk_half_2),
    .D(\u_ser_2/_01_ [4]),
    .RESET_B(\u_ser_2/_04_ ),
    .Q(\u_ser_2/sh [4]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_59_  (.CLK(clknet_1_1__leaf_clk_half_2),
    .D(\u_ser_2/_01_ [5]),
    .RESET_B(\u_ser_2/_03_ ),
    .Q(\u_ser_2/sh [5]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_60_  (.CLK(clknet_1_1__leaf_clk_half_2),
    .D(\u_ser_2/_01_ [6]),
    .RESET_B(\u_ser_2/_02_ ),
    .Q(\u_ser_2/sh [6]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_61_  (.CLK(clknet_1_0__leaf_clk_half_2),
    .D(\u_ser_2/_01_ [7]),
    .RESET_B(\u_ser_2/_15_ ),
    .Q(\u_ser_2/sh [7]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_62_  (.CLK(clknet_1_0__leaf_clk_half_2),
    .D(\u_ser_2/_01_ [8]),
    .RESET_B(\u_ser_2/_14_ ),
    .Q(\u_ser_2/sh [8]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_63_  (.CLK(clknet_1_0__leaf_clk_half_2),
    .D(\u_ser_2/_01_ [9]),
    .RESET_B(\u_ser_2/_16_ ),
    .Q(\u_ser_2/sh [9]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_64_  (.CLK(clknet_1_0__leaf_clk_half_2),
    .D(\u_ser_2/sh [0]),
    .RESET_B(\u_ser_2/_13_ ),
    .Q(ser_2[0]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_65_  (.CLK(clknet_1_0__leaf_clk_half_2),
    .D(\u_ser_2/sh [1]),
    .RESET_B(\u_ser_2/_09_ ),
    .Q(ser_2[1]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_2/_66_  (.CLK(clknet_1_0__leaf_clk_bit),
    .D(\u_ser_2/_00_ ),
    .RESET_B(\u_ser_2/_11_ ),
    .Q(\u_ser_2/div_fb_q ));
 sky130_fd_sc_hd__buf_1 \u_ser_2/load_slew256  (.A(\u_ser_2/net257 ),
    .X(\u_ser_2/net256 ));
 sky130_fd_sc_hd__buf_1 \u_ser_2/load_slew257  (.A(\u_ser_2/_20_ ),
    .X(\u_ser_2/net257 ));
 sky130_fd_sc_hd__buf_1 \u_ser_2/max_cap258  (.A(\u_ser_2/_20_ ),
    .X(\u_ser_2/net258 ));
 sky130_fd_sc_hd__buf_4 \u_ser_2/place488  (.A(\u_ser_2/_18_ ),
    .X(\u_ser_2/net488 ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_21_  (.A(\u_ser_clk/div_fb_q ),
    .Y(\u_ser_clk/_00_ ));
 sky130_fd_sc_hd__nor2b_1 \u_ser_clk/_22_  (.A(\u_ser_clk/pix_dd ),
    .B_N(\u_ser_clk/pix_d ),
    .Y(\u_ser_clk/_18_ ));
 sky130_fd_sc_hd__and2_1 \u_ser_clk/_24_  (.A(_03_),
    .B(\u_ser_clk/net487 ),
    .X(\u_ser_clk/_01_ [8]));
 sky130_fd_sc_hd__mux2_2 \u_ser_clk/_25_  (.A0(\u_ser_clk/sh [9]),
    .A1(_02_),
    .S(\u_ser_clk/net487 ),
    .X(\u_ser_clk/_01_ [7]));
 sky130_fd_sc_hd__mux2_2 \u_ser_clk/_26_  (.A0(\u_ser_clk/sh [8]),
    .A1(_01_),
    .S(\u_ser_clk/net487 ),
    .X(\u_ser_clk/_01_ [6]));
 sky130_fd_sc_hd__mux2_2 \u_ser_clk/_27_  (.A0(\u_ser_clk/sh [7]),
    .A1(_00_),
    .S(\u_ser_clk/net487 ),
    .X(\u_ser_clk/_01_ [5]));
 sky130_fd_sc_hd__mux2_2 \u_ser_clk/_28_  (.A0(\u_ser_clk/sh [6]),
    .A1(_09_),
    .S(\u_ser_clk/net487 ),
    .X(\u_ser_clk/_01_ [4]));
 sky130_fd_sc_hd__mux2_2 \u_ser_clk/_29_  (.A0(\u_ser_clk/sh [5]),
    .A1(_08_),
    .S(\u_ser_clk/net487 ),
    .X(\u_ser_clk/_01_ [3]));
 sky130_fd_sc_hd__mux2_2 \u_ser_clk/_30_  (.A0(\u_ser_clk/sh [4]),
    .A1(_07_),
    .S(\u_ser_clk/net487 ),
    .X(\u_ser_clk/_01_ [2]));
 sky130_fd_sc_hd__mux2_2 \u_ser_clk/_31_  (.A0(\u_ser_clk/sh [3]),
    .A1(_06_),
    .S(\u_ser_clk/net487 ),
    .X(\u_ser_clk/_01_ [1]));
 sky130_fd_sc_hd__mux2_2 \u_ser_clk/_32_  (.A0(\u_ser_clk/sh [2]),
    .A1(_05_),
    .S(\u_ser_clk/net487 ),
    .X(\u_ser_clk/_01_ [0]));
 sky130_fd_sc_hd__and2_1 \u_ser_clk/_33_  (.A(_04_),
    .B(\u_ser_clk/net487 ),
    .X(\u_ser_clk/_01_ [9]));
 sky130_fd_sc_hd__buf_1 \u_ser_clk/_34_  (.A(net273),
    .X(\u_ser_clk/_20_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_35_  (.A(\u_ser_clk/net254 ),
    .Y(\u_ser_clk/_02_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_36_  (.A(\u_ser_clk/net254 ),
    .Y(\u_ser_clk/_03_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_37_  (.A(\u_ser_clk/net254 ),
    .Y(\u_ser_clk/_04_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_38_  (.A(\u_ser_clk/net255 ),
    .Y(\u_ser_clk/_05_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_39_  (.A(\u_ser_clk/net254 ),
    .Y(\u_ser_clk/_06_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_40_  (.A(\u_ser_clk/net255 ),
    .Y(\u_ser_clk/_07_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_41_  (.A(\u_ser_clk/net253 ),
    .Y(\u_ser_clk/_08_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_42_  (.A(\u_ser_clk/net253 ),
    .Y(\u_ser_clk/_09_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_43_  (.A(\u_ser_clk/net255 ),
    .Y(\u_ser_clk/_10_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_44_  (.A(\u_ser_clk/_20_ ),
    .Y(\u_ser_clk/_11_ ));
 sky130_fd_sc_hd__nor2_1 \u_ser_clk/_45_  (.A(\u_ser_clk/div_fb_q ),
    .B(net273),
    .Y(\u_ser_clk/_17_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_46_  (.A(net604),
    .Y(\u_ser_clk/_12_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_47_  (.A(net604),
    .Y(\u_ser_clk/_13_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_48_  (.A(net604),
    .Y(\u_ser_clk/_14_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_49_  (.A(net607),
    .Y(\u_ser_clk/_15_ ));
 sky130_fd_sc_hd__inv_1 \u_ser_clk/_50_  (.A(net604),
    .Y(\u_ser_clk/_16_ ));
 sky130_fd_sc_hd__dfxtp_1 \u_ser_clk/_51_  (.CLK(clknet_1_1__leaf_clk_bit),
    .D(\u_ser_clk/_17_ ),
    .Q(clk_half_clk));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_52_  (.CLK(clknet_1_1__leaf_clk_half_clk),
    .D(clknet_1_0__leaf_clk_pix),
    .RESET_B(\u_ser_clk/_10_ ),
    .Q(\u_ser_clk/pix_d ));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_53_  (.CLK(clknet_1_1__leaf_clk_half_clk),
    .D(\u_ser_clk/pix_d ),
    .RESET_B(\u_ser_clk/_08_ ),
    .Q(\u_ser_clk/pix_dd ));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_54_  (.CLK(clknet_1_0__leaf_clk_half_clk),
    .D(\u_ser_clk/_01_ [0]),
    .RESET_B(\u_ser_clk/_12_ ),
    .Q(\u_ser_clk/sh [0]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_55_  (.CLK(clknet_1_1__leaf_clk_half_clk),
    .D(\u_ser_clk/_01_ [1]),
    .RESET_B(\u_ser_clk/_07_ ),
    .Q(\u_ser_clk/sh [1]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_56_  (.CLK(clknet_1_1__leaf_clk_half_clk),
    .D(\u_ser_clk/_01_ [2]),
    .RESET_B(\u_ser_clk/_06_ ),
    .Q(\u_ser_clk/sh [2]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_57_  (.CLK(clknet_1_1__leaf_clk_half_clk),
    .D(\u_ser_clk/_01_ [3]),
    .RESET_B(\u_ser_clk/_05_ ),
    .Q(\u_ser_clk/sh [3]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_58_  (.CLK(clknet_1_0__leaf_clk_half_clk),
    .D(\u_ser_clk/_01_ [4]),
    .RESET_B(\u_ser_clk/_04_ ),
    .Q(\u_ser_clk/sh [4]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_59_  (.CLK(clknet_1_1__leaf_clk_half_clk),
    .D(\u_ser_clk/_01_ [5]),
    .RESET_B(\u_ser_clk/_03_ ),
    .Q(\u_ser_clk/sh [5]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_60_  (.CLK(clknet_1_0__leaf_clk_half_clk),
    .D(\u_ser_clk/_01_ [6]),
    .RESET_B(\u_ser_clk/_02_ ),
    .Q(\u_ser_clk/sh [6]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_61_  (.CLK(clknet_1_0__leaf_clk_half_clk),
    .D(\u_ser_clk/_01_ [7]),
    .RESET_B(\u_ser_clk/_15_ ),
    .Q(\u_ser_clk/sh [7]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_62_  (.CLK(clknet_1_0__leaf_clk_half_clk),
    .D(\u_ser_clk/_01_ [8]),
    .RESET_B(\u_ser_clk/_14_ ),
    .Q(\u_ser_clk/sh [8]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_63_  (.CLK(clknet_1_0__leaf_clk_half_clk),
    .D(\u_ser_clk/_01_ [9]),
    .RESET_B(\u_ser_clk/_16_ ),
    .Q(\u_ser_clk/sh [9]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_64_  (.CLK(clknet_1_0__leaf_clk_half_clk),
    .D(\u_ser_clk/sh [0]),
    .RESET_B(\u_ser_clk/_13_ ),
    .Q(ser_clk[0]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_65_  (.CLK(clknet_1_1__leaf_clk_half_clk),
    .D(\u_ser_clk/sh [1]),
    .RESET_B(\u_ser_clk/_09_ ),
    .Q(ser_clk[1]));
 sky130_fd_sc_hd__dfrtp_1 \u_ser_clk/_66_  (.CLK(clknet_1_1__leaf_clk_bit),
    .D(\u_ser_clk/_00_ ),
    .RESET_B(\u_ser_clk/_11_ ),
    .Q(\u_ser_clk/div_fb_q ));
 sky130_fd_sc_hd__buf_1 \u_ser_clk/load_slew253  (.A(\u_ser_clk/net255 ),
    .X(\u_ser_clk/net253 ));
 sky130_fd_sc_hd__clkbuf_2 \u_ser_clk/max_cap254  (.A(\u_ser_clk/net255 ),
    .X(\u_ser_clk/net254 ));
 sky130_fd_sc_hd__buf_4 \u_ser_clk/place487  (.A(\u_ser_clk/_18_ ),
    .X(\u_ser_clk/net487 ));
 sky130_fd_sc_hd__buf_1 \u_ser_clk/wire255  (.A(\u_ser_clk/_20_ ),
    .X(\u_ser_clk/net255 ));
 sky130_fd_sc_hd__buf_2 wire422 (.A(net274),
    .X(net422));
endmodule
