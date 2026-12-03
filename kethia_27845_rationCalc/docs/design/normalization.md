# Normalization: UNF → 1NF → 2NF → 3NF

**Project:** Domestic Animal Ration Calculator (rationCalc) · **Student:** Umumararungu Kethia (27845) · **Group:** D

Entity source: the cow-level survey. One raw record is one lactating cow, stored as one **wide** row with a block of columns per nutrient (intake, requirement, gap for dry matter, water, protein and energy). The rows shown at each step come from the real raw file (`data/raw/`), 5 cows each.

> Column names below are the ones matched by `data/profile_raw.py`; check them against your file header.

## UNF – unnormalised: one wide row per cow
Repeating group: the same column set (intake, requirement, gap) is repeated for each of four nutrients, so a cow row holds many values that belong to different nutrients. Region, breed type and lactation period are repeated text on every row.

<!-- BEGIN:UNF -->
_Run `python3 data/profile_raw.py` to insert 5 real rows._
<!-- END:UNF -->

## 1NF – remove the repeating group
**Dependency removed: repeating group.** The repeating nutrient columns become rows: one row per cow per nutrient, so every column holds a single value. Key: (cow_id, nutrient). The gap column is dropped because it equals requirement minus intake (a derived value, recalculated by PL/SQL).

<!-- BEGIN:1NF -->
_Run `python3 data/profile_raw.py` to insert 5 real rows._
<!-- END:1NF -->

## 2NF – remove partial dependencies
**Dependency removed: partial dependency.** With the key (cow_id, nutrient), the columns body weight, milk yield, region, breed and lactation period depend only on cow_id, not on the nutrient. They move to `COW` (and the milk yield to `MILK_LOG`). `NUTRIENT_REQUIREMENT` keeps only what depends on the whole key: intake and requirement.

<!-- BEGIN:2NF -->
_Run `python3 data/profile_raw.py` to insert 5 real rows._
<!-- END:2NF -->

## 3NF – remove transitive dependencies
**Dependency removed: transitive dependency.** Region, breed type and lactation period are descriptions that repeat for many cows (cow_id → region → region attributes such as altitude class). Each moves to its own lookup table (`REGION`, `BREED`, `LACTATION_STAGE`) and `COW` keeps only a foreign key. The nutrient name and unit depend on the nutrient, not on the cow, so they move to `NUTRIENT`. Farm attributes (land size, herd size) depend on the farm, so they sit in `FARM`.

<!-- BEGIN:3NF -->
_Run `python3 data/profile_raw.py` to insert 5 real rows._
<!-- END:3NF -->

## Resulting 3NF tables
Raw survey → `REGION`, `FARM`, `BREED`, `LACTATION_STAGE`, `COW`, `NUTRIENT`, `NUTRIENT_REQUIREMENT`, `MILK_LOG` (8 related tables). The feed, supplier, stock, order, plan and log tables (`FEED`, `SUPPLIER`, `FEED_SUPPLIER`, `PURCHASE_ORDER`, `PURCHASE_ORDER_ITEM`, `STOCK_MOVEMENT`, `RATION_PLAN`, `RATION_ITEM`, `FEEDING_LOG`, `ALERT`, `HOLIDAY`, `AUDIT_LOG`, `ERROR_LOG`) are not in the survey; they come from the application and seed data in later phases. Full column list: `data_dictionary.md`. Diagram: `erd.png`.

Many-to-many relationships resolved with junction tables: COW–NUTRIENT (`NUTRIENT_REQUIREMENT`), RATION_PLAN–FEED (`RATION_ITEM`), FEED–SUPPLIER (`FEED_SUPPLIER`), PURCHASE_ORDER–FEED (`PURCHASE_ORDER_ITEM`).
