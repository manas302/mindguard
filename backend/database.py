from sqlalchemy import create_engine, Column, String, Integer, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
from config import settings

engine = create_engine(settings.DB_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class Conversation(Base):
    """One chat thread. Title is auto-generated from the first user message,
    the same way Claude/ChatGPT label their sidebar entries."""
    __tablename__ = "conversations"
    id = Column(String, primary_key=True, index=True)  # UUID
    title = Column(String, default="New chat")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Message(Base):
    """Individual messages within a conversation. This is the short-term
    memory layer - full history replayed to Groq within one thread."""
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(String, index=True)
    role = Column(String)       # "user" or "assistant"
    content = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)


class UserMemory(Base):
    """Durable facts about the user, extracted periodically from conversations.
    This is the long-term memory layer - persists ACROSS conversation threads,
    unlike Message history which is scoped to a single thread."""
    __tablename__ = "user_memory"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, default="default_user")
    key = Column(String)        # e.g. "name", "ongoing_concern", "preference"
    value = Column(Text)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
