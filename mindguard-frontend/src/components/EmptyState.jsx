import './EmptyState.css';

const SUGGESTIONS = [
  'I had a rough day today',
  'Help me plan my evening',
  'I just want to talk to someone',
  'What can you help me with?',
];

export default function EmptyState({ onSuggestionClick }) {
  return (
    <div className="empty-state">
      <div className="empty-state-badge">M</div>
      <h1 className="empty-state-title">Hey, I'm MindGuard</h1>
      <p className="empty-state-subtitle">Start a conversation whenever you're ready.</p>

      <div className="empty-state-suggestions">
        {SUGGESTIONS.map((s) => (
          <button
            key={s}
            className="suggestion-chip"
            onClick={() => onSuggestionClick(s)}
          >
            {s}
          </button>
        ))}
      </div>
    </div>
  );
}
