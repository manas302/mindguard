import './Sidebar.css';

export default function Sidebar({ conversationList, currentId, onSelect, onNew }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="sidebar-logo">
          <span className="sidebar-logo-dot" />
          MindGuard
        </div>
      </div>

      <button className="sidebar-new-btn" onClick={onNew}>
        <span className="sidebar-new-icon">+</span>
        New chat
      </button>

      <div className="sidebar-section-label">Recent</div>

      <nav className="sidebar-list">
        {conversationList.length === 0 && (
          <p className="sidebar-empty">No conversations yet</p>
        )}
        {conversationList.map((conv) => (
          <button
            key={conv.id}
            className={`sidebar-item ${conv.id === currentId ? 'active' : ''}`}
            onClick={() => onSelect(conv.id)}
            title={conv.title}
          >
            {conv.title || 'New chat'}
          </button>
        ))}
      </nav>
    </aside>
  );
}
