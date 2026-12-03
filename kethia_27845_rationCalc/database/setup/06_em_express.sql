-- =====================================================================
-- Script   : 06_em_express.sql
-- Phase    : III - Database (PDB) creation, Task 5 (EM Express)
-- Student  : Umumararungu Kethia
-- ID       : 27845
-- Group    : D
-- Project  : Domestic Animal Ration Calculator (rationCalc)
-- Course   : INSY 8311 - Database Development with PL/SQL
-- Run as   : SYSDBA
-- =====================================================================
-- HTTPS port for my PDB: 55xx with xx = last two digits of 27845 -> 5545
-- Then open  https://localhost:5545/em  and log in as kethia_admin
-- (leave "Container name" empty - the port already belongs to my PDB).
-- If EM Express is not available on your version, use the SQL Developer
-- DBA panel instead and screenshot the same information.
-- =====================================================================

SET ECHO ON
WHENEVER SQLERROR CONTINUE

-- In the root: stop using one global port so each PDB can have its own.
ALTER SESSION SET CONTAINER = CDB$ROOT;
EXEC DBMS_XDB_CONFIG.SETGLOBALPORTENABLED(FALSE);

-- In my PDB: set the HTTPS port.
ALTER SESSION SET CONTAINER = d_27845_kethia_rationcalc_db;
EXEC DBMS_XDB_CONFIG.SETHTTPSPORT(5545);

-- Confirm
SELECT DBMS_XDB_CONFIG.GETHTTPSPORT AS https_port FROM dual;

-- The listener must also be running and DISPATCHERS must include the XDB service:
--   SHOW PARAMETER dispatchers
--   (expected: (PROTOCOL=TCP) (SERVICE=<sid>XDB))
