const BASE_URL = import.meta.env.VITE_API_URL;

async function handle(res, fallbackMsg) {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || fallbackMsg);
  }
  return res.json();
}

export async function sendMessage(conversationId, message) {
  const res = await fetch(`${BASE_URL}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ conversation_id: conversationId, message }),
  });
  return handle(res, 'Failed to get response from server');
  // { conversation_id, reply, title }
}

export async function fetchConversation(conversationId) {
  const res = await fetch(`${BASE_URL}/api/conversations/${conversationId}`);
  return handle(res, 'Failed to load conversation');
}

export async function fetchAllConversations() {
  const res = await fetch(`${BASE_URL}/api/conversations`);
  return handle(res, 'Failed to load conversation list');
  // [{ id, title }, ...]
}
