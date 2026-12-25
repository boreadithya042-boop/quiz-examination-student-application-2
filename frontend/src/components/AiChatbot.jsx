import React, { useEffect, useRef, useState } from 'react';
import { api } from '../api';
import { SparkleIcon } from './Icons';
import SafeMarkdown from './SafeMarkdown';

export default function AiChatbot({
  open,
  onToggle,
  sessionId,
  studentKey,
  context,
  queuedPrompt,
  onClearQueuedPrompt,
}) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [geminiConfigured, setGeminiConfigured] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    if (!sessionId) return;
    api
      .getChatHistory(sessionId)
      .then((res) => {
        setGeminiConfigured(!!res.gemini_configured);
        if (res.messages?.length > 0) {
          setMessages(res.messages);
        } else {
          setMessages([
            {
              id: 'welcome',
              role: 'assistant',
              content:
                '### Hi! I am your Gemini AI Exam Tutor\nAsk me to summarize any **JNTU R22** unit, explain formulas/algorithms, write 5-mark or 10-mark exam answers, or quiz you rapidly!',
            },
          ]);
        }
      })
      .catch(() => {});
  }, [sessionId]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, open, sending]);

  const sendMessage = async (text) => {
    const clean = String(text || '').trim();
    if (!clean || sending) return;

    const userTemp = { id: `u-${Date.now()}`, role: 'user', content: clean };
    setMessages((prev) => [...prev, userTemp]);
    setInput('');
    setSending(true);

    try {
      const res = await api.sendChat({
        message: clean,
        session_id: sessionId,
        student_key: studentKey,
        context,
      });
      setGeminiConfigured(!!res.gemini_configured);
      setMessages((prev) => [...prev, res.reply]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          role: 'assistant',
          content:
            'I could not reach the backend API right now. Please make sure the Django server is running.',
        },
      ]);
    } finally {
      setSending(false);
    }
  };

  useEffect(() => {
    if (open && queuedPrompt) {
      sendMessage(queuedPrompt);
      onClearQueuedPrompt();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open, queuedPrompt]);

  const contextLabel = context?.subject_name
    ? `${context.college_code || 'GNITC'} · ${context.branch_code} S${context.semester_number} · ${context.subject_name}`
    : `${context?.college_code || 'GNITC'} · ${context?.branch_code || 'CSE'} · JNTU R22`;

  const quickPrompts = context?.subject_name
    ? [
        `Last minute prep plan for ${context.subject_name}`,
        `Key 10-mark questions in Unit 1`,
        'R22 grading & SGPA rules',
      ]
    : ['Last minute prep plan', 'JNTU R22 grading & SGPA rules', 'How to write 10-mark answers'];

  return (
    <>
      {open && (
        <div className="chat-drawer" role="dialog" aria-label="Gemini AI Study Tutor">
          <div className="chat-header">
            <div>
              <h3>✨ Gemini AI Tutor</h3>
              <span>
                {contextLabel} · {geminiConfigured ? 'Live Gemini' : 'Smart Mode'}
              </span>
            </div>
            <button type="button" className="btn btn-ghost btn-sm" onClick={onToggle}>
              ✕
            </button>
          </div>

          <div className="chat-body">
            {messages.map((m) => (
              <div key={m.id} className={`chat-msg chat-msg--${m.role}`}>
                {m.role === 'assistant' ? (
                  <SafeMarkdown text={m.content} />
                ) : (
                  m.content
                )}
              </div>
            ))}
            {sending && (
              <div className="chat-msg chat-msg--assistant" style={{ color: 'var(--text-muted)' }}>
                Thinking...
              </div>
            )}
            <div ref={endRef} />
          </div>

          <div className="chat-quick-chips">
            {quickPrompts.map((qp) => (
              <button
                key={qp}
                type="button"
                className="chat-chip"
                onClick={() => sendMessage(qp)}
              >
                {qp}
              </button>
            ))}
          </div>

          <form
            className="chat-input-row"
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage(input);
            }}
          >
            <input
              type="text"
              className="chat-input"
              placeholder="Ask about any R22 topic..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
            />
            <button type="submit" className="btn btn-amber btn-sm" disabled={sending}>
              Send
            </button>
          </form>
        </div>
      )}

      <button type="button" className="chat-fab" onClick={onToggle}>
        <SparkleIcon size={15} />
        <span>{open ? 'Close Tutor' : 'Ask AI Tutor'}</span>
      </button>
    </>
  );
}
