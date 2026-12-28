-- Day 11 practice: 12 query exercises on the scratch database. Write your SQL under each task, then run it:
--     python scripts/sql_run.py scripts/sql/exercises.sql --pick 1
-- Tip: run  python scripts/db_setup.py  first if you changed the data in Lab 3 (it resets everything).
-- Each task has a check, so you know when your answer is right.

-- E1 Number of tickets per category, biggest first.
--    Check: billing has 4.
SELECT 'write your query here' AS todo;

-- E2 Customers with MORE than one ticket (hint: GROUP BY ... HAVING).
--    Check: 2 customers, Priya Sharma and Sana Khan, with 3 tickets each.
SELECT 'write your query here' AS todo;

-- E3 Unresolved (open or in_progress) high-priority tickets, with the customer's name and plan.
--    Check: 5 rows.
SELECT 'write your query here' AS todo;

-- E4 Tickets that are not resolved and are older than 3 days.
--    Check: 3 rows (TKT-501, TKT-504, TKT-509).
SELECT 'write your query here' AS todo;

-- E5 Customers who have NO tickets (hint: LEFT JOIN ... WHERE t.id IS NULL).
--    Check: Neha Gupta and Rohan Das.
SELECT 'write your query here' AS todo;

-- E6 Orders that are late: expected_delivery is before today and the order is not delivered, cancelled or returned.
--    Check: ORD-1003 only.
SELECT 'write your query here' AS todo;

-- E7 The percentage of tickets that are high priority, rounded to 1 decimal.
--    Check: 41.7
SELECT 'write your query here' AS todo;

-- E8 Number of tickets opened per day (hint: created_at::date), newest day first.
--    Check: one row per day; the counts add up to 12.
SELECT 'write your query here' AS todo;

-- E9 The SECOND newest ticket of each customer (hint: ROW_NUMBER ... = 2).
--    Check: 2 rows (one for Priya Sharma, one for Sana Khan).
SELECT 'write your query here' AS todo;

-- E10 The average age of unresolved tickets, in days, rounded to 1 decimal
--     (hint: EXTRACT(EPOCH FROM now() - created_at) / 86400).
--    Check: about 3.3
SELECT 'write your query here' AS todo;

-- E11 Inside a transaction: delete resolved tickets older than 14 days, look, then ROLL BACK (undo).
--     Write: BEGIN;  DELETE ... ;  SELECT COUNT(*) FROM tickets;  ROLLBACK;  SELECT COUNT(*) FROM tickets;
--    Check: 10 inside the transaction, 12 again after ROLLBACK. Their events are deleted too (ON DELETE CASCADE).
SELECT 'write your query here' AS todo;

-- E12 With a CTE (WITH ... AS): customers whose unresolved tickets outnumber their resolved tickets.
--    Check: 6 customers (Priya, Anita, Meera, Arjun, Sana, Kiran).
SELECT 'write your query here' AS todo;
