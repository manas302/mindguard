import './TypingIndicator.css';

export default function TypingIndicator() {
  return (
    <div className="bubble-row assistant">
      <div className="bubble-avatar">M</div>
      <div className="typing-bubble">
        <span className="typing-dot" />
        <span className="typing-dot" />
        <span className="typing-dot" />
      </div>
    </div>
  );
}
