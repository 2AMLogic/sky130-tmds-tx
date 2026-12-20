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
C {ipin.sym} -140 -60 0 0 {name=pA lab=A}
C {ipin.sym} -140 -100 0 0 {name=pB lab=B}
C {ipin.sym} -140 -140 0 0 {name=pCLK lab=CLK}
C {ipin.sym} -140 -180 0 0 {name=pCLKB lab=CLKB}
C {ipin.sym} -140 -220 0 0 {name=pEN lab=EN}
C {ipin.sym} -140 -260 0 0 {name=pENB lab=ENB}
C {opin.sym} 60 240 0 0 {name=pY lab=Y}
C {iopin.sym} 60 280 0 0 {name=pVDD lab=VDD}
C {iopin.sym} 60 320 0 0 {name=pVSS lab=VSS}
C {nfet_01v8.sym} 200 100 0 0 {name=MN_T1 W=20 L=0.15 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
C {lab_pin.sym} 220 70 0 0 {name=l1 lab=A}
C {lab_pin.sym} 180 100 2 0 {name=l2 lab=CLK}
C {lab_pin.sym} 220 130 0 0 {name=l3 lab=m}
C {lab_pin.sym} 220 100 0 0 {name=l4 lab=VSS}
C {pfet_01v8.sym} 400 100 0 0 {name=MP_T1 W=40 L=0.15 nf=2 mult=1 model=pfet_01v8 spiceprefix=X}
C {lab_pin.sym} 420 130 0 0 {name=l1 lab=m}
C {lab_pin.sym} 380 100 2 0 {name=l2 lab=CLKB}
C {lab_pin.sym} 420 70 0 0 {name=l3 lab=A}
C {lab_pin.sym} 420 100 0 0 {name=l4 lab=VDD}
C {nfet_01v8.sym} 200 200 0 0 {name=MN_T2 W=20 L=0.15 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
C {lab_pin.sym} 220 170 0 0 {name=l1 lab=B}
C {lab_pin.sym} 180 200 2 0 {name=l2 lab=CLKB}
C {lab_pin.sym} 220 230 0 0 {name=l3 lab=m}
C {lab_pin.sym} 220 200 0 0 {name=l4 lab=VSS}
C {pfet_01v8.sym} 400 200 0 0 {name=MP_T2 W=40 L=0.15 nf=2 mult=1 model=pfet_01v8 spiceprefix=X}
C {lab_pin.sym} 420 230 0 0 {name=l1 lab=m}
C {lab_pin.sym} 380 200 2 0 {name=l2 lab=CLK}
C {lab_pin.sym} 420 170 0 0 {name=l3 lab=B}
C {lab_pin.sym} 420 200 0 0 {name=l4 lab=VDD}
C {nfet_01v8.sym} 200 300 0 0 {name=MN_T3 W=60 L=0.15 nf=2 mult=1 model=nfet_01v8 spiceprefix=X}
C {lab_pin.sym} 220 270 0 0 {name=l1 lab=m}
C {lab_pin.sym} 180 300 2 0 {name=l2 lab=EN}
C {lab_pin.sym} 220 330 0 0 {name=l3 lab=Y}
C {lab_pin.sym} 220 300 0 0 {name=l4 lab=VSS}
C {pfet_01v8.sym} 400 300 0 0 {name=MP_T3 W=120 L=0.15 nf=4 mult=1 model=pfet_01v8 spiceprefix=X}
C {lab_pin.sym} 420 330 0 0 {name=l1 lab=Y}
C {lab_pin.sym} 380 300 2 0 {name=l2 lab=ENB}
C {lab_pin.sym} 420 270 0 0 {name=l3 lab=m}
C {lab_pin.sym} 420 300 0 0 {name=l4 lab=VDD}
C {nfet_01v8.sym} 600 300 0 0 {name=MN_PD W=20 L=0.15 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
C {lab_pin.sym} 620 270 0 0 {name=l1 lab=Y}
C {lab_pin.sym} 580 300 2 0 {name=l2 lab=ENB}
C {lab_pin.sym} 620 330 0 0 {name=l3 lab=VSS}
C {lab_pin.sym} 620 300 0 0 {name=l4 lab=VSS}
