-- Day 11 practice: does an index make a query faster? Measure it with EXPLAIN ANALYZE.
-- Run the steps one at a time:
--     python scripts/sql_run.py scripts/sql/index_experiment.sql --pick 1      (then 2, 3, 4, 5)
-- Copy the two plans (step 2 and step 4) into docs/index_note.md.

-- S1 Add 200,000 made-up tickets so the table is big enough to see a difference (takes a few seconds)
INSERT INTO tickets (ticket_no, customer_id, subject, body, status, category, priority, created_at)
SELECT 'BULK-' || g,
       floor(random() * 10)::int + 1,
       'bulk ticket ' || g,
       'bulk body',
       (ARRAY['open', 'in_progress', 'resolved'])[floor(random() * 3)::int + 1],
       (ARRAY['billing', 'shipping', 'technical', 'account', 'other'])[floor(random() * 5)::int + 1],
       (ARRAY['low', 'medium', 'high'])[floor(random() * 3)::int + 1],
       now() - (random() * interval '365 days')
FROM generate_series(1, 200000) AS g;
ANALYZE tickets;
SELECT COUNT(*) AS tickets_now FROM tickets;

-- S2 BEFORE: 'recent urgent open tickets' (a query an agent tool would run). Look for "Seq Scan" and "Execution Time".
EXPLAIN ANALYZE
SELECT * FROM tickets
WHERE status = 'open' AND priority = 'high' AND created_at > now() - interval '30 days';

-- S3 Create an index on the columns the query filters on: the '=' columns first, the range (>) column last
CREATE INDEX ix_tickets_status_prio_created ON tickets (status, priority, created_at);
ANALYZE tickets;

-- S4 AFTER: the same query. Look for "Index Scan" or "Bitmap Index Scan" and compare "Execution Time".
EXPLAIN ANALYZE
SELECT * FROM tickets
WHERE status = 'open' AND priority = 'high' AND created_at > now() - interval '30 days';

-- S5 The cost of the index: how much disk space the table and each index use
SELECT relname AS name, pg_size_pretty(pg_relation_size(oid)) AS size
FROM pg_class
WHERE relname IN ('tickets', 'tickets_pkey', 'ix_tickets_customer', 'ix_tickets_status_prio_created')
ORDER BY pg_relation_size(oid) DESC;

-- S6 Clean up: remove the bulk rows and the index (or run python scripts/db_setup.py to reset everything)
DELETE FROM tickets WHERE ticket_no LIKE 'BULK-%';
DROP INDEX IF EXISTS ix_tickets_status_prio_created;
SELECT COUNT(*) AS tickets_now FROM tickets;
