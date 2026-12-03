-- =====================================================================
-- Script   : 03_tablespaces.sql
-- Phase    : III - Database (PDB) creation, Task 3
-- Student  : Umumararungu Kethia
-- ID       : 27845
-- Group    : D
-- Project  : Domestic Animal Ration Calculator (rationCalc)
-- Course   : INSY 8311 - Database Development with PL/SQL
-- Run as   : SYSDBA (script switches into the PDB itself)
-- =====================================================================
-- Tablespaces (project name = rationcalc):
--   rationcalc_data  100M, AUTOEXTEND ON NEXT 10M MAXSIZE 1G
--   rationcalc_idx    50M, AUTOEXTEND ON NEXT 10M MAXSIZE 500M
--   rationcalc_temp   50M, AUTOEXTEND ON NEXT 10M MAXSIZE 500M  (temporary)
-- Data files are placed in the same folder as the PDB's SYSTEM data file,
-- so the script works on Windows and Linux without editing paths.
-- =====================================================================

SET ECHO ON
SET DEFINE ON
SET VERIFY OFF
WHENEVER SQLERROR CONTINUE

ALTER SESSION SET CONTAINER = d_27845_kethia_rationcalc_db;
SHOW CON_NAME

-- Find the folder of the PDB's SYSTEM data file (works with / or \ separators)
COLUMN dfdir NEW_VALUE dfdir NOPRINT
SELECT SUBSTR(file_name, 1, GREATEST(INSTR(file_name,'/',-1), INSTR(file_name,'\',-1))) AS dfdir
FROM   dba_data_files
WHERE  tablespace_name = 'SYSTEM' AND ROWNUM = 1;

CREATE TABLESPACE rationcalc_data
  DATAFILE '&dfdir.rationcalc_data01.dbf'
  SIZE 100M AUTOEXTEND ON NEXT 10M MAXSIZE 1G;

CREATE TABLESPACE rationcalc_idx
  DATAFILE '&dfdir.rationcalc_idx01.dbf'
  SIZE 50M AUTOEXTEND ON NEXT 10M MAXSIZE 500M;

CREATE TEMPORARY TABLESPACE rationcalc_temp
  TEMPFILE '&dfdir.rationcalc_temp01.dbf'
  SIZE 50M AUTOEXTEND ON NEXT 10M MAXSIZE 500M;

-- Admin user: data tablespace as default, temp tablespace as temporary,
-- unlimited quota on the data and index tablespaces.
ALTER USER kethia_admin
  DEFAULT   TABLESPACE   rationcalc_data
  TEMPORARY TABLESPACE   rationcalc_temp
  QUOTA UNLIMITED ON rationcalc_data
  QUOTA UNLIMITED ON rationcalc_idx;
