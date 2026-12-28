-- Day 11 Lab 3: practice queries. Run ONE at a time and guess the result before you press Enter:
--     python scripts/sql_run.py scripts/sql/practice_queries.sql --pick 1
--     python scripts/sql_run.py scripts/sql/practice_queries.sql --list      (shows all the titles)

-- Q1 JOIN: open tickets with the customer's name and plan
SELECT t.ticket_no, c.name, c.plan, t.subject, t.priority
FROM tickets t
JOIN customers c ON c.id = t.customer_id
WHERE t.status = 'open'
ORDER BY CASE t.priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END,   -- text sorts a-z, so say the order
         t.created_at;

-- Q2 GROUP BY: how many tickets in each status
SELECT status, COUNT(*) AS tickets
FROM tickets
GROUP BY status
ORDER BY tickets DESC;

-- Q3 aggregates: orders and money per courier (NULL courier = cancelled orders)
SELECT COALESCE(courier, '(none)') AS courier,
       COUNT(*)                   AS orders,
       SUM(amount_inr)            AS total_inr,
       ROUND(AVG(amount_inr), 0)  AS avg_inr
FROM orders
GROUP BY courier
ORDER BY total_inr DESC;

-- Q4 LEFT JOIN: every customer and how many tickets they have (0 too)
SELECT c.name, COUNT(t.id) AS tickets
FROM customers c
LEFT JOIN tickets t ON t.customer_id = c.id
GROUP BY c.name
ORDER BY tickets DESC, c.name;

-- Q5 three tables: tickets about an order, with the order and the courier
SELECT t.ticket_no, c.name, o.order_no, o.item, o.status AS order_status, o.courier
FROM tickets t
JOIN customers c ON c.id = t.customer_id
JOIN orders o    ON o.id = t.order_id
ORDER BY t.ticket_no;

-- Q6 window function: the newest ticket of each customer (ROW_NUMBER restarts for every customer)
SELECT name, ticket_no, subject, created_at
FROM (
    SELECT c.name, t.ticket_no, t.subject, t.created_at,
           ROW_NUMBER() OVER (PARTITION BY t.customer_id ORDER BY t.created_at DESC) AS rn
    FROM tickets t
    JOIN customers c ON c.id = t.customer_id
) x
WHERE rn = 1
ORDER BY created_at DESC;

-- Q7 window function: rank customers by total spend, and a running total over the ranking
SELECT name, spend,
       RANK()     OVER (ORDER BY spend DESC) AS spend_rank,
       SUM(spend) OVER (ORDER BY spend DESC) AS running_total
FROM (
    SELECT c.name, SUM(o.amount_inr) AS spend
    FROM customers c
    JOIN orders o ON o.customer_id = c.id
    WHERE o.status NOT IN ('cancelled', 'returned')
    GROUP BY c.name
) s
ORDER BY spend_rank;

-- Q8 transaction: resolve TKT-503 AND write its event, as one unit (both or neither)
BEGIN;
UPDATE tickets SET status = 'resolved', resolved_at = now() WHERE ticket_no = 'TKT-503';
INSERT INTO ticket_events (ticket_id, event) SELECT id, 'status -> resolved' FROM tickets WHERE ticket_no = 'TKT-503';
COMMIT;
SELECT t.ticket_no, t.status, e.event, e.at
FROM tickets t JOIN ticket_events e ON e.ticket_id = t.id
WHERE t.ticket_no = 'TKT-503' ORDER BY e.at;

-- Q9 constraints protect the data: this INSERT must FAIL (there is no priority 'urgent')
INSERT INTO tickets (ticket_no, customer_id, subject, body, priority)
VALUES ('TKT-999', 1, 'Test', 'Test', 'urgent');

-- Q10 a foreign key protects the data: this INSERT must FAIL (there is no customer 999)
INSERT INTO tickets (ticket_no, customer_id, subject, body) VALUES ('TKT-998', 999, 'Test', 'Test');
