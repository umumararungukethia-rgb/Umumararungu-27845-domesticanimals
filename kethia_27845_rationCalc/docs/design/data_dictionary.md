# Data Dictionary (logical design)

**Project:** Domestic Animal Ration Calculator (rationCalc) · **Student:** Umumararungu Kethia (27845) · **Group:** D

This is the logical design only: Oracle data types and sizes are added in Phase IV. Every table is in Third Normal Form (see `normalization.md`). Notation: crow's foot (`erd.png`).

**21 tables.** *Source* shows where the rows come from: **Raw** = loaded from the raw survey data; **App** = created by the application or seeded in later phases (the survey has no feed stock, orders or logs).

Key legend: **PK** primary key · **FK** foreign key · Required = NOT NULL · Unique = no duplicates allowed.

## Tables at a glance

| Table | Source | Purpose |
|---|---|---|
| `REGION` | Raw | Agro-ecological region where a farm is located (lookup). |
| `FARM` | Raw | A smallholder farm or household that keeps cows. |
| `BREED` | Raw | Cow breed type (lookup). |
| `LACTATION_STAGE` | Raw | Lactation period of a cow (lookup). |
| `COW` | Raw | One lactating cow. This is what one record of the cow-level survey describes. |
| `NUTRIENT` | Raw | Nutrient that is measured: dry matter, water, crude protein, metabolisable energy (lookup). |
| `NUTRIENT_REQUIREMENT` | Raw | Daily intake and requirement of one nutrient for one cow on one assessment date (junction between COW and NUTRIENT). The gap is requirement minus intake and is calculated, not stored. |
| `MILK_LOG` | Raw | Milk yield of a cow on a date. |
| `FEED` | App | A feed resource with its composition, price and stock level. |
| `SUPPLIER` | App | A business that sells feed. |
| `FEED_SUPPLIER` | App | Which suppliers sell which feeds (many-to-many junction). |
| `PURCHASE_ORDER` | App | An order of feed placed with one supplier. |
| `PURCHASE_ORDER_ITEM` | App | A feed line of a purchase order (many-to-many junction between PURCHASE_ORDER and FEED). |
| `STOCK_MOVEMENT` | App | Every increase (IN) or decrease (OUT) of feed stock. |
| `RATION_PLAN` | App | A daily feeding plan generated for one cow. |
| `RATION_ITEM` | App | A feed line of a ration plan (many-to-many junction between RATION_PLAN and FEED). |
| `FEEDING_LOG` | App | What a cow was actually fed. |
| `ALERT` | App | Low-stock alert raised for a feed. |
| `HOLIDAY` | App | Public holidays used by the restriction trigger (no edits to master data on those days). |
| `AUDIT_LOG` | App | Standalone log written by triggers for every stock change. Not linked by foreign keys so it survives deletes. |
| `ERROR_LOG` | App | Standalone log of errors and denied actions raised by PL/SQL. |

## Relationships

