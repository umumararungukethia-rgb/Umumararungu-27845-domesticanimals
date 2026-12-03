# Diagram Build Guide – draw it yourself in draw.io

The brief requires you to draw the diagram **shape by shape** in draw.io, Lucidchart or Canva. Do not import diagram code or an AI-generated image. This guide is only your plan, so build the shapes by hand. The instructor may ask you to open and edit the file at your defence.

## 1. Set up (about 5 minutes)
1. Open https://app.diagrams.net and choose **Create new diagram → Blank**. Name it `business_process_ration`.
2. Turn on the BPMN shape library: **More Shapes (bottom left) → tick "BPMN General"**.
3. Drag a **Pool / Swimlane (horizontal)** from the *General* or *BPMN* library. Make **5 lanes** and stack them top to bottom.

| Lane | Who |
|---|---|
| 1 | Farm Worker |
| 2 | Farm Manager |
| 3 | Ration System (APEX app + PL/SQL + Oracle database) |
| 4 | Store Keeper |
| 5 | Feed Supplier (external) |

## 2. Shapes to place (left to right)
Use rounded rectangles for tasks, circles for events and diamonds for decisions.

**Start and main flow**
| ID | Shape | Lane | Text | Data tag |
|---|---|---|---|---|
| S1 | Start event (thin circle) | 1 | Milking day begins | |
| A1 | Task | 1 | Weigh cow, record milk yield | **C/U** |
| A2 | Task | 1 | Submit data in APEX form | **C** |
| A3 | Task | 3 | Validate cow and input | **R** |
| D1 | Diamond (X) | 3 | Cow and data valid? | |
| A3b | Task | 3 | Reject input, log error | **C** |
| A3c | Task | 2 | Register or correct cow record | **C/U** |
| A4 | Task | 3 | Calculate nutrient requirement | **R** |
| A5 | Task | 3 | Select feeds, compute ration | **R** |
| D2 | Diamond (X) | 3 | Stock enough for all feeds? | |
| A12 | Task | 3 | Generate feeding plan | **C** |
| A13 | Task | 2 | Review and approve plan | **R/U** |
| D3 | Diamond (X) | 2 | Plan approved? | |
| A13b | Task | 2 | Adjust target | **U** |
| A14 | Task | 3 | Reserve and deduct stock | **U/C** |
| A15 | Task | 1 | Mix feed, feed cows, record actual amount | **C** |
| E1 | End event (thick circle) | 1 | Cows fed | |

**Low-stock path**
| ID | Shape | Lane | Text | Data tag |
|---|---|---|---|---|
| A7 | Task | 3 | Raise low-stock alert | **C** |
| A8 | Task | 4 | Check substitute or reorder | **R** |
| D4 | Diamond (X) | 4 | Substitute feed available? | |
| A9 | Task | 4 | Place purchase order | **C** |
| A10 | Task | 5 | Deliver feed | |
| A11 | Task | 4 | Receive delivery, record stock | **C/U** |

**Monthly management path** (second start event, a timer)
| ID | Shape | Lane | Text | Data tag |
|---|---|---|---|---|
| S2 | Start event with timer icon | 2 | Month end | |
| M1 | Task | 2 | Review dashboard and monthly report | **R** |
| M2 | Task | 3 | Archive logs older than 24 months | **D** |
| E2 | End event | 3 | Month closed | |

## 3. Arrows (sequence flows)
Use solid arrows within a lane or across lanes. Write the label on the arrow after each diamond.

- S1 → A1 → A2 → A3 → D1
- D1 **No** → A3b → A3c → A1 (loop back so the data is re-entered)
- D1 **Yes** → A4 → A5 → D2
- D2 **Yes** → A12 → A13 → D3
- D3 **No** → A13b → A4 (recalculate)
- D3 **Yes** → A14 → A15 → E1
- D2 **No** → A7 → A8 → D4
- D4 **Yes** → A5 (recompute with the substitute feed)
- D4 **No** → A9 → A10 → A11 → A5 (recompute with the new stock)
- S2 → M1 → M2 → E2

**Information flows.** Add *dashed* arrows (Edit style → dashed) to show data moving between lanes. Suggested ones:
- A2 → A3 labelled "weight, yield"
- A12 → A13 labelled "feeding plan"
- A7 → A8 labelled "alert"
- A9 → A10 labelled "purchase order"
- A10 → A11 labelled "delivery note"

## 4. Mark the data activities
Draw a small **data store** shape (cylinder, from the *General* or *Flowchart* library) in lane 3 labelled "Oracle database". Next to each task, add the tag from the tables above in a small rounded label, for example `C: MILK_LOG`. Use one colour per type and add a **legend box** in a corner:

| Colour | Meaning |
|---|---|
| Green | C – creates a record |
| Blue | R – retrieves information |
| Orange | U – updates a record |
| Red | D – deletes or archives |

The table behind each tag is in [`data_activities.md`](data_activities.md).

## 5. Publish and test
1. **File → Publish → Link…** and tick the option that lets anyone with the link view it. Copy the link.
2. Open the link in an **incognito window** and check that it opens without a sign-in.
3. Paste the link and the tool name into the README (Phase I section).
4. **File → Export as → PDF** and save it as `docs/business_process/business_process_diagram.pdf`.
5. Keep the editable file in your draw.io account (or save the `.drawio` file next to the PDF).

## 6. Check before you submit
- [ ] Start and end events exist, and each path ends in an end event
- [ ] Every decision has two labelled outgoing arrows
- [ ] Every task sits in the lane of the actor who does it
- [ ] Every task that touches data has a C, R, U or D tag
- [ ] There is a legend
- [ ] The published link works in incognito
- [ ] You can explain every shape if the instructor asks
