#!/usr/bin/env python3
"""Generate docs/design/data_dictionary.md and docs/design/erd.png from one schema definition.

Usage (from the repository root):   python3 docs/design/tools/build_design.py
Needs Graphviz ('dot') for the PNG. Logical design only: no Oracle data types or sizes (Phase IV).
"""
import os, subprocess, sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# column = (name, key, required, unique, meaning)   key: "PK", "FK:<TABLE>", "PK,FK:<TABLE>" or ""
# source: R = filled from the raw survey data, S = seeded or entered by the application later
T = {}
def table(name, source, purpose, cols): T[name] = dict(source=source, purpose=purpose, cols=cols)

table("REGION", "R", "Agro-ecological region where a farm is located (lookup).", [
 ("region_id", "PK", "Y", "Y", "Surrogate identifier of the region."),
 ("region_name", "", "Y", "Y", "Name of the region as reported in the survey."),
 ("altitude_class", "", "N", "N", "Lowland or highland class of the region."),
])
table("FARM", "R", "A smallholder farm or household that keeps cows.", [
 ("farm_id", "PK", "Y", "Y", "Surrogate identifier of the farm."),
 ("region_id", "FK:REGION", "Y", "N", "Region where the farm is located."),
 ("farm_code", "", "Y", "Y", "Anonymised farm or household code. No names or phone numbers are stored."),
 ("land_size_ha", "", "N", "N", "Farm land area in hectares."),
 ("herd_size", "", "N", "N", "Number of cattle on the farm."),
])
table("BREED", "R", "Cow breed type (lookup).", [
 ("breed_id", "PK", "Y", "Y", "Surrogate identifier of the breed."),
 ("breed_name", "", "Y", "Y", "Breed or breed type, for example improved or local."),
])
table("LACTATION_STAGE", "R", "Lactation period of a cow (lookup).", [
 ("stage_id", "PK", "Y", "Y", "Surrogate identifier of the lactation stage."),
 ("stage_name", "", "Y", "Y", "Name of the lactation stage, for example early, mid or late."),
])
table("COW", "R", "One lactating cow. This is what one record of the cow-level survey describes.", [
 ("cow_id", "PK", "Y", "Y", "Surrogate identifier of the cow."),
 ("farm_id", "FK:FARM", "Y", "N", "Farm that keeps the cow."),
 ("breed_id", "FK:BREED", "Y", "N", "Breed of the cow."),
 ("stage_id", "FK:LACTATION_STAGE", "N", "N", "Current lactation stage."),
 ("cow_tag", "", "Y", "Y", "Anonymised cow tag or survey record number."),
 ("weight_kg", "", "Y", "N", "Latest body weight in kilograms."),
 ("birth_date", "", "N", "N", "Date of birth, when known."),
])
table("NUTRIENT", "R", "Nutrient that is measured: dry matter, water, crude protein, metabolisable energy (lookup).", [
 ("nutrient_id", "PK", "Y", "Y", "Surrogate identifier of the nutrient."),
 ("nutrient_code", "", "Y", "Y", "Short code: DM, WATER, CP or ME."),
 ("nutrient_name", "", "Y", "N", "Full name of the nutrient."),
 ("unit", "", "Y", "N", "Unit of measure: kg, litre, g or MJ per day."),
])
table("NUTRIENT_REQUIREMENT", "R", "Daily intake and requirement of one nutrient for one cow on one assessment date (junction between COW and NUTRIENT). The gap is requirement minus intake and is calculated, not stored.", [
 ("cow_id", "PK,FK:COW", "Y", "N", "Cow that was assessed."),
 ("nutrient_id", "PK,FK:NUTRIENT", "Y", "N", "Nutrient that was assessed."),
 ("assessed_on", "PK", "Y", "N", "Date of the assessment."),
 ("intake_qty", "", "Y", "N", "Daily amount the cow currently eats."),
 ("requirement_qty", "", "Y", "N", "Daily amount the cow needs."),
])
table("MILK_LOG", "R", "Milk yield of a cow on a date.", [
 ("milk_log_id", "PK", "Y", "Y", "Surrogate identifier of the log entry."),
 ("cow_id", "FK:COW", "Y", "N", "Cow that was milked."),
 ("log_date", "", "Y", "N", "Date of the measurement."),
 ("milk_yield_l", "", "Y", "N", "Milk yield in litres per day."),
])
table("FEED", "S", "A feed resource with its composition, price and stock level.", [
 ("feed_id", "PK", "Y", "Y", "Surrogate identifier of the feed."),
 ("feed_name", "", "Y", "Y", "Name of the feed, for example Napier grass."),
 ("feed_category", "", "N", "N", "Roughage, concentrate or by-product."),
 ("dm_percent", "", "Y", "N", "Dry matter as a percentage of fresh weight."),
 ("cp_percent", "", "Y", "N", "Crude protein as a percentage of dry matter."),
 ("me_mj_per_kg", "", "Y", "N", "Metabolisable energy in MJ per kg of dry matter."),
 ("unit_cost_rwf", "", "Y", "N", "Cost per kg in Rwandan francs."),
 ("stock_kg", "", "Y", "N", "Quantity currently in the store, in kg."),
 ("reorder_level_kg", "", "Y", "N", "Stock level that triggers a low-stock alert."),
])
table("SUPPLIER", "S", "A business that sells feed.", [
 ("supplier_id", "PK", "Y", "Y", "Surrogate identifier of the supplier."),
 ("supplier_name", "", "Y", "Y", "Business name of the supplier."),
 ("contact_phone", "", "N", "N", "Business contact number (a company line, not personal data)."),
])
table("FEED_SUPPLIER", "S", "Which suppliers sell which feeds (many-to-many junction).", [
 ("feed_id", "PK,FK:FEED", "Y", "N", "Feed that is sold."),
 ("supplier_id", "PK,FK:SUPPLIER", "Y", "N", "Supplier that sells it."),
 ("supply_price_rwf", "", "N", "N", "Quoted price per kg from this supplier."),
])
table("PURCHASE_ORDER", "S", "An order of feed placed with one supplier.", [
 ("po_id", "PK", "Y", "Y", "Surrogate identifier of the order."),
 ("supplier_id", "FK:SUPPLIER", "Y", "N", "Supplier receiving the order."),
 ("order_date", "", "Y", "N", "Date the order was placed."),
 ("status", "", "Y", "N", "Placed, Received or Cancelled."),
])
table("PURCHASE_ORDER_ITEM", "S", "A feed line of a purchase order (many-to-many junction between PURCHASE_ORDER and FEED).", [
 ("po_id", "PK,FK:PURCHASE_ORDER", "Y", "N", "Order the line belongs to."),
 ("feed_id", "PK,FK:FEED", "Y", "N", "Feed that is ordered."),
 ("qty_kg", "", "Y", "N", "Quantity ordered in kg."),
 ("unit_price_rwf", "", "Y", "N", "Agreed price per kg."),
])
table("STOCK_MOVEMENT", "S", "Every increase (IN) or decrease (OUT) of feed stock.", [
 ("movement_id", "PK", "Y", "Y", "Surrogate identifier of the movement."),
 ("feed_id", "FK:FEED", "Y", "N", "Feed whose stock changed."),
 ("po_id", "FK:PURCHASE_ORDER", "N", "N", "Purchase order that delivered the stock (IN movements only)."),
 ("movement_type", "", "Y", "N", "IN or OUT."),
 ("qty_kg", "", "Y", "N", "Quantity moved in kg."),
 ("movement_date", "", "Y", "N", "Date of the movement."),
])
table("RATION_PLAN", "S", "A daily feeding plan generated for one cow.", [
 ("plan_id", "PK", "Y", "Y", "Surrogate identifier of the plan."),
 ("cow_id", "FK:COW", "Y", "N", "Cow the plan is for."),
 ("plan_date", "", "Y", "N", "Day the plan applies to."),
 ("status", "", "Y", "N", "Draft, Approved or Rejected."),
])
table("RATION_ITEM", "S", "A feed line of a ration plan (many-to-many junction between RATION_PLAN and FEED).", [
 ("plan_id", "PK,FK:RATION_PLAN", "Y", "N", "Plan the line belongs to."),
 ("feed_id", "PK,FK:FEED", "Y", "N", "Feed in the ration."),
 ("qty_kg", "", "Y", "N", "Planned quantity per cow per day in kg."),
])
table("FEEDING_LOG", "S", "What a cow was actually fed.", [
 ("feeding_id", "PK", "Y", "Y", "Surrogate identifier of the feeding record."),
 ("cow_id", "FK:COW", "Y", "N", "Cow that was fed."),
 ("feed_id", "FK:FEED", "Y", "N", "Feed that was given."),
 ("plan_id", "FK:RATION_PLAN", "N", "N", "Plan being followed, if any."),
 ("fed_at", "", "Y", "N", "Date and time of feeding."),
 ("kg_given", "", "Y", "N", "Actual quantity given in kg."),
])
table("ALERT", "S", "Low-stock alert raised for a feed.", [
 ("alert_id", "PK", "Y", "Y", "Surrogate identifier of the alert."),
 ("feed_id", "FK:FEED", "Y", "N", "Feed that is running low."),
 ("alert_date", "", "Y", "N", "Date the alert was raised."),
 ("shortfall_kg", "", "Y", "N", "How far stock is below what is needed."),
 ("status", "", "Y", "N", "Open or Closed."),
])
table("HOLIDAY", "S", "Public holidays used by the restriction trigger (no edits to master data on those days).", [
 ("holiday_date", "PK", "Y", "Y", "Date of the holiday."),
 ("holiday_name", "", "Y", "N", "Name of the holiday."),
])
table("AUDIT_LOG", "S", "Standalone log written by triggers for every stock change. Not linked by foreign keys so it survives deletes.", [
 ("audit_id", "PK", "Y", "Y", "Surrogate identifier of the audit entry."),
 ("table_name", "", "Y", "N", "Table that was changed."),
 ("record_key", "", "Y", "N", "Key of the changed row, kept as text."),
 ("action", "", "Y", "N", "INSERT, UPDATE or DELETE."),
 ("old_value", "", "N", "N", "Value before the change."),
 ("new_value", "", "N", "N", "Value after the change."),
 ("changed_by", "", "Y", "N", "Database user who made the change."),
 ("changed_at", "", "Y", "N", "Date and time of the change."),
])
table("ERROR_LOG", "S", "Standalone log of errors and denied actions raised by PL/SQL.", [
 ("error_id", "PK", "Y", "Y", "Surrogate identifier of the error entry."),
 ("error_time", "", "Y", "N", "Date and time of the error."),
 ("username", "", "Y", "N", "User who caused the error."),
 ("message", "", "Y", "N", "Error text."),
])

