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

C {iopin.sym} -140 -60 0 0 {name=pVBIAS lab=VBIAS}
C {iopin.sym} -140 -100 0 0 {name=pVSS lab=VSS}
C {nfet_g5v0d10v5.sym} 200 100 0 0 {name=MREF W=20 L=0.5 nf=1 mult=1 model=nfet_g5v0d10v5 spiceprefix=X}
C {lab_pin.sym} 220 70 0 0 {name=l1 lab=VBIAS}
C {lab_pin.sym} 180 100 2 0 {name=l2 lab=VBIAS}
C {lab_pin.sym} 220 130 0 0 {name=l3 lab=VSS}
C {lab_pin.sym} 220 100 0 0 {name=l4 lab=VSS}
