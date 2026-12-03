-- =====================================================================
-- Script   : 05_verify.sql
-- Phase    : III - Database (PDB) creation, Task 6
-- Student  : Umumararungu Kethia
-- ID       : 27845
-- Group    : D
-- Project  : Domestic Animal Ration Calculator (rationCalc)
-- Course   : INSY 8311 - Database Development with PL/SQL
-- Run as   : SYSDBA (script connects to the PDB as kethia_admin for part B)
-- Output   : spooled to ../../screenshots/05_verify_output.txt
-- =====================================================================

SET ECHO OFF
SET LINESIZE 200
SET PAGESIZE 100
SET FEEDBACK ON
SET TRIMSPOOL ON
WHENEVER SQLERROR CONTINUE
SPOOL ../../screenshots/05_verify_output.txt

PROMPT ===== Run time =====
SELECT TO_CHAR(SYSDATE,'YYYY-MM-DD HH24:MI:SS') AS run_time FROM dual;

-- ---------------------------------------------------------------------
-- PART A: from CDB$ROOT as SYSDBA
-- ---------------------------------------------------------------------
PROMPT
PROMPT ===== A1. My PDB exists and is open (and its state is saved) =====
COLUMN pdb_name   FORMAT A32
COLUMN open_mode  FORMAT A12
SELECT p.con_id, p.name AS pdb_name, p.open_mode, p.restricted,
       NVL(s.state,'NOT SAVED') AS saved_state
FROM   v$pdbs p
LEFT JOIN dba_pdb_saved_states s ON s.con_name = p.name
WHERE  p.name = UPPER('d_27845_kethia_rationcalc_db');

PROMPT
PROMPT ===== A2. Archive log mode (a CDB-wide setting) =====
COLUMN name     FORMAT A12
COLUMN log_mode FORMAT A14
SELECT name, log_mode, cdb FROM v$database;

-- ---------------------------------------------------------------------
-- PART B: inside my PDB as my admin user
-- ---------------------------------------------------------------------
CONNECT kethia_admin/kethia@//localhost:1521/d_27845_kethia_rationcalc_db

PROMPT
PROMPT ===== B0. Connected as =====
COLUMN pdb_name FORMAT A32
COLUMN connected_as FORMAT A16
SELECT SYS_CONTEXT('USERENV','CON_NAME')     AS pdb_name,
       SYS_CONTEXT('USERENV','SESSION_USER') AS connected_as
FROM dual;

PROMPT
PROMPT ===== B1. Admin user: default and temporary tablespace =====
COLUMN username FORMAT A14
COLUMN default_tablespace FORMAT A18
COLUMN temporary_tablespace FORMAT A18
SELECT username, default_tablespace, temporary_tablespace, account_status
FROM   dba_users
WHERE  username = 'KETHIA_ADMIN';

PROMPT
PROMPT ===== B2. Admin user: DBA role and tablespace quotas =====
SELECT grantee, granted_role FROM dba_role_privs
WHERE  grantee = 'KETHIA_ADMIN' AND granted_role = 'DBA';
COLUMN tablespace_name FORMAT A18
SELECT tablespace_name,
       CASE WHEN max_bytes = -1 THEN 'UNLIMITED' ELSE TO_CHAR(max_bytes) END AS quota
FROM   dba_ts_quotas
WHERE  username = 'KETHIA_ADMIN';

PROMPT
PROMPT ===== B3. Each tablespace: size, autoextend, increment, maximum size =====
COLUMN tablespace_name FORMAT A18
COLUMN kind            FORMAT A10
SELECT tablespace_name, 'DATA' AS kind,
       bytes/1024/1024                                   AS size_mb,
       autoextensible,
       increment_by * (SELECT value FROM v$parameter WHERE name='db_block_size')/1024/1024 AS next_mb,
       maxbytes/1024/1024                                AS max_mb
FROM   dba_data_files
WHERE  tablespace_name IN ('RATIONCALC_DATA','RATIONCALC_IDX')
UNION ALL
SELECT tablespace_name, 'TEMP',
       bytes/1024/1024,
       autoextensible,
       increment_by * (SELECT value FROM v$parameter WHERE name='db_block_size')/1024/1024,
       maxbytes/1024/1024
FROM   dba_temp_files
WHERE  tablespace_name = 'RATIONCALC_TEMP'
ORDER  BY 1;

SPOOL OFF
