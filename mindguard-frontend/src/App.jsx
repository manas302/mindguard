import Sidebar from './components/Sidebar';
import ChatWindow from './components/ChatWindow';
import { useChat } from './hooks/useChat';
import './App.css';

export default function App() {
  const {
    messages,
    send,
    loading,
    error,
    initializing,
    conversationId,
    conversationList,
    loadConversation,
    startNewConversation,
  } = useChat();

  if (initializing) {
    return (
      <div className="app-loading">
        <div className="app-loading-badge">M</div>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <Sidebar
        conversationList={conversationList}
        currentId={conversationId}
        onSelect={loadConversation}
        onNew={startNewConversation}
      />
      <ChatWindow messages={messages} onSend={send} loading={loading} error={error} />
    </div>
  );
}
