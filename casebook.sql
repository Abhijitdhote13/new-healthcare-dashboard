-- =====================================================================
-- Operation Night Shift - SQL casebook
-- Open this file in MySQL Workbench. Write your query under each question,
-- run it, and write the answer in one line on the "Answer:" line.
-- [dashboard] = this answer also goes into a slot in the queries folder.
-- "Today" = 2026-10-26 (the last day in the data). Never use CURDATE().
-- =====================================================================
USE diagnostics_db;

-- =====================================================================
-- OUR VERDICTS (fill these in on Day 2, before you present)
-- For each belief: True / False / Partly true, and the number that proves it.
--
-- Belief 1 (Operations): "Patients wait because our own steps are slow."
--   Verdict:            Proof (question + number):
-- Belief 2 (Operations): "Couriers are losing our devices."
--   Verdict:            Proof:
-- Belief 3 (Finance):    "Collections are falling."
--   Verdict:            Proof:
-- Belief 4 (Compliance): "Every study is read by a doctor licensed in the patient's state."
--   Verdict:            Proof:
--
-- OUR 3 RECOMMENDATIONS
-- 1.  What to do:                     Impact ($ or days):           Proof (question):
-- 2.
-- 3.
-- =====================================================================


-- #####################################################################
-- WARM-UP - BOTH OF YOU TOGETHER   (Day 1, 20 minutes)
-- Goal: get to know the tables, and check whether we can trust the data.
-- #####################################################################

-- W1  Likely duplicate patients: same first_name, last_name and dob.
--     How many groups of duplicates are there?
--     Tables: patients
-- Answer:
SELECT * FROM patients;

-- W2  Claims whose order_id does not exist in orders.
--     How many, and how many dollars were billed against them?
--     Tables: claims, orders  (hint: NOT EXISTS or LEFT JOIN ... IS NULL)
-- Answer:


-- #####################################################################
-- STUDENT A - THE PATIENT JOURNEY   (Patient Journey page + 2 Home tiles)
-- Tests Belief 1 and Belief 4
-- #####################################################################

-- A1  [dashboard] Orders per month. Is the business growing?
--     Columns: month (text like '2026-03'), orders
--     Tables: orders   (hint: DATE_FORMAT(order_date, '%Y-%m'))
-- Answer:


-- A2  [dashboard] The funnel. How many orders reached each stage:
--     placed, dispatched, delivered, returned, read, reported?
--     Columns: stage, orders   (one row per stage, e.g. '1 Placed', '2 Dispatched' ...)
--     Tables: orders, shipments, interpretations
--     Hint: an order can have more than one shipment, so use COUNT(DISTINCT order_id).
--           Stack the six counts with UNION ALL.
-- Answer:


-- A3  [dashboard] Average days for each leg of the journey:
--     order > dispatch > delivery > return > read done > report sent.
--     Which leg is the slowest?
--     Columns: leg, avg_days
--     Tables: orders, shipments, interpretations   (hint: DATEDIFF, TIMESTAMPDIFF)
--     Home tile "Days to report": average days from order_date to report_sent_at.
-- Answer:


-- A4  [dashboard] Cancellation rate (%) by order_source (Fax, Portal, API, AI Extraction).
--     Which channel loses the most orders?
--     Columns: order_source, cancel_pct
--     Tables: orders   (hint: AVG(status = 'Cancelled') gives the share)
-- Answer:


-- A5  [dashboard] Out-of-state reads: studies read by a physician whose licensed_state
--     is not the patient's state. Top 10 physicians by count.
--     Columns: physician, read_count     (note: "reads" is a reserved word in MySQL 8)
--     Tables: interpretations, interpreting_physicians, orders, patients
--     Home tile "Out-of-state reads": the total count.
-- Answer:


-- #####################################################################
-- STUDENT B - DEVICES AND MONEY   (Devices & Money page + 2 Home tiles)
-- Tests Belief 2 and Belief 3
-- #####################################################################

-- B1  [dashboard] The fleet: how many devices in each device_status?
--     Columns: device_status, devices
--     Tables: devices
-- Answer:


-- B2  [dashboard] Devices bought per year vs devices lost per year.
--     Bought = by YEAR(purchase_date). Lost = status 'Lost', counted by the year of
--     the delivery that never came back (shipment with return_date IS NULL).
--     Were the lost devices ever delivered to a patient?
--     Columns: year (text), what ('Bought' or 'Lost'), devices
--     Tables: devices, shipments   (hint: UNION ALL; CAST(YEAR(...) AS CHAR) AS year)
--     Home tile "Devices lost": the total number of 'Lost' devices.
-- Answer:


-- B3  [dashboard] Collection % (paid / billed) by payer_type and year submitted.
--     Did collections really drop in 2026?
--     Hint: what is different about claims sent in the last few months?
--     Columns: year (text), payer_type, collection_pct
--     Tables: claims, payers
--     Home tile "Collection %": the overall collection %.
-- Answer:


-- B4  [dashboard] Denied dollars by denial_reason. Which reason costs the most?
--     Columns: denial_reason, denied_usd
--     Tables: claims
-- Answer:


-- B5  [dashboard] Doomed claims: compare the denial rate for claims whose primary
--     diagnosis the payer covers vs does not cover.
--     Join claims > order_diagnoses (is_primary = 1) > payer_coverage
--     on BOTH payer_id AND icd10_code.
--     Columns: coverage, claims, denial_pct, denied_usd
-- Answer:


-- #####################################################################
-- EXTRA (only if you finish early) - see "If you finish early" in the brief
-- #####################################################################
