# ER diagram: the support-copilot database (Day 11)

Paste this into https://mermaid.live (free, no sign-in) or view it in VS Code with a Mermaid preview extension.

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    CUSTOMERS ||--o{ TICKETS : raises
    ORDERS |o--o{ TICKETS : "is about (optional)"
    TICKETS ||--o{ TICKET_EVENTS : has

    CUSTOMERS {
        int id PK
        text name
        text email UK
        text city
        text plan "basic | plus | premium"
        timestamptz created_at
    }
    ORDERS {
        int id PK
        text order_no UK "ORD-1002"
        int customer_id FK
        text item
        numeric amount_inr
        text status
        text courier "NULL if cancelled"
        date expected_delivery
        timestamptz created_at
    }
    TICKETS {
        int id PK
        text ticket_no UK "TKT-501"
        int customer_id FK
        int order_id FK "NULL allowed"
        text subject
        text body
        text status "open | in_progress | resolved"
        text category
        text priority "low | medium | high"
        timestamptz created_at
        timestamptz resolved_at
    }
    TICKET_EVENTS {
        int id PK
        int ticket_id FK "ON DELETE CASCADE"
        text event
        timestamptz at
    }
```

How to read it:
- `||--o{` means one-to-many: one customer has zero or more orders. The foreign key lives on the "many" side.
- `|o--o{` means the parent is optional: a ticket may be about no order at all (order_id is NULL).
- PK = primary key, FK = foreign key, UK = unique.

## Your project (practice)

Draw the 3 to 5 main tables of YOUR capstone project the same way, below.

```mermaid
erDiagram
    THING_A ||--o{ THING_B : has
```
