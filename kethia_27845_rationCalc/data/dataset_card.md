# Dataset Card

**Project:** Domestic Animal Ration Calculator (rationCalc) · **Student:** Umumararungu Kethia (27845) · **Group:** D

## Source
| | Cow-level dataset | Household-level dataset |
|---|---|---|
| Title | Energy and protein gap analysis in dairy cows kept under fodder based diet with cut and carry feeding system | Scenario analysis of crop-livestock integration system for increased high-quality fodder productivity among smallholder cattle farmers in Rwanda |
| Author | Olive Umunezero (University of Nairobi) | Olive Umunezero, Charles Gachuiri, Mupenzi Mutimura (University of Nairobi) |
| Link | https://data.mendeley.com/datasets/gfr8csprwf/1 | https://data.mendeley.com/datasets/9kmk9ww9g9/1 |
| DOI | 10.17632/gfr8csprwf.1 | 10.17632/9kmk9ww9g9.1 |
| Published | 13 August 2024 (Version 1) | 8 May 2026 (Version 1) |
| Licence | CC BY 4.0 | CC BY 4.0 |
| What one record represents | One lactating cow on a smallholder farm (weight, milk yield, and intake, requirement and gap for dry matter, water, protein and energy, by region, breed type and lactation period). | One smallholder household (cattle, land and fodder supply versus requirement, by agro-ecological zone). |
| Expected record count (per the source) | 111 | 393 |

**Date collected (downloaded):** `TODO – write the day you downloaded the files`
**Files in `data/raw/`:**
<!-- BEGIN:FILES -->
| file | role | sheets | counts found | SHA-256 (proves the file is unedited) |
|---|---|---|---|---|
| `Data for reviewing (NEW).xlsx` | Cow level | raw data (96 rows x 49 cols), Metadata (49 rows) | 96 rows, 90 unique lab numbers; sites 1 = 66, 2 = 30 | `de021ff0fdb398832aecbb05c89f533a054b9742700f49beb3ad41694f2cdfa4` |
| `Data for the polynomial regression analysis.xlsx` | Household level | RAW DATA (2,097 rows x 86 cols), metadata | 393 unique questionnaire numbers; 72 rows with blank Quest; 90 exact duplicate rows | `75b7f3519b3c71a76d4c2175ddfdd9087811f4566d4e8a9bf96ecfa89e1e1949` |
| `METADATA NEW.xlsx` | Variable definitions (documentation) | Metadata | Describes the household file variables; not a data table | `9682b8bbf0ecdc292e103b7d986ef3f21685a89d289f06c4b74db865abbf05a0` |

> The cow dataset page cited in this project describes 111 cows, but the file I downloaded holds 96. The 96 rows match the later versions of the study (66 + 30 farms). The record count and source link will be confirmed before Phase IV; see `PHASE_0-3_CHECKLIST.md`.
<!-- END:FILES -->

> Record count: the exam asks for at least 500 records. Each file alone is smaller (111 and 393), so use both files together (504 records) and confirm with the instructor that this is accepted.

## Format and size
<!-- BEGIN:SIZE -->
_Run `python3 data/profile_raw.py` after adding the raw files._
<!-- END:SIZE -->

## Personal data and anonymisation
<!-- BEGIN:PII -->
_Run `python3 data/profile_raw.py` after adding the raw files._
<!-- END:PII -->

## Data quality report (counts only – nothing has been fixed yet; cleaning is Phase IV)
<!-- BEGIN:QUALITY -->
_Run `python3 data/profile_raw.py` after adding the raw files._
<!-- END:QUALITY -->
