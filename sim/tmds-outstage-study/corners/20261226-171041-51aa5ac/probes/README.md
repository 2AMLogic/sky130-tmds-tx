# Local single-corner debug probes (not the comparison set)

One `klt sim <probe> --backend local` per directory: a single corner of the
same request as the batch member of the same name (the same body, stimulus
and measurement definitions, regenerated from the committed
`sim/tmds_outstage_study.py`; the netlist closure is in each `report.json`).
They are the development probes that sized and checked the candidate cells,
re-run from the committed requests and kept because the fleet's capacity
refusals (see the record's Provenance) delayed the 28-corner runs.

A probe is one corner of one state and is not evidence for the comparison
set; the batch reports under `../batch*/` are. Two corners are probed: the
active state at tt, 27 C, 1.80/3.30 V, and the disabled state at sf, -40 C,
1.98/3.465 V (the corner of the adopted design's worst disabled thin-oxide
peak).
