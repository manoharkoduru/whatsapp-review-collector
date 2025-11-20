import re
import os
from datetime import datetime
from fastapi import FastAPI, Request, BackgroundTasks, HTTPException
from fastapi.responses import PlainTextResponse, JSONResponse
from .db import database, engine, metadata
from .models import reviews, conversations
from .twilio_utils import extract_twilio_fields, validate_twilio_request
import sqlalchemy

app = FastAPI(title="WhatsApp Product Review Collector")
metadata.create_all(engine)

def _normalize_text(t: str) -> str:
    return t.strip()

@app.post("/webhook")
async def webhook(request: Request, background: BackgroundTasks):
    # optional validation of Twilio signature
    valid = await validate_twilio_request(request)
    if not valid:
        raise HTTPException(status_code=403, detail="Invalid Twilio signature")

    phone, text = await extract_twilio_fields(request)
    if not phone:
        raise HTTPException(status_code=400, detail="Missing From field")

    q = conversations.select().where(conversations.c.contact_number == phone)
    conv = await database.fetch_one(q)
    if conv is None:
        ins = conversations.insert().values(contact_number=phone, state="idle")
        await database.execute(ins)
        conv = await database.fetch_one(conversations.select().where(conversations.c.contact_number == phone))

    state = conv["state"]

    # Quick one-line parse 'Product | Name | Review'
    if "|" in text:
        parts = [p.strip() for p in text.split("|")]
        if len(parts) >= 3:
            product, name, review_text = parts[0], parts[1], "|".join(parts[2:])
            ins = reviews.insert().values(
                contact_number=phone,
                user_name=name,
                product_name=product,
                product_review=review_text,
                created_at=datetime.utcnow()
            )
            await database.execute(ins)
            await database.execute(conversations.update().where(conversations.c.contact_number == phone).values(
                state="idle", temp_product=None, temp_user_name=None, temp_review=None
            ))
            reply = f"Thanks {name} — your review for {product} has been recorded."
            twiml = f"<?xml version='1.0' encoding='UTF-8'?><Response><Message>{reply}</Message></Response>"
            return PlainTextResponse(twiml, media_type="application/xml")

    if state == "idle":
        await database.execute(conversations.update().where(conversations.c.contact_number == phone).values(
            state="awaiting_product"
        ))
        return PlainTextResponse("<?xml version='1.0' encoding='UTF-8'?><Response><Message>Which product is this review for?</Message></Response>", media_type="application/xml")

    elif state == "awaiting_product":
        product = _normalize_text(text)
        await database.execute(conversations.update().where(conversations.c.contact_number == phone).values(
            state="awaiting_name", temp_product=product
        ))
        return PlainTextResponse("<?xml version='1.0' encoding='UTF-8'?><Response><Message>What's your name?</Message></Response>", media_type="application/xml")

    elif state == "awaiting_name":
        name = _normalize_text(text)
        await database.execute(conversations.update().where(conversations.c.contact_number == phone).values(
            state="awaiting_review", temp_user_name=name
        ))
        conv = await database.fetch_one(conversations.select().where(conversations.c.contact_number == phone))
        product = conv["temp_product"] or "the product"
        twiml = f"<?xml version='1.0' encoding='UTF-8'?><Response><Message>Please send your review for {product}.</Message></Response>"
        return PlainTextResponse(twiml, media_type="application/xml")

    elif state == "awaiting_review":
        conv = await database.fetch_one(conversations.select().where(conversations.c.contact_number == phone))
        product = conv["temp_product"] or "Unknown"
        name = conv["temp_user_name"] or "Customer"
        review_text = _normalize_text(text)
        ins = reviews.insert().values(
            contact_number=phone,
            user_name=name,
            product_name=product,
            product_review=review_text,
            created_at=datetime.utcnow()
        )
        review_id = await database.execute(ins)
        await database.execute(conversations.update().where(conversations.c.contact_number == phone).values(
            state="idle", temp_product=None, temp_user_name=None, temp_review=None
        ))
        # notify or further processing could be here
        twiml = f"<?xml version='1.0' encoding='UTF-8'?><Response><Message>Thanks {name} -- your review for {product} has been recorded.</Message></Response>"
        return PlainTextResponse(twiml, media_type="application/xml")

    else:
        await database.execute(conversations.update().where(conversations.c.contact_number == phone).values(
            state="idle"
        ))
        return PlainTextResponse("<?xml version='1.0' encoding='UTF-8'?><Response><Message>Let's start over. Which product is this review for?</Message></Response>", media_type="application/xml")

@app.get("/api/reviews")
async def get_reviews(limit: int = 100):
    q = reviews.select().order_by(reviews.c.created_at.desc()).limit(limit)
    rows = await database.fetch_all(q)
    results = []
    for r in rows:
        results.append({
            "id": r["id"],
            "contact_number": r["contact_number"],
            "user_name": r["user_name"],
            "product_name": r["product_name"],
            "product_review": r["product_review"],
            "created_at": r["created_at"].isoformat() if r["created_at"] else None
        })
    return JSONResponse(results)

@app.on_event("startup")
async def startup():
    await database.connect()

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()
