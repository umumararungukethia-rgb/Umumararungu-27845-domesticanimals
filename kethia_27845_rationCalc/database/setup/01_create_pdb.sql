-- =====================================================================
-- Script   : 01_create_pdb.sql
-- Phase    : III - Database (PDB) creation, Task 1
-- Student  : Umumararungu Kethia
-- ID       : 27845
-- Group    : D
-- Project  : Domestic Animal Ration Calculator (rationCalc)
-- Course   : INSY 8311 - Database Development with PL/SQL
-- Run as   : SYSDBA, connected to CDB$ROOT
--            sqlplus / as sysdba @01_create_pdb.sql
-- =====================================================================
-- PDB name  : <group>_<studentID>_<firstname>_<project>_db
--           = d_27845_kethia_rationcalc_db   (28 characters, limit is 30)
-- =====================================================================

SET ECHO ON
SET SERVEROUTPUT ON
WHENEVER SQLERROR CONTINUE

SHOW CON_NAME
-- Expected: CDB$ROOT

-- Create the PDB from the seed.
-- ADMIN USER is mandatory syntax; it is the same account that 02_create_user.sql
-- finishes configuring (DBA role, default tablespaces, quotas).
-- FILE_NAME_CONVERT assumes the seed files live in a folder named "pdbseed",
-- which is the default layout. If your database uses Oracle Managed Files
-- (DB_CREATE_FILE_DEST is set) you can delete the FILE_NAME_CONVERT line.
CREATE PLUGGABLE DATABASE d_27845_kethia_rationcalc_db
  ADMIN USER kethia_admin IDENTIFIED BY kethia
  FILE_NAME_CONVERT = ('pdbseed', 'd_27845_kethia_rationcalc_db');

-- Open it, then save its state so it re-opens automatically after a CDB restart.
ALTER PLUGGABLE DATABASE d_27845_kethia_rationcalc_db OPEN;
ALTER PLUGGABLE DATABASE d_27845_kethia_rationcalc_db SAVE STATE;

-- Quick check (full verification is in 05_verify.sql)
COLUMN pdb_name FORMAT A32
SELECT con_id, name AS pdb_name, open_mode FROM v$pdbs ORDER BY con_id;
