# Data

Raw files go in `data/raw/` **exactly as downloaded** (never edit them). Details are in [`dataset_card.md`](dataset_card.md).

| Dataset | Records | Source | Licence |
|---|---|---|---|
| Cow-level: energy and protein gap analysis (Umunezero, 2024) | 111 cows | https://data.mendeley.com/datasets/gfr8csprwf/1 | CC BY 4.0 |
| Household-level: crop-livestock integration (Mutimura, 2026) | 393 households | https://data.mendeley.com/datasets/9kmk9ww9g9/1 | CC BY 4.0 |

## Fill in the counts and sample rows

After you put the downloaded files in `data/raw/`, run from the repository root:

```
python3 data/profile_raw.py
```

It reads every `.csv`/`.xlsx` in `data/raw/` (read-only) and rewrites the marked blocks in `data/dataset_card.md` (size, quality counts, anonymisation check) and `docs/design/normalization.md` (real sample rows for UNF, 1NF, 2NF, 3NF). It prints which raw columns it matched; if a match is wrong, edit the `OVERRIDE` dictionary at the top of the script and run it again.
