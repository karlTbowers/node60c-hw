---
title: Node60 Compact
description: What changes from Node60, the connectors and stackup found for it, and what is still undecided.
---

Node60 Compact is Node60's circuit on a smaller board. Started 2026-12-19 from `node60-hw` commit `d8f96d9`. The other pages on this site are still Node60's.

## What the user asked for (2026-12-19)

| | Node60 | Node60 Compact |
|---|---|---|
| Outputs | six 2-pin AT13-2P-BM04 (J904 to J909) | one 12-pin connector of the same kind |
| 10BASE-T1S | two 2-pin ATM13-2P-BM04 (J903, J912) | one 4-pin connector of the same kind |
| Power entry | two battery and two ground terminals, SurLok Plus, two busbars | one battery and one ground, for ring terminals; not RADLOK or SurLok |
| Layers | 6 | 8, new stackup |
| Connector placement | north edge, south edge and lid | 12-pin and 4-pin on one wall; power through the lid |
| Rest of the schematic | | unchanged |

The user accepted the 12-pin and 4-pin connectors proposed below on 2026-12-20 ("the output and T1S proposed connectors are good") and said the power terminals connect from the top down.

## Signal connectors: accepted 2026-12-20

Both are the same Amphenol Sine BoardLock family and the same version (tin, potted) as Node60's parts. Ratings and dimensions are from Amphenol's drawings C-AT13-12PX-BMXX and C-ATM13-4P-BMXX, both rev. A2.

| | AT13-12PA-BM04 | ATM13-4P-BM04 |
|---|---|---|
| For | six outputs | 10BASE-T1S in and through |
| Contact rating | 13 A, −55 to +125 °C | 7.5 A, −55 to +125 °C |
| Sealing | IP67 mated | IP67 mated |
| Width along the board edge | 59.2 mm | 40.7 mm |
| Height of the flange | 35.3 mm | 33.1 mm |
| Mates | AT06-12S, key A | ATM06-4S |
| DigiKey, observed 2026-12-19 | $17.49 @1, 97 in stock | $11.50 @1, 99 in stock |
| Mouser, observed 2026-12-19 | $17.13 @1, 61 in stock | $10.37 @1, 148 in stock |

Node60's six output connectors alone need about 224 mm of edge (six at a 37.3 mm pitch).

**Alternates.** AT13-12PA-BM03 is the same part without potting (DigiKey $10.95, 1,153 in stock). TE's DT13-12PA is the part Amphenol's drawing names as its reference; its board layout has not been compared.

