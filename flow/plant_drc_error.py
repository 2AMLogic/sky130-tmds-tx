"""Plant one known error in a scratch copy of a layout, for the PDK decks' negative controls.

Runs inside the standalone KLayout application (flow/run_pdk_drc.py):

    klayout -b -r flow/plant_drc_error.py -rd in=IN.gds -rd out=OUT.gds -rd kind=met1-space|li1-density

The input is never modified. Neither output is a layout of this block.
"""

import pya

MET1, LI1, BOUNDARY = (68, 20), (67, 20), (235, 4)
SIZE, GAP, CLEAR = 300, 100, 1000  # nm: square side, planted m1 gap (rule: 140), keep-out

layout = pya.Layout()
layout.read(globals()["in"])
top = layout.top_cell()
assert layout.dbu == 0.001 and top.name == "tmds_tx_digital"


def region(layer):
    return pya.Region(top.begin_shapes_rec(layout.layer(*layer)))


die = region(BOUNDARY).bbox()
if kind == "met1-space":
    # met1 of every datatype, so the pair also stays clear of pins and labels.
    drawn = pya.Region()
    for index in layout.layer_indexes():
        if layout.get_info(index).layer == MET1[0]:
            drawn += pya.Region(top.begin_shapes_rec(index))
    width, height = 2 * SIZE + GAP, SIZE

    def free(x, y):
        window = pya.Box(x - CLEAR, y - CLEAR, x + width + CLEAR, y + height + CLEAR)
        return drawn.interacting(pya.Region(window)).is_empty()

    # First free window on a 1 um raster, else the run fails: nothing is planted blind.
    x, y = next(
        (x, y)
        for y in range(die.bottom + CLEAR, die.top - CLEAR - height, 1000)
        for x in range(die.left + CLEAR, die.right - CLEAR - width, 1000)
        if free(x, y)
    )
    shapes = top.shapes(layout.layer(*MET1))
    for left in (x, x + SIZE + GAP):
        shapes.insert(pya.Box(left, y, left + SIZE, y + SIZE))
    print(f"planted met1-space: gap {GAP} nm, x {x + SIZE}..{x + SIZE + GAP} nm, y {y}..{y + SIZE} nm")
elif kind == "li1-density":
    # A slab over 70 % of the die: clear area under the deck's 0.40 floor.
    slab = pya.Box(die.left, die.bottom, die.right, die.bottom + die.height() * 7 // 10)
    top.shapes(layout.layer(*LI1)).insert(slab)
    print(f"planted li1-density: li1 slab {slab}")
else:
    raise SystemExit(f"unknown kind: {kind}")
layout.write(globals()["out"])
