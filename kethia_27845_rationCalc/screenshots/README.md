# Screenshots (Phase III evidence)

Every screenshot shows the Phase III work for the PDB `D_27845_KETHIA_RATIONCALC_DB`, taken on 2026-12-01.

| File | What it shows | Task |
|---|---|---|
| `01_pdb_open.png` | Run time, all PDBs with `D_27845_KETHIA_RATIONCALC_DB` = `READ WRITE`, log mode `ARCHIVELOG` | 1, 4, 6 |
| `02_admin_connection.png` | `SHOW USER` = `KETHIA_ADMIN`, `SHOW CON_NAME` = my PDB, with date and time | 2 |
| `03_tablespaces.png` | The three tablespaces (size, autoextend, max size) together with `SHOW USER`, `SHOW CON_NAME` and the run time | 3, 6 |
| `03b_user_default_temp_tablespace.png` | Admin user default = `RATIONCALC_DATA`, temporary = `RATIONCALC_TEMP`, and the tablespace sizes | 3, 6 |
| `03c_user_and_tablespaces_query.png` | Same checks with the column formatting commands visible | 3, 6 |
| `04_archive_log_mode.png` | `v$database` shows `ARCHIVELOG`, `CDB = YES`; PDB state saved | 4 |
| `05_em_express_home.png` | EM Express dashboard at `https://localhost:5545/em` | 5 |
| `06_em_express_tablespaces.png` | EM Express Storage > Tablespaces: PDB name `XE / D_27845_KETHIA_RATIONCALC_DB`, user `kethia_admin`, `RATIONCALC_DATA`, `RATIONCALC_IDX`, `RATIONCALC_TEMP` | 5 |

Verification was done with direct queries (the same checks as `database/setup/05_verify.sql`).