**Heat in the 12-pin connector.** At the 10 A target all twelve contacts carry 10 A at once: six outputs and six returns. Amphenol's drawing gives 13 A and no derating curve. DEUTSCH's DT Series Technical Manual (p. 3, a distributor's copy) says "Current rating all contacts" at 125 °C with no derating, 13 A for DT. That is the maker of the original, not Amphenol, so a temperature-rise test with all twelve contacts loaded is still needed. 14 AWG wire is the largest the contacts take.

**Proposed pins** (the nets are Node60's; only the connector changes):

| 12-pin | Net | | 12-pin | Net |
|---|---|---|---|---|
| 1 | OUT1 | | 12 | GND, return 1 |
| 2 | OUT2 | | 11 | GND, return 2 |
| 3 | OUT3 | | 10 | GND, return 3 |
| 4 | OUT4 | | 9 | GND, return 4 |
| 5 | OUT5 | | 8 | GND, return 5 |
| 6 | OUT6 | | 7 | GND, return 6 |

Each output sits opposite its own return. On the board pins 1 to 6 are the row further from the flange, so the output pours reach them without crossing the ground row.

For the 4-pin connector, one pair is the bus in and the other the bus through, as J903 and J912 are today. Which pins form each pair is not proposed yet: it depends on the mating face and the twisted pairs in the plug.

## Stackup: proposed, not decided

**JLCPCB JLC082012-1080:** 8 layers, 2.0 mm, 1 oz outer and 2 oz inner copper. It is the only stackup JLCPCB offers for that combination. The layer table is on the [PCB stackup page](../pcb-fabrication/), read again on 2026-12-19 and unchanged as far as the sixth layer.

- The prepreg under each outer layer is the same as on Node60 (1080 × 2, 0.1375 mm), so the T1S pair's track width and gap can carry over.
- Six 2 oz inner layers against Node60's four.
- **The laminate has to change.** With these settings JLCPCB's form does not offer Node60's NP-175F. It offers FR4 TG155, FR4 TG170 and Shengyi S1000-2M.

Quotes from JLCPCB's form on 2026-12-19, five boards at **160 × 110 mm, an earlier placeholder, larger than the mock-up's board below**, ENIG, 0.2 mm filled and capped vias, before shipping: **$370.86 with S1000-2M**, $329.37 with FR4 TG155. Node60 was $228.20.

1.6 mm is JLC081612-1080. Its outer prepreg is thicker (0.2275 mm), so the T1S pair would need new dimensions. It was not quoted again.

## Power entry: proposed, not decided

On 2026-12-20 the user clarified the layout: the 12-pin and 4-pin connectors share one wall, and **the two power terminals come down through the lid**, as on Node60. The wall connectors set the height, the lid should stay roughly flat, and the terminal has to mate with a terminal on the board. A mock-up of the case was built to compare terminals on that (`mechanical/compact-mockup/`, README there).

**The height.** The 12-pin connector stands 35.5 mm above the board and the 4-pin 34.6 mm (Amphenol's drawings). With 1 mm of clearance and a 4 mm lid, the lid's inside is 36.5 mm above the board and its outside 40.5 mm.

| | A. Rebling Top Seal 250 A (Top250-P-R / -B) | B. Rebling LFT 250 A | C. Renhotec RHT-FM8M6-3547E-200A-C |
|---|---|---|---|
| Fixed to | the board; the lid drops over it and is screwed down onto its gasket | the lid | the lid |
| Reaches | 20.8 mm below its sealing face | to 15.4 mm above the board | tab ends 10.5 mm above the board under a flat lid |
| Board terminal | Würth 7461099, M8 thread, 13.5 mm tall | none; custom 15.4 mm copper spacer and a bolt up through the board | Würth 7461106, right-angle M6, 12.0 mm up |
| Heights | 13.5 + 1.0 washer + 20.8 + 1.2 gasket (1.5 mm before squeezing) = 36.5 mm | does not reach | needs the lid sunk 6 mm round each terminal |
| Lid | flat | flat | two pockets |
| Case pieces | case and lid | case and removable floor | case, lid and back panel, since the screw is sideways |
| Above the lid, without the cable | 6.2 mm | 7.1 mm | 33 mm with its hood |
| Published | 250 A with at most 30 °C rise, −40 to +125 °C, IP68 with gasket 821A1951 | the same, with O-ring 700A1799 | 200 A, −40 to +125 °C; no seal rating, temperature rise or torque |

**Proposed: A, the Top Seal.** Rebling made it for this order of assembly: terminal first, lid after. It mates with a stock Würth part (7461099: 250 A at 20 °C, 9 N·m, −55 to +150 °C, board 1.6 to 3.2 mm; $5.37, 4,616 at DigiKey and 1,273 at Mouser, observed 2026-12-20) through an M8 stud and a washer about 1 mm thick. This replaces the Renhotec proposal of 2026-12-19, which assumed the terminals sat on the connector wall.

Also looked at: Rebling SIP (same reach as the LFT), SFT (stops 23.7 mm above the board), TFT (100 A, M5, stops 28.8 mm above).

**To prove or settle for A:**

- **Angle.** The terminal has a 30° slot for its lid screws, so it must stop within 15° of square when tight. On an M8 thread 0.1 mm of washer is 29° of turn.
- **Lid holes.** Rebling's hole is 34.5 mm for a 34.2 mm body (scaled off the drawing). Two terminals on one board probably need more room than that.
- **Load on the press-fit pins** from cable pull, tightening and heat cycles, and whether the stud needs locking (Rebling warns against thread-locking fluids near its plastic).
- **Supply.** No price or stock found for the Top Seal; Rebling sells by quote. Würth's data sheet excludes vehicles without its agreement.
- **A cover** for the battery terminal, which is always live. Rebling's rigid covers are rated to +125 °C, the flexible ones only to +90 °C.

**The mock-up's case** is 133.7 × 133.0 × 52.7 mm outside, about half Node60's area. Its 110 × 95 mm board is a placeholder: it holds the connectors and terminals, and no other part has been placed. Depth includes 15.1 mm behind the board so it can slide forward through the connector wall. The 11 mm walls, 4 mm floor and lid, and 6.2 mm under the board are assumptions from Node60. No parts overlap, and the board's way in and the lid's way down are clear. The plugs were not checked against the 11 mm wall.

## Consequences to settle

- **No battery pass-through.** Node60 can feed a second node through its other terminal pair (DEC-016, REQ-NET-001). With one pair, Compact can't, unless two ring terminals share a stud. The T1S pass-through stays.
- **Busbars BB901 and BB902** joined the two terminal pairs, so they go with them.
- **The second T1S ESD pair (D503, D504)** was added so each T1S connector had its own. Both pairs stay, because the rest of the schematic is to stay the same. With one connector one pair might be enough, which would also take capacitance off the line.
- **Heat.** The same losses leave through a smaller board and case. Node60's 10 A rating is already unproven (GATE-THM-01), and Compact makes it harder.
- **Outline.** Not set. The two wall connectors need about 104 mm of width side by side, and the terminals sit behind them. The mock-up uses 110 × 95 mm.

## Not done yet

1. Archiving the new data sheets in the private vendor-docs repo.
2. Library parts for the new connectors (symbol, footprint, 3D model), through the library's `add-part` process.
3. Renaming the KiCad project from `node60` to `node60c`, as the handbook asks.
4. The connectors sheet: the swap itself, then a netlist comparison with Node60 to prove nothing else changed.
5. Decision records, once the user has chosen.
6. The outline, placement and routing, then the enclosure.