| Parent | Child | Parent side | Child side | Meaning |
|---|---|---|---|---|
| `REGION` | `FARM` | exactly one | zero or many | A farm is in exactly one region; a region has zero or many farms. |
| `FARM` | `COW` | exactly one | zero or many | A cow belongs to exactly one farm; a farm has zero or many cows. |
| `BREED` | `COW` | exactly one | zero or many | A cow has exactly one breed; a breed applies to zero or many cows. |
| `LACTATION_STAGE` | `COW` | zero or one | zero or many | A cow has zero or one current lactation stage; a stage applies to zero or many cows. |
| `COW` | `MILK_LOG` | exactly one | zero or many | A milk log row is for exactly one cow; a cow has zero or many milk logs. |
| `COW` | `NUTRIENT_REQUIREMENT` | exactly one | zero or many | An assessment row is for exactly one cow; a cow has zero or many assessment rows. |
| `NUTRIENT` | `NUTRIENT_REQUIREMENT` | exactly one | zero or many | An assessment row is for exactly one nutrient; a nutrient appears in zero or many rows. (Resolves COW M:N NUTRIENT.) |
| `COW` | `RATION_PLAN` | exactly one | zero or many | A plan is for exactly one cow; a cow has zero or many plans. |
| `RATION_PLAN` | `RATION_ITEM` | exactly one | one or many | A plan has one or many items; an item belongs to exactly one plan. |
| `FEED` | `RATION_ITEM` | exactly one | zero or many | An item uses exactly one feed; a feed appears in zero or many items. (Resolves RATION_PLAN M:N FEED.) |
| `COW` | `FEEDING_LOG` | exactly one | zero or many | A feeding record is for exactly one cow; a cow has zero or many records. |
| `FEED` | `FEEDING_LOG` | exactly one | zero or many | A feeding record uses exactly one feed; a feed appears in zero or many records. |
| `RATION_PLAN` | `FEEDING_LOG` | zero or one | zero or many | A feeding record follows zero or one plan; a plan is followed by zero or many records. |
| `FEED` | `FEED_SUPPLIER` | exactly one | zero or many | A supply row is for exactly one feed; a feed has zero or many supply rows. |
| `SUPPLIER` | `FEED_SUPPLIER` | exactly one | zero or many | A supply row is for exactly one supplier; a supplier has zero or many supply rows. (Resolves FEED M:N SUPPLIER.) |
| `SUPPLIER` | `PURCHASE_ORDER` | exactly one | zero or many | An order goes to exactly one supplier; a supplier has zero or many orders. |
| `PURCHASE_ORDER` | `PURCHASE_ORDER_ITEM` | exactly one | one or many | An order has one or many lines; a line belongs to exactly one order. |
| `FEED` | `PURCHASE_ORDER_ITEM` | exactly one | zero or many | A line orders exactly one feed; a feed appears on zero or many lines. (Resolves PURCHASE_ORDER M:N FEED.) |
| `FEED` | `STOCK_MOVEMENT` | exactly one | zero or many | A movement changes exactly one feed; a feed has zero or many movements. |
| `PURCHASE_ORDER` | `STOCK_MOVEMENT` | zero or one | zero or many | A movement comes from zero or one order; an order causes zero or many movements. |
| `FEED` | `ALERT` | exactly one | zero or many | An alert is for exactly one feed; a feed has zero or many alerts. |

Many-to-many relationships resolved with junction tables: `NUTRIENT_REQUIREMENT` (COW–NUTRIENT), `RATION_ITEM` (RATION_PLAN–FEED), `FEED_SUPPLIER` (FEED–SUPPLIER), `PURCHASE_ORDER_ITEM` (PURCHASE_ORDER–FEED).

## REGION

Agro-ecological region where a farm is located (lookup).

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `region_id` | PK | Yes | Yes | Surrogate identifier of the region. |
| `region_name` |  | Yes | Yes | Name of the region as reported in the survey. |
| `altitude_class` |  | No | No | Lowland or highland class of the region. |

## FARM

A smallholder farm or household that keeps cows.

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `farm_id` | PK | Yes | Yes | Surrogate identifier of the farm. |
| `region_id` | FK → REGION | Yes | No | Region where the farm is located. |
| `farm_code` |  | Yes | Yes | Anonymised farm or household code. No names or phone numbers are stored. |
| `land_size_ha` |  | No | No | Farm land area in hectares. |
| `herd_size` |  | No | No | Number of cattle on the farm. |

## BREED

Cow breed type (lookup).

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `breed_id` | PK | Yes | Yes | Surrogate identifier of the breed. |
| `breed_name` |  | Yes | Yes | Breed or breed type, for example improved or local. |

## LACTATION_STAGE

Lactation period of a cow (lookup).

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `stage_id` | PK | Yes | Yes | Surrogate identifier of the lactation stage. |
| `stage_name` |  | Yes | Yes | Name of the lactation stage, for example early, mid or late. |

## COW