# relationships: (parent, child, parent_side, child_side, sentence)
# parent_side / child_side: 1 = exactly one, 01 = zero or one, 0N = zero or many, 1N = one or many
R = [
 ("REGION","FARM","1","0N","A farm is in exactly one region; a region has zero or many farms."),
 ("FARM","COW","1","0N","A cow belongs to exactly one farm; a farm has zero or many cows."),
 ("BREED","COW","1","0N","A cow has exactly one breed; a breed applies to zero or many cows."),
 ("LACTATION_STAGE","COW","01","0N","A cow has zero or one current lactation stage; a stage applies to zero or many cows."),
 ("COW","MILK_LOG","1","0N","A milk log row is for exactly one cow; a cow has zero or many milk logs."),
 ("COW","NUTRIENT_REQUIREMENT","1","0N","An assessment row is for exactly one cow; a cow has zero or many assessment rows."),
 ("NUTRIENT","NUTRIENT_REQUIREMENT","1","0N","An assessment row is for exactly one nutrient; a nutrient appears in zero or many rows. (Resolves COW M:N NUTRIENT.)"),
 ("COW","RATION_PLAN","1","0N","A plan is for exactly one cow; a cow has zero or many plans."),
 ("RATION_PLAN","RATION_ITEM","1","1N","A plan has one or many items; an item belongs to exactly one plan."),
 ("FEED","RATION_ITEM","1","0N","An item uses exactly one feed; a feed appears in zero or many items. (Resolves RATION_PLAN M:N FEED.)"),
 ("COW","FEEDING_LOG","1","0N","A feeding record is for exactly one cow; a cow has zero or many records."),
 ("FEED","FEEDING_LOG","1","0N","A feeding record uses exactly one feed; a feed appears in zero or many records."),
 ("RATION_PLAN","FEEDING_LOG","01","0N","A feeding record follows zero or one plan; a plan is followed by zero or many records."),
 ("FEED","FEED_SUPPLIER","1","0N","A supply row is for exactly one feed; a feed has zero or many supply rows."),
 ("SUPPLIER","FEED_SUPPLIER","1","0N","A supply row is for exactly one supplier; a supplier has zero or many supply rows. (Resolves FEED M:N SUPPLIER.)"),
 ("SUPPLIER","PURCHASE_ORDER","1","0N","An order goes to exactly one supplier; a supplier has zero or many orders."),
 ("PURCHASE_ORDER","PURCHASE_ORDER_ITEM","1","1N","An order has one or many lines; a line belongs to exactly one order."),
 ("FEED","PURCHASE_ORDER_ITEM","1","0N","A line orders exactly one feed; a feed appears on zero or many lines. (Resolves PURCHASE_ORDER M:N FEED.)"),
 ("FEED","STOCK_MOVEMENT","1","0N","A movement changes exactly one feed; a feed has zero or many movements."),
 ("PURCHASE_ORDER","STOCK_MOVEMENT","01","0N","A movement comes from zero or one order; an order causes zero or many movements."),
 ("FEED","ALERT","1","0N","An alert is for exactly one feed; a feed has zero or many alerts."),
]
PARENT = {"1":"teetee", "01":"teeodot"}      # symbol drawn at the parent end
CHILD  = {"0N":"crowodot", "1N":"crowtee"}   # symbol drawn at the child end
WORD = {"1":"exactly one","01":"zero or one","0N":"zero or many","1N":"one or many"}

