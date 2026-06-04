

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-f432c6a3ddf44c1dab8e770547709b8c-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA1Njg5NDEsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU5MjJkLWQ5MDEtNzVlZS1iMjlhLWE2ZThiZjNhZmQ2MyJdfSwicnciOnsibnMiOlsiMDE5ZTkyMmQtZDkwMS03NWVlLWIyOWEtYTZlOGJmM2FmZDYzIl19fSwicmlkIjoiY2E3ZTAyODgtZTlkNi00MDQyLWE4ZTMtMmFiZGVmMTA2ZmJmIn0.mKdYFVHtFLFRv2zrEl1_20POOcDwyx1RPhIi7DKtV1wvuytAOasrBWkF3waiqRgZv2HhRb4-cA64p5nCcrdXAQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

