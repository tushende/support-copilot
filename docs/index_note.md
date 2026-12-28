# Index note (Day 11)

The query: recent urgent open tickets

```sql
SELECT * FROM tickets
WHERE status = 'open' AND priority = 'high' AND created_at > now() - interval '30 days';
```

Table size when measured: ______ rows

## Before the index (paste the EXPLAIN ANALYZE plan from step S2)

```
paste here
```

Scan type: ______________   Execution Time: ______ ms

## After the index (paste the plan from step S4)

```sql
CREATE INDEX ix_tickets_status_prio_created ON tickets (status, priority, created_at);
```

```
paste here
```

Scan type: ______________   Execution Time: ______ ms

## Result

Time saved: ______ ms (______ times faster)

One cost of this index (use the sizes from step S5):

Would you keep this index in production? Why? (1 sentence):
