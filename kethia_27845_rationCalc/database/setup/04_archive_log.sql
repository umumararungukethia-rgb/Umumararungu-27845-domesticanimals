-- =====================================================================
-- Script   : 04_archive_log.sql
-- Phase    : III - Database (PDB) creation, Task 4
-- Student  : Umumararungu Kethia
-- ID       : 27845
-- Group    : D
-- Project  : Domestic Animal Ration Calculator (rationCalc)
-- Course   : INSY 8311 - Database Development with PL/SQL
-- Run as   : SYSDBA
-- =====================================================================
-- WHY ARCHIVE LOGGING CANNOT BE ENABLED FOR A SINGLE PDB
-- All pluggable databases in a container share one set of redo log files
-- and one control file, both owned by the CDB root. Archiving copies those
-- shared redo logs, so ARCHIVELOG mode is a property of the whole CDB.
-- Changing it means mounting the instance, which restarts every PDB, so it
-- needs SYSDBA access to the root and cannot be done from inside one PDB.
-- =====================================================================

SET ECHO ON
WHENEVER SQLERROR CONTINUE

-- 1) Check and show the current archive log mode
COLUMN name     FORMAT A12
COLUMN log_mode FORMAT A14
SELECT name, log_mode, cdb FROM v$database;
ARCHIVE LOG LIST

-- 2) Enable ARCHIVELOG mode - YOUR OWN LOCAL INSTALLATION ONLY.
--    Do NOT run this on the shared lab server. It is commented out on purpose.
--    Uncomment and run these lines as SYSDBA in CDB$ROOT on your own machine.
--
-- SHUTDOWN IMMEDIATE
-- STARTUP MOUNT
-- ALTER DATABASE ARCHIVELOG;
-- ALTER DATABASE OPEN;
-- ALTER PLUGGABLE DATABASE ALL OPEN;      -- re-open the PDBs
-- ARCHIVE LOG LIST
-- SELECT name, log_mode FROM v$database;   -- expect ARCHIVELOG

-- ---------------------------------------------------------------------
-- RESULT ON MY LOCAL INSTALLATION (Oracle XE 21c, 2026-12-01)
--   Before: NOARCHIVELOG ("No Archive Mode", automatic archival disabled)
--   After : ARCHIVELOG   ("Archive Mode", automatic archival enabled)
--   PDB D_27845_KETHIA_RATIONCALC_DB stayed READ WRITE after the restart.
--   The shared lab server was NOT changed.
-- TIP: if SQL*Plus shows ORA-03113 / ORA-03114 right after SHUTDOWN IMMEDIATE,
--   the session is stale. Exit, start a new one (sqlplus / as sysdba) and
--   continue with STARTUP MOUNT. Check with: SELECT status FROM v$instance;
-- ---------------------------------------------------------------------
