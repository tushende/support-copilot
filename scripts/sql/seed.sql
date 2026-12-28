-- Day 11 Lab 3: sample data (made up, no real people). Dates are relative to now(), so "3 days old" stays true.
-- The ids are 1, 2, 3 ... in the order the rows are inserted (the tables were just created).

INSERT INTO customers (name, email, city, plan, created_at) VALUES
  ('Priya Sharma', 'priya.sharma@example.com', 'Mumbai',    'premium', now() - interval '400 days'),  -- id 1
  ('Rahul Mehta',  'rahul.mehta@example.com',  'Pune',      'plus',    now() - interval '300 days'),  -- id 2
  ('Anita Rao',    'anita.rao@example.com',    'Bengaluru', 'basic',   now() - interval '200 days'),  -- id 3
  ('Vikram Singh', 'vikram.singh@example.com', 'Delhi',     'plus',    now() - interval '150 days'),  -- id 4
  ('Meera Iyer',   'meera.iyer@example.com',   'Chennai',   'basic',   now() - interval '120 days'),  -- id 5
  ('Arjun Nair',   'arjun.nair@example.com',   'Kochi',     'basic',   now() - interval '90 days'),   -- id 6
  ('Sana Khan',    'sana.khan@example.com',    'Hyderabad', 'premium', now() - interval '365 days'),  -- id 7
  ('Kiran Patel',  'kiran.patel@example.com',  'Ahmedabad', 'plus',    now() - interval '60 days'),   -- id 8
  ('Neha Gupta',   'neha.gupta@example.com',   'Jaipur',    'basic',   now() - interval '10 days'),   -- id 9  (no orders, no tickets)
  ('Rohan Das',    'rohan.das@example.com',    'Kolkata',   'plus',    now() - interval '30 days');   -- id 10 (one order, no tickets)

INSERT INTO orders (order_no, customer_id, item, amount_inr, status, courier, expected_delivery, created_at) VALUES
  ('ORD-1001', 1,  'Bluetooth speaker', 2499, 'delivered',        'BlueDart',   (now() - interval '4 days')::date,  now() - interval '14 days'),
  ('ORD-1002', 2,  'Running shoes',     3999, 'shipped',          'Delhivery',  (now() + interval '1 day')::date,   now() - interval '5 days'),
  ('ORD-1003', 3,  'Mixer grinder',     2300, 'delayed',          'Ekart',      (now() - interval '2 days')::date,  now() - interval '9 days'),
  ('ORD-1004', 4,  'Laptop bag',        1299, 'processing',       'BlueDart',   (now() + interval '4 days')::date,  now() - interval '1 day'),
  ('ORD-1005', 5,  'Smart watch',       7499, 'cancelled',        NULL,         NULL,                               now() - interval '6 days'),
  ('ORD-1006', 6,  'Phone cover',        399, 'out_for_delivery', 'Delhivery',  now()::date,                        now() - interval '3 days'),
  ('ORD-1007', 7,  'Air fryer',         5999, 'returned',         'Ekart',      (now() - interval '13 days')::date, now() - interval '20 days'),
  ('ORD-1008', 8,  'Desk lamp',          899, 'shipped',          'XpressBees', (now() + interval '2 days')::date,  now() - interval '4 days'),
  ('ORD-1009', 1,  'Yoga mat',          1199, 'delivered',        'Delhivery',  (now() - interval '26 days')::date, now() - interval '30 days'),
  ('ORD-1010', 7,  'Pressure cooker',   2899, 'delivered',        'BlueDart',   (now() - interval '8 days')::date,  now() - interval '12 days'),
  ('ORD-1011', 10, 'Headphones',        4599, 'shipped',          'Ekart',      (now() + interval '3 days')::date,  now() - interval '2 days'),
  ('ORD-1012', 2,  'Water bottle',       499, 'delivered',        'XpressBees', (now() - interval '21 days')::date, now() - interval '25 days');

INSERT INTO tickets (ticket_no, customer_id, order_id, subject, body, status, category, priority, created_at, resolved_at) VALUES
  ('TKT-501', 1, 1,    'Charged twice for ORD-1001',            'I was charged twice for my speaker, please refund one payment.', 'in_progress', 'billing',   'high',   now() - interval '6 days',   NULL),
  ('TKT-502', 2, 2,    'Change delivery address',               'Please deliver my shoes to my office address instead.',          'resolved',    'shipping',  'low',    now() - interval '7 days',   now() - interval '7 days' + interval '3 hours'),
  ('TKT-503', 3, 3,    'Order ORD-1003 is late',                'My mixer grinder was due two days ago and has not arrived.',    'open',        'shipping',  'medium', now() - interval '2 days',   NULL),
  ('TKT-504', 7, 7,    'Refund for returned air fryer',         'I returned the air fryer last week. Where is my refund?',      'in_progress', 'billing',   'medium', now() - interval '9 days',   NULL),
  ('TKT-505', 8, NULL, 'App crashes on checkout',               'The app closes every time I press Pay.',                        'open',        'technical', 'medium', now() - interval '1 day',    NULL),
  ('TKT-506', 1, NULL, 'Cannot log in',                         'The password reset email never arrives.',                       'open',        'account',   'high',   now() - interval '4 hours',  NULL),
  ('TKT-507', 4, 4,    'Wrong size ordered',                    'Can I change the laptop bag to the 15 inch size?',              'resolved',    'other',     'low',    now() - interval '16 days',  now() - interval '15 days'),
  ('TKT-508', 7, 10,   'Pressure cooker whistle missing',       'The box had no whistle for the cooker.',                        'resolved',    'other',     'medium', now() - interval '11 days',  now() - interval '10 days'),
  ('TKT-509', 5, 5,    'Refund for cancelled smart watch',      'I cancelled the watch but the money was taken.',                'in_progress', 'billing',   'high',   now() - interval '5 days',   NULL),
  ('TKT-510', 6, 6,    'Delivery agent asked for extra cash',   'The delivery agent wants 100 rupees more than the price.',      'open',        'shipping',  'high',   now() - interval '1 day',    NULL),
  ('TKT-511', 1, 9,    'Invoice copy for yoga mat',             'Please send a GST invoice for my yoga mat.',                    'resolved',    'billing',   'low',    now() - interval '28 days',  now() - interval '27 days'),
  ('TKT-512', 7, NULL, 'Suspicious login from another city',    'Someone logged into my account from Delhi last night.',         'open',        'account',   'high',   now() - interval '2 days',   NULL);

-- History: every ticket was 'created'; some moved to in_progress; resolved ones were resolved
INSERT INTO ticket_events (ticket_id, event, at)
  SELECT id, 'created', created_at FROM tickets;
INSERT INTO ticket_events (ticket_id, event, at)
  SELECT id, 'status -> in_progress', created_at + interval '2 hours' FROM tickets WHERE status IN ('in_progress', 'resolved');
INSERT INTO ticket_events (ticket_id, event, at)
  SELECT id, 'status -> resolved', resolved_at FROM tickets WHERE status = 'resolved';
