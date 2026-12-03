# Raw field → target table and column (Phase IV cleaning checklist)

**Project:** rationCalc · **Student:** Umumararungu Kethia (27845) · **Group:** D

Run `python3 data/profile_raw.py` first: it lists the real raw column names. Replace the "Raw field (expected)" names with the exact header text from your file, and add one row per column you find. The target columns and conversions below follow the design in `data_dictionary.md`.

| Raw field (expected) | Target table.column | Conversion / cleaning needed in Phase IV |
|---|---|---|
| Cow / record number | `COW.cow_tag` | Keep as the anonymised tag; text → text; check duplicates |
| Region / lowland-highland | `REGION.region_name` (`altitude_class`) | Trim, one spelling per region; lookup by name to get `region_id` |
| Breed type | `BREED.breed_name` | Trim, standardise case and spelling |
| Lactation period | `LACTATION_STAGE.stage_name` | Trim, standardise spelling |
| Body weight (kg) | `COW.weight_kg` | Text → NUMBER; flag impossible values |
| Metabolic weight | – dropped | Derived (weight^0.75); recalculated by PL/SQL |
| Milk yield (L/day) | `MILK_LOG.milk_yield_l` | Text → NUMBER; set `log_date` to the survey date |
| Attainable milk, milk yield gap | – dropped | Derived; recalculated by `calc_requirement` |
| Dry matter / water / protein / energy **intake** | `NUTRIENT_REQUIREMENT.intake_qty` (one row per nutrient) | Unpivot wide → long; text → NUMBER |
| Dry matter / water / protein / energy **requirement** | `NUTRIENT_REQUIREMENT.requirement_qty` | Unpivot wide → long; text → NUMBER |
| Dry matter / water / protein / energy **gap** | – dropped | Derived (requirement − intake) |
| Household code (household file) | `FARM.farm_code` | Keep anonymised code; check duplicates |
| Land size (ha), cattle number (household file) | `FARM.land_size_ha`, `FARM.herd_size` | Text → NUMBER |
| Any name, phone, GPS or ID column | – dropped | Personal data: must not be loaded |
