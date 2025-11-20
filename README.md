# WhatsApp Product Review Collector — Backend Guide

This backend receives WhatsApp messages using Twilio Sandbox, asks the user
three questions (product, name, review), and stores the review in PostgreSQL.
The frontend can fetch the reviews using the /api/reviews endpoint.

---

# 1. How to Run the Backend (Easy Steps)

## OPTION 1 — Run using Docker (Recommended)

1. Open terminal inside the project folder.
2. Run the command below:

   docker-compose up --build

3. This starts:
   - FastAPI backend → http://localhost:8000
   - PostgreSQL database
   - Adminer DB tool → http://localhost:8080

4. Open this link to check backend is running:

   http://localhost:8000/docs

---

## OPTION 2 — Run locally without Docker

1. Install requirements:

   cd backend
   pip install -r requirements.txt

2. Set database URL:

   DATABASE_URL=postgresql://postgres:postgres@localhost:5432/postgres

3. Start the FastAPI server:

   uvicorn app.main:app --reload

Backend will run at:

   http://localhost:8000

---

# 2. Connecting WhatsApp (Twilio Sandbox)

1. Run ngrok:

   ngrok http 8000

2. Copy the HTTPS URL that ngrok gives you.

3. Go to Twilio Sandbox settings → paste this URL into:

   WHEN A MESSAGE COMES IN:
   https://your-ngrok-id.ngrok.io/webhook

4. Now send a WhatsApp message to the Twilio sandbox number.

---

# 3. WhatsApp Flow Example

User: Hi  
Server: Which product is this review for?

User: iPhone 15  
Server: What's your name?

User: Aditi  
Server: Please send your review for iPhone 15.

User: Amazing battery life!  
Server: Thanks Aditi — your review has been recorded.

---

# 4. Reviews API

GET /api/reviews → returns all stored reviews.

Example:

[
  {
    "id": 1,
    "contact_number": "+1415XXXXXXX",
    "user_name": "Aditi",
    "product_name": "iPhone 15",
    "product_review": "Amazing battery life",
    "created_at": "2025-11-17T12:34:56Z"
  }
]

---

# 5. Project Structure

backend/
 ├── app/
 │   ├── main.py
 │   ├── db.py
 │   ├── models.py
 │   ├── schemas.py
 │   └── twilio_utils.py
 ├── requirements.txt
 └── Dockerfile

docker-compose.yml
schema.sql

---

This README explains everything required to run the backend.