One lactating cow. This is what one record of the cow-level survey describes.

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `cow_id` | PK | Yes | Yes | Surrogate identifier of the cow. |
| `farm_id` | FK → FARM | Yes | No | Farm that keeps the cow. |
| `breed_id` | FK → BREED | Yes | No | Breed of the cow. |
| `stage_id` | FK → LACTATION_STAGE | No | No | Current lactation stage. |
| `cow_tag` |  | Yes | Yes | Anonymised cow tag or survey record number. |
| `weight_kg` |  | Yes | No | Latest body weight in kilograms. |
| `birth_date` |  | No | No | Date of birth, when known. |

## NUTRIENT

Nutrient that is measured: dry matter, water, crude protein, metabolisable energy (lookup).

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `nutrient_id` | PK | Yes | Yes | Surrogate identifier of the nutrient. |
| `nutrient_code` |  | Yes | Yes | Short code: DM, WATER, CP or ME. |
| `nutrient_name` |  | Yes | No | Full name of the nutrient. |
| `unit` |  | Yes | No | Unit of measure: kg, litre, g or MJ per day. |

## NUTRIENT_REQUIREMENT

Daily intake and requirement of one nutrient for one cow on one assessment date (junction between COW and NUTRIENT). The gap is requirement minus intake and is calculated, not stored.

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `cow_id` | PK, FK → COW | Yes | No | Cow that was assessed. |
| `nutrient_id` | PK, FK → NUTRIENT | Yes | No | Nutrient that was assessed. |
| `assessed_on` | PK | Yes | No | Date of the assessment. |
| `intake_qty` |  | Yes | No | Daily amount the cow currently eats. |
| `requirement_qty` |  | Yes | No | Daily amount the cow needs. |

Composite primary key: (cow_id, nutrient_id, assessed_on).

## MILK_LOG

Milk yield of a cow on a date.

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `milk_log_id` | PK | Yes | Yes | Surrogate identifier of the log entry. |
| `cow_id` | FK → COW | Yes | No | Cow that was milked. |
| `log_date` |  | Yes | No | Date of the measurement. |
| `milk_yield_l` |  | Yes | No | Milk yield in litres per day. |

## FEED

A feed resource with its composition, price and stock level.

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `feed_id` | PK | Yes | Yes | Surrogate identifier of the feed. |
| `feed_name` |  | Yes | Yes | Name of the feed, for example Napier grass. |
| `feed_category` |  | No | No | Roughage, concentrate or by-product. |
| `dm_percent` |  | Yes | No | Dry matter as a percentage of fresh weight. |
| `cp_percent` |  | Yes | No | Crude protein as a percentage of dry matter. |
| `me_mj_per_kg` |  | Yes | No | Metabolisable energy in MJ per kg of dry matter. |
| `unit_cost_rwf` |  | Yes | No | Cost per kg in Rwandan francs. |
| `stock_kg` |  | Yes | No | Quantity currently in the store, in kg. |
| `reorder_level_kg` |  | Yes | No | Stock level that triggers a low-stock alert. |

## SUPPLIER

A business that sells feed.

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `supplier_id` | PK | Yes | Yes | Surrogate identifier of the supplier. |
| `supplier_name` |  | Yes | Yes | Business name of the supplier. |
| `contact_phone` |  | No | No | Business contact number (a company line, not personal data). |

## FEED_SUPPLIER

Which suppliers sell which feeds (many-to-many junction).

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `feed_id` | PK, FK → FEED | Yes | No | Feed that is sold. |
| `supplier_id` | PK, FK → SUPPLIER | Yes | No | Supplier that sells it. |
| `supply_price_rwf` |  | No | No | Quoted price per kg from this supplier. |

Composite primary key: (feed_id, supplier_id).

## PURCHASE_ORDER

An order of feed placed with one supplier.

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `po_id` | PK | Yes | Yes | Surrogate identifier of the order. |
| `supplier_id` | FK → SUPPLIER | Yes | No | Supplier receiving the order. |
| `order_date` |  | Yes | No | Date the order was placed. |
| `status` |  | Yes | No | Placed, Received or Cancelled. |

## PURCHASE_ORDER_ITEM

