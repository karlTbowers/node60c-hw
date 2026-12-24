# Node60 Compact: case mock-up (2026-12-20)

A size-and-fit study for choosing the power terminals: they come down through the lid, and the 12-pin connector sets
how high the lid is. Not an enclosure design, and separate from everything else in `mechanical/`, which is Node60's.

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd mechanical/compact-mockup/mockup.py
    python3 mechanical/compact-mockup/make_page.py

`mockup.py` builds three options from plain shapes, checks every pair of parts for overlap, and for option A also the
board going in and the lid coming down. It writes `build/option-{A,B,C}.step` and the data for the page;
`make_page.py` fills `page.html` with it. `build/node60-compact-case.html` (the 3D page, self-contained) and the three STEP files are committed so the mock-up can be opened without FreeCAD; re-run both scripts and commit them after a change. `build/mockup.json` is not committed. The results are on the docs site's Compact page.

Dimensions: Amphenol C-AT13-12PX-BMXX and C-ATM13-4P-BMXX rev. A2; Rebling Top250-P-x ver 20251202, LFT-x-x ver
20260129 and its Terminal Selection Guide; Würth 7461099 and 7461106; Renhotec RHT-FM8M6-3547E-200A-C. Not on a
drawing, so estimated or scaled off it: the Renhotec cross hole's height (7.5 mm from the tab's end), the connectors'
inner shapes, the Top Seal's hexagon and plate thicknesses, the LFT's nut, the hood's inside.
Board outline, walls, floor and lid are assumptions, at the top of `mockup.py`.
