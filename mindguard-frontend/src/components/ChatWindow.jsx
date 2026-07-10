import { useEffect, useRef } from 'react';
import MessageBubble from './MessageBubble';
import TypingIndicator from './TypingIndicator';
import ChatInput from './ChatInput';
import EmptyState from './EmptyState';
import ErrorBanner from './ErrorBanner';
import './ChatWindow.css';

export default function ChatWindow({ messages, onSend, loading, error }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const hasMessages = messages.length > 0;

  return (
    <main className="chat-window">
      <header className="chat-header">
        <span className="chat-header-title">MindGuard</span>
      </header>

      {hasMessages ? (
        <div className="chat-scroll">
          <div className="chat-scroll-inner">
            {messages.map((m, i) => (
              <MessageBubble key={i} role={m.role} content={m.content} />
            ))}
            {loading && <TypingIndicator />}
            <div ref={bottomRef} />
          </div>
        </div>
      ) : (
        <EmptyState onSuggestionClick={onSend} />
      )}

      <ErrorBanner message={error} />
      <ChatInput onSend={onSend} disabled={loading} />
    </main>
  );
}
