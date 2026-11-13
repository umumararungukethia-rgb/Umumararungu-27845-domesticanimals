# Data-Generating Activities

**Process:** Daily ration calculation and feeding

**Legend:** **C** = creates a record · **R** = retrieves/consults · **U** = updates · **D** = deletes or archives

| Step | Activity | Actor | Type | Data created / used |
|---|---|---|---|---|
| A1 | Weigh cow and record milk yield | Farm Worker | **C**, **U** | Creates a `MILK_LOG` row (cow, date, yield in litres). Updates `COW.weight_kg`. |
| A2 | Submit data in the APEX form | Farm Worker | **C** | Creates the entry that the system validates. |
| A3 | Validate cow and input | System | **R** | Reads `COW` and `BREED` to check that the cow exists, is milking and has a valid weight. |
| A3b | Reject input and log error | System | **C** | Creates an `ERROR_LOG` row (time, user, message). |
| A3c | Register or correct cow record | Farm Manager | **C**, **U** | Creates or updates a `COW` row (breed, birth date, weight, lactation status). |
| A4 | Calculate nutrient requirement | System | **R** | Reads `COW`, `MILK_LOG` and `NUTRIENT_REQUIREMENT` to get the dry matter, energy and protein need. |
| A5 | Select feeds and compute ration | System | **R** | Reads `FEED` (composition, cost, stock). |
| A6 | Check stock for all items | System | **R** | Compares ration quantities with `FEED.stock_kg`. |
| A7 | Raise low-stock alert | System | **C** | Creates an `ALERT` row (feed, shortfall, date). |
| A8 | Check substitute or reorder | Store Keeper | **R** | Reads `FEED`, `ALERT` and `SUPPLIER`. |
| A9 | Place purchase order | Store Keeper | **C** | Creates `PURCHASE_ORDER` (supplier, feed, quantity, date, status). |
| A10 | Deliver feed | Feed Supplier | – | External action. It produces a delivery note that A11 uses. |
| A11 | Receive delivery and record stock | Store Keeper | **C**, **U** | Creates a `STOCK_MOVEMENT` (IN). Updates `FEED.stock_kg` and `PURCHASE_ORDER.status`. |
| A12 | Generate feeding plan | System | **C** | Creates `RATION_PLAN` and `RATION_ITEM` rows (feed, kg per cow, cost). |
| A13 | Review and approve plan | Farm Manager | **R**, **U** | Reads the plan. Updates `RATION_PLAN.status` to Approved or Rejected. |
| A13b | Adjust target and recalculate | Farm Manager | **U** | Updates the plan parameters. The system recalculates from A4. |
| A14 | Reserve and deduct stock | System | **U**, **C** | Updates `FEED.stock_kg`. Creates a `STOCK_MOVEMENT` (OUT). The audit trigger writes `AUDIT_LOG`. |
| A15 | Mix and distribute feed, record actual amount | Farm Worker | **C** | Creates a `FEEDING_LOG` row (cow, feed, kg given, time). |
| M1 | Review dashboard and monthly report | Farm Manager | **R** | Reads aggregated `MILK_LOG`, `FEEDING_LOG` and `STOCK_MOVEMENT` (milk per cow, feed cost, stock days left). |
| M2 | Archive old logs | System (scheduled) | **D** | Moves `MILK_LOG` and `FEEDING_LOG` rows older than 24 months to an archive table and removes them from the live tables. |
