# Day 3 Lab 1: weak prompts and your strong versions

How to use this file:
- Each task has a WEAK prompt (leave it as it is) and a STRONG prompt (you write it).
- Write your STRONG prompt under the "### STRONG" line, replacing the WRITE YOUR STRONG PROMPT HERE line.
- Use the six parts: Role, Task, Context, Constraints, Format, Examples.
- Put customer text between triple quotes """like this""" so the model knows it is data.
- Tasks 1 and 2 are done for you as examples.
- Then run:  python scripts/ab_prompts.py

## Task 1: refund explanation

### WEAK
Write about refunds.

### STRONG
Role: customer support writer.
Task: write a 3-sentence customer-facing explanation of our refund policy.
Context: annual plans can be refunded within 30 days, monthly plans within 7 days, duplicate charges are refunded in full within 5 business days.
Constraints: friendly, no jargon, no promises beyond the policy.
Format: plain text, exactly 3 sentences.

## Task 2: fix a ticket

### WEAK
Fix this ticket: The export button does nothing in Firefox.

### STRONG
Role: support triage assistant.
Task: read the ticket between triple quotes and give the likely cause and the next step.
Constraints: at most 2 sentences; never ask the customer for passwords.
Format: Cause: ... Next step: ...
"""The export button does nothing in Firefox."""

## Task 3: summarise a thread

### WEAK
Summarise this: Customer: my parcel has not moved for 6 days. Agent: we have asked the courier. Customer: it is a birthday gift and I need it by Friday. Agent: the courier says it is lost.

### STRONG
WRITE YOUR STRONG PROMPT HERE

## Task 4: reply to a customer

### WEAK
Reply to this customer: I was charged twice for my March invoice and I am very angry.

### STRONG
WRITE YOUR STRONG PROMPT HERE

## Task 5: is it urgent?

### WEAK
Is this urgent? Our API returns 500 errors since this morning and production is down.

### STRONG
WRITE YOUR STRONG PROMPT HERE
