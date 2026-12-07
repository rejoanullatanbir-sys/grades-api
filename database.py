# database.py
# This file connects my app to the PostgreSQL database.
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
# load the DATABASE_URL from the .env file
load_dotenv(override=True)
DATABASE_URL = os.getenv("DATABASE_URL")
# engine = the connection to the database
engine = create_engine(DATABASE_URL)
# SessionLocal is used to make a new session
SessionLocal = sessionmaker(bind=engine, autoflush=False)
# all my models will use this Base class
class Base(DeclarativeBase):
    pass
# this function gives a database session to each request
# and closes it when the request is finished
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
