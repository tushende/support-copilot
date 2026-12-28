-- Day 11 Lab 3: the support-copilot database, written by hand in SQL.
-- 4 tables:  customers 1--* orders,  customers 1--* tickets,  orders 1--* tickets (optional),  tickets 1--* ticket_events
-- Run:  python scripts/db_setup.py        (creates the 'scratch' database and runs this file and seed.sql)

-- Start clean every time (children first, because they point to their parents)
DROP TABLE IF EXISTS ticket_events;
DROP TABLE IF EXISTS tickets;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    id          SERIAL PRIMARY KEY,                    -- surrogate key: a number the database gives each row
    name        TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE,                  -- no two customers with the same email
    city        TEXT NOT NULL,
    plan        TEXT NOT NULL DEFAULT 'basic' CHECK (plan IN ('basic', 'plus', 'premium')),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE orders (
    id                 SERIAL PRIMARY KEY,
    order_no           TEXT NOT NULL UNIQUE,           -- the business id customers see, e.g. ORD-1002
    customer_id        INT NOT NULL REFERENCES customers(id),   -- foreign key: must be an existing customer
    item               TEXT NOT NULL,
    amount_inr         NUMERIC(10, 2) NOT NULL CHECK (amount_inr >= 0),
    status             TEXT NOT NULL CHECK (status IN ('processing', 'shipped', 'out_for_delivery', 'delivered',
                                                       'delayed', 'cancelled', 'returned')),
    courier            TEXT,                           -- NULL allowed: a cancelled order has no courier
    expected_delivery  DATE,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE tickets (
    id           SERIAL PRIMARY KEY,
    ticket_no    TEXT NOT NULL UNIQUE,                 -- e.g. TKT-501
    customer_id  INT NOT NULL REFERENCES customers(id),
    order_id     INT REFERENCES orders(id),            -- optional: not every ticket is about an order
    subject      TEXT NOT NULL,
    body         TEXT NOT NULL,
    status       TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'in_progress', 'resolved')),
    category     TEXT CHECK (category IN ('billing', 'shipping', 'technical', 'account', 'other')),
    priority     TEXT CHECK (priority IN ('low', 'medium', 'high')),
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    resolved_at  TIMESTAMPTZ
);

CREATE TABLE ticket_events (
    id         SERIAL PRIMARY KEY,
    ticket_id  INT NOT NULL REFERENCES tickets(id) ON DELETE CASCADE,   -- delete a ticket -> its events go too
    event      TEXT NOT NULL,
    at         TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Indexes on the foreign keys we join and filter on most (Postgres does NOT create these by itself)
CREATE INDEX ix_orders_customer   ON orders (customer_id);
CREATE INDEX ix_tickets_customer  ON tickets (customer_id);
CREATE INDEX ix_events_ticket     ON ticket_events (ticket_id);
