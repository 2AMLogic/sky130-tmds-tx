"""Build isolated, known-bad fixtures for the sky130A PDK decks in KLayout.

    klayout -b -r flow/plant_drc_error.py -rd kind=mr -rd out=mr-control.gds
    klayout -b -r flow/plant_drc_error.py -rd kind=density -rd out=density-control.gds
"""

import pya

layout = pya.Layout()
layout.dbu = 0.001  # Coordinates below are in nm.
top = layout.create_cell("tmds_tx_digital")
boundary = pya.Box(0, 0, 10000, 10000)
top.shapes(layout.layer(235, 4)).insert(boundary)

if kind == "mr":
    # The only met1 pair has a 100 nm gap (the m1.2 minimum is 140 nm).
    shapes = top.shapes(layout.layer(68, 20))
    shapes.insert(pya.Box(1000, 1000, 1300, 1300))
    shapes.insert(pya.Box(1400, 1000, 1700, 1300))
elif kind == "density":
    # Zero clear area on li1 and M1–M5 fires all six whole-die density rules.
    for layer in (67, 68, 69, 70, 71, 72):
        top.shapes(layout.layer(layer, 20)).insert(boundary)
else:
    raise ValueError(f"unknown control kind: {kind}")

options = pya.SaveLayoutOptions()
options.gds2_write_timestamps = False
layout.write(globals()["out"], options)
