from sqlalchemy import Table, Column, Integer, Text, TIMESTAMP, func, String
from .db import metadata

reviews = Table(
    "reviews",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("contact_number", Text, nullable=False),
    Column("user_name", Text, nullable=False),
    Column("product_name", Text, nullable=False),
    Column("product_review", Text, nullable=False),
    Column("created_at", TIMESTAMP(timezone=True), server_default=func.now()),
)

conversations = Table(
    "conversations",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("contact_number", Text, unique=True, nullable=False),
    Column("state", String(50), nullable=False, default="idle"),
    Column("temp_product", Text),
    Column("temp_user_name", Text),
    Column("temp_review", Text),
    Column("updated_at", TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
)
