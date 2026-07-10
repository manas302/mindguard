import uuid
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import init_db, get_db, Conversation, Message, UserMemory
from groq_service import get_groq_response, extract_memory_facts, generate_conversation_title

app = FastAPI(title="MindGuard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    init_db()


class ChatRequest(BaseModel):
    conversation_id: str | None = None
    message: str


class ChatResponse(BaseModel):
    conversation_id: str
    reply: str
    title: str


class ConversationSummary(BaseModel):
    id: str
    title: str


def get_user_facts(db: Session, user_id: str = "default_user") -> dict:
    rows = db.query(UserMemory).filter(UserMemory.user_id == user_id).all()
    return {r.key: r.value for r in rows}


def save_user_facts(db: Session, facts: dict, user_id: str = "default_user"):
    for key, value in facts.items():
        if not value:
            continue
        existing = db.query(UserMemory).filter(
            UserMemory.user_id == user_id, UserMemory.key == key
        ).first()
        if existing:
            existing.value = value
        else:
            db.add(UserMemory(user_id=user_id, key=key, value=value))
    db.commit()


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest, db: Session = Depends(get_db)):
    is_new = req.conversation_id is None
    conv_id = req.conversation_id or str(uuid.uuid4())

    if is_new:
        db.add(Conversation(id=conv_id, title="New chat"))
        db.commit()

    conversation = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    past = (
        db.query(Message)
        .filter(Message.conversation_id == conv_id)
        .order_by(Message.timestamp)
        .all()
    )
    history = [{"role": m.role, "content": m.content} for m in past]

    user_facts = get_user_facts(db)
    reply = get_groq_response(history, req.message, user_facts=user_facts)

    db.add(Message(conversation_id=conv_id, role="user", content=req.message))
    db.add(Message(conversation_id=conv_id, role="assistant", content=reply))
    db.commit()

    # Auto-title the conversation from the first exchange, like Claude/ChatGPT do
    if is_new:
        conversation.title = generate_conversation_title(req.message)
        db.commit()

    # Periodically extract long-term facts in the background of the request
    total_messages = len(history) + 2
    if total_messages % 4 == 0:
        recent = history[-4:] + [{"role": "user", "content": req.message}]
        facts = extract_memory_facts(recent)
        if facts:
            save_user_facts(db, facts)

    return ChatResponse(conversation_id=conv_id, reply=reply, title=conversation.title)


@app.get("/api/conversations/{conversation_id}")
def get_conversation(conversation_id: str, db: Session = Depends(get_db)):
    msgs = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.timestamp)
        .all()
    )
    return [{"role": m.role, "content": m.content, "time": m.timestamp} for m in msgs]


@app.get("/api/conversations", response_model=list[ConversationSummary])
def list_conversations(db: Session = Depends(get_db)):
    convs = db.query(Conversation).order_by(Conversation.updated_at.desc()).all()
    return [ConversationSummary(id=c.id, title=c.title) for c in convs]
