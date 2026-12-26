v {xschem version=3.4.7 file_version=1.2
}
G {}
K {type=subcircuit
format="@name @pinlist @symname"
template="name=x1"
}
V {}
S {}
E {}

C {ipin.sym} -240 -80 0 0 {name=pD0 lab=D0}
C {ipin.sym} -240 -40 0 0 {name=pD0B lab=D0B}
C {ipin.sym} -240 0 0 0 {name=pD1 lab=D1}
C {ipin.sym} -240 40 0 0 {name=pD1B lab=D1B}
C {ipin.sym} -240 80 0 0 {name=pCLK lab=CLK}
C {ipin.sym} -240 120 0 0 {name=pCLKB lab=CLKB}
C {ipin.sym} -240 160 0 0 {name=pEN lab=EN}
C {ipin.sym} -240 200 0 0 {name=pVBIAS lab=VBIAS}
C {iopin.sym} 900 -80 0 0 {name=pOUTP lab=OUTP}
C {iopin.sym} 900 -120 0 0 {name=pOUTN lab=OUTN}
C {iopin.sym} 900 -160 0 0 {name=pVDD1V8 lab=VDD1V8}
C {iopin.sym} 900 -200 0 0 {name=pVSS lab=VSS}
C {pfet_01v8.sym} 200 100 0 0 {name=MP_ENB W=40 L=0.15 nf=2 mult=1 model=pfet_01v8 spiceprefix=X}
C {lab_pin.sym} 220 130 0 0 {name=l1 lab=ENB}
C {lab_pin.sym} 180 100 2 0 {name=l2 lab=EN}
C {lab_pin.sym} 220 70 0 0 {name=l3 lab=VDD1V8}
C {lab_pin.sym} 220 100 0 0 {name=l4 lab=VDD1V8}
C {nfet_01v8.sym} 400 100 0 0 {name=MN_ENB W=20 L=0.15 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
C {lab_pin.sym} 420 70 0 0 {name=l1 lab=ENB}
C {lab_pin.sym} 380 100 2 0 {name=l2 lab=EN}
C {lab_pin.sym} 420 130 0 0 {name=l3 lab=VSS}
C {lab_pin.sym} 420 100 0 0 {name=l4 lab=VSS}
C {mux21_en.sym} 700 300 0 0 {name=xmuxp}
C {lab_pin.sym} 640 260 2 0 {name=l1 lab=D0B}
C {lab_pin.sym} 640 280 2 0 {name=l1 lab=D1B}
C {lab_pin.sym} 640 300 2 0 {name=l1 lab=CLK}
C {lab_pin.sym} 640 320 2 0 {name=l1 lab=CLKB}
C {lab_pin.sym} 640 340 2 0 {name=l1 lab=EN}
C {lab_pin.sym} 640 360 2 0 {name=l1 lab=ENB}
C {lab_pin.sym} 760 260 0 0 {name=l1 lab=GP}
C {lab_pin.sym} 760 300 0 0 {name=l1 lab=VDD1V8}
C {lab_pin.sym} 760 320 0 0 {name=l1 lab=VSS}
C {mux21_en.sym} 700 520 0 0 {name=xmuxn}
C {lab_pin.sym} 640 480 2 0 {name=l1 lab=D0}
C {lab_pin.sym} 640 500 2 0 {name=l1 lab=D1}
C {lab_pin.sym} 640 520 2 0 {name=l1 lab=CLK}
C {lab_pin.sym} 640 540 2 0 {name=l1 lab=CLKB}
C {lab_pin.sym} 640 560 2 0 {name=l1 lab=EN}
C {lab_pin.sym} 640 580 2 0 {name=l1 lab=ENB}
C {lab_pin.sym} 760 480 0 0 {name=l1 lab=GN}
C {lab_pin.sym} 760 520 0 0 {name=l1 lab=VDD1V8}
C {lab_pin.sym} 760 540 0 0 {name=l1 lab=VSS}
C {tmds_out.sym} 1000 300 0 0 {name=xout}
C {lab_pin.sym} 940 260 2 0 {name=l1 lab=GP}
C {lab_pin.sym} 940 280 2 0 {name=l1 lab=GN}
C {lab_pin.sym} 940 300 2 0 {name=l1 lab=VBIAS}
C {lab_pin.sym} 1060 260 0 0 {name=l1 lab=OUTP}
C {lab_pin.sym} 1060 280 0 0 {name=l1 lab=OUTN}
C {lab_pin.sym} 1060 320 0 0 {name=l1 lab=VSS}
C {lab_pin.sym} 940 320 2 0 {name=l1 lab=VDD1V8}