A feed line of a purchase order (many-to-many junction between PURCHASE_ORDER and FEED).

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `po_id` | PK, FK → PURCHASE_ORDER | Yes | No | Order the line belongs to. |
| `feed_id` | PK, FK → FEED | Yes | No | Feed that is ordered. |
| `qty_kg` |  | Yes | No | Quantity ordered in kg. |
| `unit_price_rwf` |  | Yes | No | Agreed price per kg. |

Composite primary key: (po_id, feed_id).

## STOCK_MOVEMENT

Every increase (IN) or decrease (OUT) of feed stock.

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `movement_id` | PK | Yes | Yes | Surrogate identifier of the movement. |
| `feed_id` | FK → FEED | Yes | No | Feed whose stock changed. |
| `po_id` | FK → PURCHASE_ORDER | No | No | Purchase order that delivered the stock (IN movements only). |
| `movement_type` |  | Yes | No | IN or OUT. |
| `qty_kg` |  | Yes | No | Quantity moved in kg. |
| `movement_date` |  | Yes | No | Date of the movement. |

## RATION_PLAN

A daily feeding plan generated for one cow.

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `plan_id` | PK | Yes | Yes | Surrogate identifier of the plan. |
| `cow_id` | FK → COW | Yes | No | Cow the plan is for. |
| `plan_date` |  | Yes | No | Day the plan applies to. |
| `status` |  | Yes | No | Draft, Approved or Rejected. |

## RATION_ITEM

A feed line of a ration plan (many-to-many junction between RATION_PLAN and FEED).

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `plan_id` | PK, FK → RATION_PLAN | Yes | No | Plan the line belongs to. |
| `feed_id` | PK, FK → FEED | Yes | No | Feed in the ration. |
| `qty_kg` |  | Yes | No | Planned quantity per cow per day in kg. |

Composite primary key: (plan_id, feed_id).

## FEEDING_LOG

What a cow was actually fed.

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `feeding_id` | PK | Yes | Yes | Surrogate identifier of the feeding record. |
| `cow_id` | FK → COW | Yes | No | Cow that was fed. |
| `feed_id` | FK → FEED | Yes | No | Feed that was given. |
| `plan_id` | FK → RATION_PLAN | No | No | Plan being followed, if any. |
| `fed_at` |  | Yes | No | Date and time of feeding. |
| `kg_given` |  | Yes | No | Actual quantity given in kg. |

## ALERT

Low-stock alert raised for a feed.

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `alert_id` | PK | Yes | Yes | Surrogate identifier of the alert. |
| `feed_id` | FK → FEED | Yes | No | Feed that is running low. |
| `alert_date` |  | Yes | No | Date the alert was raised. |
| `shortfall_kg` |  | Yes | No | How far stock is below what is needed. |
| `status` |  | Yes | No | Open or Closed. |

## HOLIDAY

Public holidays used by the restriction trigger (no edits to master data on those days).

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `holiday_date` | PK | Yes | Yes | Date of the holiday. |
| `holiday_name` |  | Yes | No | Name of the holiday. |

## AUDIT_LOG

Standalone log written by triggers for every stock change. Not linked by foreign keys so it survives deletes.

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `audit_id` | PK | Yes | Yes | Surrogate identifier of the audit entry. |
| `table_name` |  | Yes | No | Table that was changed. |
| `record_key` |  | Yes | No | Key of the changed row, kept as text. |
| `action` |  | Yes | No | INSERT, UPDATE or DELETE. |
| `old_value` |  | No | No | Value before the change. |
| `new_value` |  | No | No | Value after the change. |
| `changed_by` |  | Yes | No | Database user who made the change. |
| `changed_at` |  | Yes | No | Date and time of the change. |

## ERROR_LOG

Standalone log of errors and denied actions raised by PL/SQL.

| Column | Key | Required | Unique | Meaning |
|---|---|---|---|---|
| `error_id` | PK | Yes | Yes | Surrogate identifier of the error entry. |
| `error_time` |  | Yes | No | Date and time of the error. |
| `username` |  | Yes | No | User who caused the error. |
| `message` |  | Yes | No | Error text. |

