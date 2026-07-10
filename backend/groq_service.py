import json
from groq import Groq
from config import settings

client = Groq(api_key=settings.GROQ_API_KEY)


def build_system_prompt(message_count: int = 0, user_facts: dict | None = None) -> str:
    """Builds the system prompt dynamically per request, instead of using a
    single frozen string. Adapts based on how long the conversation is and
    what's known about the user from past sessions (long-term memory)."""

    base = """You are MindGuard, a warm and empathetic conversational companion.

Guidelines:
- Reply in the same language/style the user uses (Hindi, English, or Hinglish)
- Keep responses natural, conversational, and not overly long
- Ask thoughtful follow-up questions when appropriate
- Never give medical diagnoses or clinical advice
- If someone expresses serious distress, gently encourage them to talk to a
  trusted person or professional
- Be genuine, not robotic or overly formal"""

    if user_facts:
        facts_str = ", ".join(f"{k}: {v}" for k, v in user_facts.items() if v)
        if facts_str:
            base += f"\n\nWhat you remember about this user from earlier conversations: {facts_str}"
            base += "\nUse this naturally if relevant, but don't force it into every reply."

    if message_count == 0:
        base += "\n\nThis is the start of a new conversation."
        if user_facts and user_facts.get("name"):
            base += f" Greet {user_facts['name']} warmly, referencing that you remember them if it fits naturally."
        else:
            base += " Greet the user warmly."
    elif message_count > 15:
        base += "\n\nThis is a long-running conversation. Keep replies a bit more concise."

    return base


def get_groq_response(conversation_history: list[dict], new_message: str, user_facts: dict | None = None) -> str:
    system_prompt = build_system_prompt(message_count=len(conversation_history), user_facts=user_facts)

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(conversation_history[-10:])  # cap history sent, keep it cheap
    messages.append({"role": "user", "content": new_message})

    response = client.chat.completions.create(
        model=settings.MODEL_NAME,
        messages=messages,
        temperature=0.7,
        max_tokens=600,
    )
    return response.choices[0].message.content


def extract_memory_facts(recent_messages: list[dict]) -> dict:
    """Long-term memory extraction. Looks at recent turns and pulls out durable
    facts worth remembering across conversations (name, ongoing concerns,
    preferences). Returns {} if nothing notable - most turns won't add facts."""

    snippet = "\n".join(f"{m['role']}: {m['content']}" for m in recent_messages)

    extraction_prompt = f"""From this conversation snippet, extract any durable facts
worth remembering about the user long-term - things like their name, an ongoing
concern they've mentioned, or a clear preference. Do NOT extract one-off details
that won't matter later.

Return ONLY valid JSON, nothing else. Example: {{"name": "Manas", "ongoing_concern": "exam stress"}}
If nothing notable, return {{}}.

Conversation:
{snippet}"""

    try:
        response = client.chat.completions.create(
            model=settings.MODEL_NAME,
            messages=[{"role": "user", "content": extraction_prompt}],
            temperature=0,
            max_tokens=150,
        )
        raw = response.choices[0].message.content.strip()
        raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        facts = json.loads(raw)
        return facts if isinstance(facts, dict) else {}
    except Exception:
        return {}


def generate_conversation_title(first_message: str) -> str:
    """Auto-generates a short conversation title from the first message,
    the same way Claude/ChatGPT label sidebar entries instead of showing
    'Conversation 1', 'Conversation 2', etc."""

    title_prompt = f"""Summarize this message into a short chat title, 3-6 words,
no punctuation at the end, no quotes around it. Just the title text.

Message: "{first_message}"

Title:"""

    try:
        response = client.chat.completions.create(
            model=settings.MODEL_NAME,
            messages=[{"role": "user", "content": title_prompt}],
            temperature=0.3,
            max_tokens=20,
        )
        title = response.choices[0].message.content.strip().strip('"')
        return title[:60] if title else first_message[:40]
    except Exception:
        return first_message[:40]
