-- Day 11 practice: 12 query exercises on the scratch database. Write your SQL under each task, then run it:
--     python scripts/sql_run.py scripts/sql/exercises.sql --pick 1
-- Tip: run  python scripts/db_setup.py  first if you changed the data in Lab 3 (it resets everything).
-- Each task has a check, so you know when your answer is right.

-- E1 Number of tickets per category, biggest first.
--    Check: billing has 4.
SELECT category, COUNT(*) AS ticket_count
FROM tickets
GROUP BY category
ORDER BY ticket_count DESC;

-- E2 Customers with MORE than one ticket (hint: GROUP BY ... HAVING).
--    Check: 2 customers, Priya Sharma and Sana Khan, with 3 tickets each.
SELECT c.name, COUNT(*) AS ticket_count
FROM customers c
JOIN tickets t ON t.customer_id = c.id
GROUP BY c.id, c.name
HAVING COUNT(*) > 1;

-- E3 Unresolved (open or in_progress) high-priority tickets, with the customer's name and plan.
--    Check: 5 rows.
SELECT t.ticket_no, t.status, t.priority, c.name, c.plan
FROM tickets t
JOIN customers c ON c.id = t.customer_id
WHERE t.status IN ('open', 'in_progress')
  AND t.priority = 'high';

-- E4 Tickets that are not resolved and are older than 3 days.
--    Check: 3 rows (TKT-501, TKT-504, TKT-509).
SELECT ticket_no, subject, status, priority, created_at
FROM tickets
WHERE status <> 'resolved'
  AND created_at < now() - INTERVAL '3 days'
ORDER BY created_at;

-- E5 Customers who have NO tickets (hint: LEFT JOIN ... WHERE t.id IS NULL).
--    Check: Neha Gupta and Rohan Das.
SELECT c.name, c.email, c.city, c.plan
FROM customers c
LEFT JOIN tickets t ON t.customer_id = c.id
WHERE t.id IS NULL
ORDER BY c.name;

-- E6 Orders that are late: expected_delivery is before today and the order is not delivered, cancelled or returned.
--    Check: ORD-1003 only.
SELECT order_no, item, status, courier, expected_delivery
FROM orders
WHERE expected_delivery < current_date
  AND status NOT IN ('delivered', 'cancelled', 'returned')
ORDER BY expected_delivery;

-- E7 The percentage of tickets that are high priority, rounded to 1 decimal.
--    Check: 41.7
SELECT ROUND(
         COUNT(*) FILTER (WHERE priority = 'high') * 100.0 / COUNT(*),
         1
       ) AS high_priority_percentage
FROM tickets;

-- E8 Number of tickets opened per day (hint: created_at::date), newest day first.
--    Check: one row per day; the counts add up to 12.
SELECT created_at::date AS opened_on, COUNT(*) AS ticket_count
FROM tickets
GROUP BY created_at::date
ORDER BY opened_on DESC;

-- E9 The SECOND newest ticket of each customer (hint: ROW_NUMBER ... = 2).
--    Check: 2 rows (one for Priya Sharma, one for Sana Khan).
WITH ranked AS (
    SELECT c.name, t.ticket_no, t.subject, t.created_at,
           ROW_NUMBER() OVER (
               PARTITION BY t.customer_id
               ORDER BY t.created_at DESC
           ) AS rn
    FROM tickets t
    JOIN customers c ON c.id = t.customer_id
)
SELECT name, ticket_no, subject, created_at
FROM ranked
WHERE rn = 2
ORDER BY name;

-- E10 The average age of unresolved tickets, in days, rounded to 1 decimal
--     (hint: EXTRACT(EPOCH FROM now() - created_at) / 86400).
--    Check: about 3.3
SELECT ROUND(
         AVG(EXTRACT(EPOCH FROM now() - created_at) / 86400),
         1
       ) AS avg_age_days
FROM tickets
WHERE status <> 'resolved';

-- E11 Inside a transaction: delete resolved tickets older than 14 days, look, then ROLL BACK (undo).
--     Write: BEGIN;  DELETE ... ;  SELECT COUNT(*) FROM tickets;  ROLLBACK;  SELECT COUNT(*) FROM tickets;
--    Check: 10 inside the transaction, 12 again after ROLLBACK. Their events are deleted too (ON DELETE CASCADE).
BEGIN;

DELETE FROM tickets
WHERE status = 'resolved'
  AND created_at < now() - INTERVAL '14 days';

SELECT COUNT(*) FROM tickets;

ROLLBACK;

SELECT COUNT(*) FROM tickets;

-- E12 With a CTE (WITH ... AS): customers whose unresolved tickets outnumber their resolved tickets.
--    Check: 6 customers (Priya, Anita, Meera, Arjun, Sana, Kiran).
WITH counts AS (
    SELECT customer_id,
           COUNT(*) FILTER (WHERE status <> 'resolved') AS unresolved,
           COUNT(*) FILTER (WHERE status = 'resolved')  AS resolved
    FROM tickets
    GROUP BY customer_id
)
SELECT c.name, counts.unresolved, counts.resolved
FROM counts
JOIN customers c ON c.id = counts.customer_id
WHERE counts.unresolved > counts.resolved
ORDER BY c.name;
