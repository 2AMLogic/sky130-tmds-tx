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

C {ipin.sym} -140 -60 0 0 {name=pGP lab=GP}
C {ipin.sym} -140 -100 0 0 {name=pGN lab=GN}
C {ipin.sym} -140 -140 0 0 {name=pVBIAS lab=VBIAS}
C {iopin.sym} 60 -60 0 0 {name=pOUTP lab=OUTP}
C {iopin.sym} 60 -100 0 0 {name=pOUTN lab=OUTN}
C {iopin.sym} 60 -140 0 0 {name=pVSS lab=VSS}
C {nfet_20v0_iso.sym} 200 100 0 0 {name=MOP W=720 L=1.5 mult=2 model=nfet_20v0_iso spiceprefix=X}
C {lab_pin.sym} 220 70 0 0 {name=l1 lab=OUTP}
C {lab_pin.sym} 180 100 2 0 {name=l2 lab=GP}
C {lab_pin.sym} 220 130 0 0 {name=l3 lab=tp}
C {lab_pin.sym} 220 100 0 0 {name=l4 lab=tp}
C {lab_pin.sym} 190 120 2 0 {name=l5 lab=VSS}
C {nfet_01v8.sym} 200 200 0 0 {name=MTP W=20 L=0.5 nf=2 mult=85 model=nfet_01v8 spiceprefix=X}
C {lab_pin.sym} 220 170 0 0 {name=l1 lab=tp}
C {lab_pin.sym} 180 200 2 0 {name=l2 lab=VBIAS}
C {lab_pin.sym} 220 230 0 0 {name=l3 lab=VSS}
C {lab_pin.sym} 220 200 0 0 {name=l4 lab=VSS}
C {nfet_20v0_iso.sym} 400 100 0 0 {name=MON W=720 L=1.5 mult=2 model=nfet_20v0_iso spiceprefix=X}
C {lab_pin.sym} 420 70 0 0 {name=l1 lab=OUTN}
C {lab_pin.sym} 380 100 2 0 {name=l2 lab=GN}
C {lab_pin.sym} 420 130 0 0 {name=l3 lab=tn}
C {lab_pin.sym} 420 100 0 0 {name=l4 lab=tn}
C {lab_pin.sym} 390 120 2 0 {name=l5 lab=VSS}
C {nfet_01v8.sym} 400 200 0 0 {name=MTN W=20 L=0.5 nf=2 mult=85 model=nfet_01v8 spiceprefix=X}
C {lab_pin.sym} 420 170 0 0 {name=l1 lab=tn}
C {lab_pin.sym} 380 200 2 0 {name=l2 lab=VBIAS}
C {lab_pin.sym} 420 230 0 0 {name=l3 lab=VSS}
C {lab_pin.sym} 420 200 0 0 {name=l4 lab=VSS}
