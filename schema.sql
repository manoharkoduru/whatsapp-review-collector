-- Postgres schema for reviews table (as required in assignment)
CREATE TABLE IF NOT EXISTS reviews (
  id SERIAL PRIMARY KEY,
  contact_number TEXT NOT NULL,
  user_name TEXT NOT NULL,
  product_name TEXT NOT NULL,
  product_review TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- conversations table to hold temporary state while collecting multi-step review
CREATE TABLE IF NOT EXISTS conversations (
  id SERIAL PRIMARY KEY,
  contact_number TEXT UNIQUE NOT NULL,
  state TEXT NOT NULL DEFAULT 'idle',
  temp_product TEXT,
  temp_user_name TEXT,
  temp_review TEXT,
  updated_at TIMESTAMPTZ DEFAULT now()
);
