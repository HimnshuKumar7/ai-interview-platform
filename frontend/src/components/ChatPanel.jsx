import { useEffect, useRef, useState } from "react";

function MessageBubble({ msg }) {
  const isAI = msg.sender === "ai";
  const isHint = msg.type === "hint";
  return (
    <div className={`flex ${isAI ? "justify-start" : "justify-end"}`}>
      <div
        className={`max-w-[85%] rounded-lg px-3 py-2 text-sm font-body ${
          isAI
            ? isHint
              ? "bg-warn/10 border border-warn/30 text-[#F4DCC0]"
              : "bg-surface border border-line text-[#D7DAE4]"
            : "bg-signal/10 border border-signal/30 text-[#E7E9F0]"
        }`}
      >
        <div className="font-mono text-[10px] uppercase tracking-wider text-ash mb-1">
          {isAI ? (isHint ? "hint" : "interviewer") : "you"}
        </div>
        {msg.message}
      </div>
    </div>
  );
}

export default function ChatPanel({ messages, onSend, onRequestHint, hintsUsed, disabled }) {
  const [draft, setDraft] = useState("");
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSend = () => {
    const text = draft.trim();
    if (!text || disabled) return;
    onSend(text);
    setDraft("");
  };

  return (
    <div className="flex flex-col h-full border border-line rounded-lg bg-surface overflow-hidden">
      <div className="flex items-center justify-between px-3 py-2 border-b border-line">
        <span className="font-mono text-xs uppercase tracking-wider text-ash">AI Interviewer</span>
        <button
          onClick={onRequestHint}
          disabled={disabled}
          className="font-mono text-xs px-2 py-1 rounded border border-warn/40 text-warn hover:bg-warn/10 disabled:opacity-40 disabled:cursor-not-allowed transition"
        >
          Get a hint ({hintsUsed} used)
        </button>
      </div>

      <div ref={scrollRef} className="flex-1 overflow-y-auto px-3 py-3 space-y-2">
        {messages.length === 0 && (
          <p className="font-body text-sm text-ash italic">
            Ask a clarifying question or request a hint to get started.
          </p>
        )}
        {messages.map((m, i) => (
          <MessageBubble key={i} msg={m} />
        ))}
      </div>

      <div className="flex items-center gap-2 px-3 py-2 border-t border-line">
        <input
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSend()}
          disabled={disabled}
          placeholder="Ask the interviewer something…"
          className="flex-1 bg-raised border border-line rounded px-3 py-2 text-sm font-body focus:outline-none focus:ring-1 focus:ring-signal disabled:opacity-50"
        />
        <button
          onClick={handleSend}
          disabled={disabled || !draft.trim()}
          className="font-mono text-xs px-3 py-2 rounded bg-signal/10 border border-signal/40 text-signal hover:bg-signal/20 disabled:opacity-40 disabled:cursor-not-allowed transition"
        >
          Send
        </button>
      </div>
    </div>
  );
}
