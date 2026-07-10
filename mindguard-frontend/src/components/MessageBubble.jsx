import './MessageBubble.css';

export default function MessageBubble({ role, content }) {
  const isUser = role === 'user';
  return (
    <div className={`bubble-row ${isUser ? 'user' : 'assistant'}`}>
      {!isUser && <div className="bubble-avatar">M</div>}
      <div className={`bubble ${isUser ? 'bubble-user' : 'bubble-assistant'}`}>
        {content}
      </div>
    </div>
  );
}