def md_dictionary():
    L = ["# Data Dictionary (logical design)", "",
         "**Project:** Domestic Animal Ration Calculator (rationCalc) · **Student:** Umumararungu Kethia (27845) · **Group:** D", "",
         "This is the logical design only: Oracle data types and sizes are added in Phase IV. "
         "Every table is in Third Normal Form (see `normalization.md`). Notation: crow's foot (`erd.png`).", "",
         f"**{len(T)} tables.** *Source* shows where the rows come from: **Raw** = loaded from the raw survey data; "
         "**App** = created by the application or seeded in later phases (the survey has no feed stock, orders or logs).", "",
         "Key legend: **PK** primary key · **FK** foreign key · Required = NOT NULL · Unique = no duplicates allowed.", "",
         "## Tables at a glance", "", "| Table | Source | Purpose |", "|---|---|---|"]
    for n, t in T.items():
        L.append(f"| `{n}` | {'Raw' if t['source']=='R' else 'App'} | {t['purpose']} |")
    L += ["", "## Relationships", "", "| Parent | Child | Parent side | Child side | Meaning |", "|---|---|---|---|---|"]
    for p, c, ps, cs, s in R:
        L.append(f"| `{p}` | `{c}` | {WORD[ps]} | {WORD[cs]} | {s} |")
    L += ["", "Many-to-many relationships resolved with junction tables: `NUTRIENT_REQUIREMENT` (COW–NUTRIENT), "
          "`RATION_ITEM` (RATION_PLAN–FEED), `FEED_SUPPLIER` (FEED–SUPPLIER), `PURCHASE_ORDER_ITEM` (PURCHASE_ORDER–FEED).", ""]
    for n, t in T.items():
        L += [f"## {n}", "", t["purpose"], "", "| Column | Key | Required | Unique | Meaning |", "|---|---|---|---|---|"]
        for c, k, rq, uq, m in t["cols"]:
            key = k.replace("FK:", "FK → ").replace(",", ", ")
            if k == "PK,FK:" + k.split("FK:")[-1]: pass
            L.append(f"| `{c}` | {key} | {'Yes' if rq=='Y' else 'No'} | {'Yes' if uq=='Y' else 'No'} | {m} |")
        pk = [c for c, k, *_ in t["cols"] if k.startswith("PK")]
        if len(pk) > 1: L += ["", f"Composite primary key: ({', '.join(pk)})."]
        L.append("")
    return "\n".join(L)

