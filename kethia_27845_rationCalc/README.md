# Domestic Animal Ration Calculator (Cow)
### A ration-gap and feed inventory database for Rwandan smallholder dairy farms (Oracle PL/SQL capstone)

**Student:** Umumararungu Kethia · **ID:** 27845 · **Group:** D
**Course:** INSY 8311 – Database Development with PL/SQL · **Instructor:** Eric Maniraguha
**Academic year:** 2026–2027, Semester I

---

## Phase 0 – Research, Data Source and Project Proposal

### Problem statement
About 94% of Rwanda's dairy animals are zero-grazed, with productivity of roughly 3.5 kg per head per day (MINAGRI, 2024). The same strategy lists insufficient feed in quantity and quality as a major weakness. Survey data on 111 smallholder cows reports daily shortfalls in dry matter, protein and energy against what the cows need (Umunezero, 2024). Feed quality also differs between districts (Mutimura et al., 2015). Farmers and technicians calculate rations by hand or by guess, and they rarely check them against what is in the feed store. This causes underfeeding, wasted feed and unplanned stock-outs.

### Objectives
**Main objective:** Build an Oracle PL/SQL database that calculates each cow's daily ration from real Rwandan data, checks it against feed stock, and keeps an auditable record of every feeding and stock change.

**Specific objectives**
1. Model herd, breed, farm, milk, feed and stock data in 3NF using the Rwandan survey data.
2. Calculate each cow's dry matter, energy and protein requirement and the ration gap with PL/SQL functions.
3. Generate a feeding plan and block any plan that the stock cannot supply, using procedures and triggers.
4. Log every stock change and denied action in an audit log.
5. Provide an Oracle APEX app so a farm manager can use the system without SQL.

### Data source
Real, open survey data from Mendeley Data under CC BY 4.0: a cow-level dataset (111 lactating cows) and a household-level dataset (393 households). Details, links and licence are in [`data/README.md`](data/README.md).

### Innovation
**Option: User interface. Tool: Oracle APEX.** A farm manager enters a cow's weight and milk yield, the app calls the PL/SQL procedure `ration_pkg.generate_plan`, and the app displays the plan, the stock check and low-stock alerts. All business rules stay in PL/SQL procedures and triggers. The app only calls and displays them.

### Planned tables (about 15, in 3NF)
`FARM`, `BREED`, `COW`, `MILK_LOG`, `FEED`, `NUTRIENT_REQUIREMENT`, `RATION_PLAN`, `RATION_ITEM`, `FEEDING_LOG`, `STOCK_MOVEMENT`, `SUPPLIER`, `PURCHASE_ORDER`, `ALERT`, `HOLIDAY`, `AUDIT_LOG`, `ERROR_LOG`

### Planned PL/SQL features
| Feature | Where it is used |
|---|---|
| Functions | `calc_requirement(cow_id)` returns the cow's daily dry matter, energy and protein need. `ration_cost(plan_id)` returns the cost of a plan. |
| Procedures | `record_milk_yield`, `generate_plan` (builds the ration from available feeds) and `receive_stock` (adds delivered feed). |
| Explicit cursors | Loop over all milking cows each morning to build plans. Loop over feeds below their reorder level to raise alerts. |
| Package | `ration_pkg` groups the calculation, plan and stock procedures so the APEX app has one entry point. |
| Exceptions | `stock_too_low`, `cow_not_found` and `invalid_weight` are raised and written to `ERROR_LOG`. |
| Triggers | A trigger blocks a ration item when stock is too low. A compound trigger writes every `FEED` stock change to `AUDIT_LOG`. A restriction-rule trigger blocks edits to feed prices and master data on weekends and public holidays from the `HOLIDAY` table. |
| Window functions | Rank cows by yield gap and show the 7-day milk trend per cow. |

### References (APA)
See [`docs/research/research_log.md`](docs/research/research_log.md) for the full log of 10 sources, including APA citations and links. The proposal and slides use these:

- Hanigan, M., & Prestegaard-Wilson, J. (2022, November 23). Notable changes to the NASEM dairy nutrient requirements software. *AgProud*. https://www.agproud.com/articles/56402-notable-changes-to-the-nasem-dairy-nutrient-requirements-software
- Kabir, M. A., Sultana, N., Al Noman, A., Hossain, S. M. J., Miraz, M. F. H., & Deb, G. K. (2022). FeedMaster: A least-cost feed formulation app for minimizing the cost and maximizing milk yield. *Journal of Advanced Veterinary and Animal Research, 9*(3), 374–382. https://doi.org/10.5455/javar.2022.i605
- Ministry of Agriculture and Animal Resources. (2024). *Livestock Development Strategy 2024–2029*. Government of Rwanda.
- Mutimura, M., Ebong, C., Rao, I. M., et al. (2015). Nutritional values of available ruminant feed resources in smallholder dairy farms in Rwanda. *Tropical Animal Health and Production, 47*(6), 1131–1137. https://doi.org/10.1007/s11250-015-0839-y
- Mutimura, M. (2026). *Scenario analysis of crop-livestock integration system ... in Rwanda* (V1) [Data set]. Mendeley Data. https://doi.org/10.17632/9kmk9ww9g9.1
- Oracle. (2024). *Database PL/SQL language reference, Release 21*, Chapter 10. https://docs.oracle.com/en/database/oracle/oracle-database/21/lnpls/plsql-triggers.html
- Umunezero, O. (2024). *Energy and protein gap analysis in dairy cows kept under fodder based diet with cut and carry feeding system* (V1) [Data set]. Mendeley Data. https://doi.org/10.17632/gfr8csprwf.1

### Phase 0 files
| Deliverable | File |
|---|---|
| Research log | `docs/research/research_log.md` |
| Proposal (2 pages) | `docs/proposal/proposal.pdf` (and `.docx`) |
| Presentation (12 slides) | `docs/presentation/presentation.pptx` |
| Data source | `data/README.md` |

---

## Phase I – Business Process Modeling

**Selected business process:** *Daily ration calculation and feeding* on a smallholder dairy farm. A worker records each cow's weight and milk yield, the system calculates the nutrient need, checks feed stock, and either generates an approved feeding plan or raises an alert and triggers restocking. Stock is updated when the cows are fed. Details are in the explanation document.

**Modeling tool:** diagrams.net (draw.io) *(change this if you use Lucidchart or Canva)*

**Published diagram link:** `PASTE YOUR DRAW.IO PUBLISHED LINK HERE` *(File → Publish → Link, then test it in an incognito window)*

**Supporting explanation:** [`docs/business_process/business_process_explanation.pdf`](docs/business_process/business_process_explanation.pdf)

**Other Phase I files**
- [`docs/business_process/business_process_diagram.pdf`](docs/business_process/business_process_diagram.pdf) – export from your own draw.io diagram
- [`docs/business_process/data_activities.md`](docs/business_process/data_activities.md) – the create, retrieve, update and delete activities and what data each uses
- [`docs/business_process/diagram_build_guide.md`](docs/business_process/diagram_build_guide.md) – the layout to draw in draw.io

---

## Repository structure
```
kethia_27845_rationCalc/
├── README.md
├── data/                       (README now; raw files after you download them)
├── docs/
│   ├── research/research_log.md
│   ├── proposal/               proposal.docx, proposal.pdf
│   ├── presentation/           presentation.pptx
│   └── business_process/       explanation, data activities, build guide, diagram PDF
└── innovation/                 (Phase VII: APEX app, how to run, screenshots)
```
Later phases add `database/`, `plsql/` and other folders.
