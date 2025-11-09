"""
database.py
This file handles all the database setup and communication.
It creates a SQLite database to store all job details.
"""

from datetime import datetime
from sqlalchemy import create_engine, Column, String, Integer, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# This creates a base class for defining database models
Base = declarative_base()

# Create a SQLite database file in the same folder
engine = create_engine("sqlite:///queuectl.db", echo=False)

# This is our "connection" factory for talking to the database
SessionLocal = sessionmaker(bind=engine)


class Job(Base):
    """
    Represents a background job in the queue.
    """
    __tablename__ = "jobs"

    id = Column(String, primary_key=True)
    command = Column(String, nullable=False)
    state = Column(String, default="pending")
    attempts = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Job(id={self.id}, state={self.state}, attempts={self.attempts})>"


def init_db():
    """Creates tables if they don’t already exist."""
    Base.metadata.create_all(engine)
