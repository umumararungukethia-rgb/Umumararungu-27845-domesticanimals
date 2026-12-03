-- =====================================================================
-- Script   : 02_create_user.sql
-- Phase    : III - Database (PDB) creation, Task 2
-- Student  : Umumararungu Kethia
-- ID       : 27845
-- Group    : D
-- Project  : Domestic Animal Ration Calculator (rationCalc)
-- Course   : INSY 8311 - Database Development with PL/SQL
-- Run as   : SYSDBA (script switches into the PDB itself)
-- =====================================================================
-- The user kethia_admin was created by the ADMIN USER clause in
-- 01_create_pdb.sql. This script makes sure it exists, sets the lab password
-- and grants the DBA role inside the PDB only.
-- Default/temporary tablespaces and quotas are set in 03_tablespaces.sql,
-- after those tablespaces exist.
-- LAB ONLY: the password is the first name. Never do this on a real system.
-- =====================================================================

SET ECHO ON
SET SERVEROUTPUT ON
WHENEVER SQLERROR CONTINUE

ALTER SESSION SET CONTAINER = d_27845_kethia_rationcalc_db;
SHOW CON_NAME

DECLARE
  v_count PLS_INTEGER;
BEGIN
  SELECT COUNT(*) INTO v_count FROM dba_users WHERE username = 'KETHIA_ADMIN';
  IF v_count = 0 THEN
    EXECUTE IMMEDIATE 'CREATE USER kethia_admin IDENTIFIED BY kethia';
    DBMS_OUTPUT.PUT_LINE('User KETHIA_ADMIN created.');
  ELSE
    EXECUTE IMMEDIATE 'ALTER USER kethia_admin IDENTIFIED BY kethia ACCOUNT UNLOCK';
    DBMS_OUTPUT.PUT_LINE('User KETHIA_ADMIN already existed; password reset.');
  END IF;
END;
/

GRANT CREATE SESSION TO kethia_admin;
GRANT DBA TO kethia_admin;

-- Connect as the new user and confirm (take your screenshot of this output).
-- Adjust host/port if your listener is not on localhost:1521.
CONNECT kethia_admin/kethia@//localhost:1521/d_27845_kethia_rationcalc_db

SHOW USER
SHOW CON_NAME
COLUMN pdb_name FORMAT A32
SELECT SYS_CONTEXT('USERENV','CON_NAME')     AS pdb_name,
       SYS_CONTEXT('USERENV','SESSION_USER') AS connected_as,
       TO_CHAR(SYSDATE,'YYYY-MM-DD HH24:MI:SS') AS run_time
FROM dual;
