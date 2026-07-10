import { useState, useEffect, useCallback } from 'react';
import { sendMessage, fetchConversation, fetchAllConversations } from '../api/chatApi';

const STORAGE_KEY = 'mindguard_conv_id';

export function useChat() {
  const [conversationId, setConversationId] = useState(
    localStorage.getItem(STORAGE_KEY) || null
  );
  const [messages, setMessages] = useState([]);
  const [conversationList, setConversationList] = useState([]); // [{ id, title }]
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [initializing, setInitializing] = useState(true);

  const loadConversationList = useCallback(async () => {
    try {
      const list = await fetchAllConversations();
      setConversationList(list);
    } catch (err) {
      console.error(err);
    }
  }, []);

  const loadConversation = useCallback(async (id) => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchConversation(id);
      setMessages(data.map((m) => ({ role: m.role, content: m.content })));
      setConversationId(id);
      localStorage.setItem(STORAGE_KEY, id);
    } catch (err) {
      setError('Could not load that conversation.');
    } finally {
      setLoading(false);
    }
  }, []);

  const startNewConversation = useCallback(() => {
    setConversationId(null);
    setMessages([]);
    setError(null);
    localStorage.removeItem(STORAGE_KEY);
  }, []);

  const send = useCallback(async (text) => {
    const trimmed = text.trim();
    if (!trimmed) return;

    setError(null);
    setMessages((prev) => [...prev, { role: 'user', content: trimmed }]);
    setLoading(true);

    try {
      const data = await sendMessage(conversationId, trimmed);
      setConversationId(data.conversation_id);
      localStorage.setItem(STORAGE_KEY, data.conversation_id);
      setMessages((prev) => [...prev, { role: 'assistant', content: data.reply }]);
      loadConversationList(); // refreshes titles, including the newly generated one
    } catch (err) {
      setError('Could not reach the server. Is the backend running?');
      setMessages((prev) => prev.slice(0, -1));
    } finally {
      setLoading(false);
    }
  }, [conversationId, loadConversationList]);

  useEffect(() => {
    (async () => {
      await loadConversationList();
      if (conversationId) {
        await loadConversation(conversationId);
      }
      setInitializing(false);
    })();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return {
    messages,
    send,
    loading,
    error,
    initializing,
    conversationId,
    conversationList,
    loadConversation,
    startNewConversation,
  };
}