def dot():
    D = ['digraph ERD {', 'graph [rankdir=LR, splines=true, nodesep=0.45, ranksep=1.1, fontname="Helvetica", pad=0.3, '
         'label="Logical ERD (crow\'s foot) - Domestic Animal Ration Calculator - Umumararungu Kethia 27845, Group D", labelloc=t, fontsize=20];',
         'node [shape=plaintext, fontname="Helvetica", fontsize=11];', 'edge [dir=both, arrowsize=1.0, color="#455a64"];']
    for n, t in T.items():
        head = "#2e7d32" if t["source"] == "R" else "#37474f"
        rows = [f'<TR><TD COLSPAN="2" BGCOLOR="{head}"><FONT COLOR="white"><B>{n}</B></FONT></TD></TR>']
        for c, k, rq, uq, m in t["cols"]:
            tag = "PK" if k.startswith("PK") else ""
            if "FK:" in k: tag = (tag + ",FK") if tag else "FK"
            if uq == "Y" and not tag: tag = "UQ"
            nm = f"<B>{c}</B>" if k.startswith("PK") else c
            if rq == "N": nm = f"<I>{c}</I>"
            rows.append(f'<TR><TD ALIGN="LEFT">{nm}</TD><TD ALIGN="RIGHT"><FONT POINT-SIZE="9" COLOR="#607d8b">{tag or "&nbsp;"}</FONT></TD></TR>')
        D.append(f'"{n}" [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" BGCOLOR="white">{"".join(rows)}</TABLE>>];')
    for p, c, ps, cs, s in R:
        D.append(f'"{p}" -> "{c}" [arrowtail={PARENT[ps]}, arrowhead={CHILD[cs]}];')
    # legend
    D.append('legend [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" BGCOLOR="#fafafa">'
             '<TR><TD ALIGN="LEFT"><B>Legend</B></TD></TR>'
             '<TR><TD ALIGN="LEFT"><FONT COLOR="#2e7d32"><B>Green header</B></FONT> = filled from raw survey data</TD></TR>'
             '<TR><TD ALIGN="LEFT"><FONT COLOR="#37474f"><B>Grey header</B></FONT> = created by the application</TD></TR>'
             '<TR><TD ALIGN="LEFT">Bold = primary key · <I>Italic</I> = optional column</TD></TR>'
             '<TR><TD ALIGN="LEFT">Two bars = exactly one · bar + circle = zero or one</TD></TR>'
             '<TR><TD ALIGN="LEFT">Crow + circle = zero or many · crow + bar = one or many</TD></TR>'
             '<TR><TD ALIGN="LEFT">AUDIT_LOG, ERROR_LOG, HOLIDAY have no foreign keys (by design)</TD></TR></TABLE>>];')
    D.append("}")
    return "\n".join(D)

if __name__ == "__main__":
    with open(os.path.join(OUT, "data_dictionary.md"), "w") as f: f.write(md_dictionary() + "\n")
    src = os.path.join(OUT, "erd.dot")
    with open(src, "w") as f: f.write(dot())
    subprocess.run(["dot", "-Tpng", "-Gdpi=130", src, "-o", os.path.join(OUT, "erd.png")], check=True)
    print("wrote data_dictionary.md, erd.dot and erd.png;", len(T), "tables,", len(R), "relationships")
