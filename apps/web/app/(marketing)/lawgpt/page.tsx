"use client";

import { useCallback, useEffect, useRef, useState } from "react";

type Role = "user" | "assistant";
type AssistantMessageType = "answer" | "document" | "question" | "error";

interface AssistantArtifact {
  type: AssistantMessageType;
  downloadUrl?: string | null;
  questions?: string[];
  disclaimer?: string;
  preview?: string;
}

interface Message {
  id: string;
  role: Role;
  content: string;
  createdAt: Date;
  artifact?: AssistantArtifact;
}

interface Thread {
  id: string;
  title: string;
  messages: Message[];
  createdAt: Date;
}

const SUGGESTIONS = [
  "What are my rights if my employer has not paid my salary for 2 months?",
  "How do I file an FIR and what usually happens next?",
  "Draft an NDA for a startup sharing product demos with an investor.",
  "Create a service agreement for website development in India.",
  "My landlord is refusing to return the security deposit. What can I do?",
  "Draft a rental agreement for a flat in Hyderabad.",
];

function uid() {
  return Math.random().toString(36).slice(2, 10);
}

function formatTime(date: Date) {
  return date.toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit" });
}

function renderMarkdown(text: string): string {
  return text
    .replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g, '<a href="$2" target="_blank" rel="noreferrer">$1</a>')
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/`(.*?)`/g, "<code>$1</code>")
    .replace(/\n/g, "<br/>");
}

function isLikelyDocumentRequest(text: string) {
  return /\b(create|draft|generate|agreement|contract|nda|rental|employment|service)\b/i.test(text);
}

function TypingDots() {
  return (
    <span style={{ display: "inline-flex", gap: "3px", alignItems: "center", padding: "2px 0" }}>
      {[0, 1, 2].map((i) => (
        <span
          key={i}
          style={{
            width: 6,
            height: 6,
            borderRadius: "50%",
            background: "var(--primary)",
            animation: "lawgpt-bounce 1.2s ease-in-out infinite",
            animationDelay: `${i * 0.2}s`,
            display: "inline-block",
          }}
        />
      ))}
    </span>
  );
}

function DetailList({ items }: { items: string[] }) {
  if (items.length === 0) {
    return null;
  }

  return (
    <div style={{ marginTop: "0.85rem", display: "grid", gap: "0.45rem" }}>
      {items.map((item) => (
        <div
          key={item}
          style={{
            padding: "0.45rem 0.65rem",
            borderRadius: 12,
            background: "color-mix(in srgb, var(--surface-strong) 65%, white)",
            color: "var(--text-muted)",
            fontSize: "0.78rem",
            lineHeight: 1.45,
          }}
        >
          {item}
        </div>
      ))}
    </div>
  );
}

function MessageBubble({
  msg,
  isLoading,
}: {
  msg: Message;
  isLoading?: boolean;
}) {
  const isUser = msg.role === "user";
  const artifact = msg.artifact;
  const questions = artifact?.questions ?? [];

  return (
    <div
      style={{
        display: "flex",
        flexDirection: isUser ? "row-reverse" : "row",
        gap: "0.6rem",
        alignItems: "flex-end",
        marginBottom: "1.1rem",
      }}
    >
      <div
        style={{
          width: 32,
          height: 32,
          borderRadius: "50%",
          flexShrink: 0,
          background: isUser
            ? "linear-gradient(135deg, var(--accent), #f97316)"
            : "linear-gradient(135deg, var(--primary), var(--primary-strong))",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: "0.7rem",
          fontWeight: 800,
          color: "white",
          letterSpacing: "0.02em",
        }}
      >
        {isUser ? "YOU" : "AI"}
      </div>

      <div
        style={{
          maxWidth: "76%",
          padding: "0.85rem 1rem",
          borderRadius: isUser ? "18px 4px 18px 18px" : "4px 18px 18px 18px",
          background: isUser
            ? "linear-gradient(135deg, var(--primary), var(--primary-strong))"
            : "color-mix(in srgb, var(--surface) 95%, white 5%)",
          color: isUser ? "white" : "var(--text)",
          border: isUser ? "none" : "1px solid var(--border)",
          boxShadow: "0 2px 8px rgba(0,0,0,0.06)",
          fontSize: "0.93rem",
          lineHeight: 1.65,
          wordBreak: "break-word",
        }}
      >
        {isLoading && !msg.content ? (
          <TypingDots />
        ) : (
          <span dangerouslySetInnerHTML={{ __html: renderMarkdown(msg.content) }} />
        )}

        {!isUser && artifact?.type === "document" && artifact.downloadUrl && (
          <div style={{ marginTop: "0.9rem" }}>
            <a
              href={artifact.downloadUrl}
              target="_blank"
              rel="noreferrer"
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: "0.45rem",
                padding: "0.6rem 0.85rem",
                borderRadius: 12,
                background: "var(--primary)",
                color: "white",
                textDecoration: "none",
                fontSize: "0.82rem",
                fontWeight: 700,
              }}
            >
              Download PDF
            </a>
          </div>
        )}

        {!isUser && artifact?.type === "question" && questions.length > 0 && (
          <div style={{ marginTop: "0.9rem" }}>
            <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--text-muted)" }}>
              I still need
            </div>
            <DetailList items={questions} />
          </div>
        )}

        <div
          style={{
            marginTop: "0.35rem",
            fontSize: "0.7rem",
            opacity: 0.6,
            textAlign: isUser ? "right" : "left",
          }}
        >
          {formatTime(msg.createdAt)}
        </div>
      </div>
    </div>
  );
}

export default function LawGptPage() {
  const [threads, setThreads] = useState<Thread[]>([]);
  const [activeThreadId, setActiveThreadId] = useState<string | null>(null);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const activeThread = threads.find((thread) => thread.id === activeThreadId) ?? null;

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [activeThread?.messages]);

  const newThread = useCallback(() => {
    const thread: Thread = {
      id: uid(),
      title: "New conversation",
      messages: [],
      createdAt: new Date(),
    };
    setThreads((prev) => [thread, ...prev]);
    setActiveThreadId(thread.id);
  }, []);

  useEffect(() => {
    newThread();
  }, [newThread]);

  const sendMessage = useCallback(
    async (content: string) => {
      if (!content.trim() || isLoading) {
        return;
      }

      let threadId = activeThreadId;
      if (!threadId) {
        const thread: Thread = {
          id: uid(),
          title: content.slice(0, 42),
          messages: [],
          createdAt: new Date(),
        };
        setThreads((prev) => [thread, ...prev]);
        setActiveThreadId(thread.id);
        threadId = thread.id;
      }

      const userMessage: Message = {
        id: uid(),
        role: "user",
        content: content.trim(),
        createdAt: new Date(),
      };
      const assistantId = uid();
      const assistantPlaceholder: Message = {
        id: assistantId,
        role: "assistant",
        content: isLikelyDocumentRequest(content) ? "Collecting the document details I need..." : "",
        createdAt: new Date(),
      };

      setThreads((prev) =>
        prev.map((thread) =>
          thread.id === threadId
            ? {
                ...thread,
                title:
                  thread.messages.length === 0
                    ? content.slice(0, 42) + (content.length > 42 ? "..." : "")
                    : thread.title,
                messages: [...thread.messages, userMessage, assistantPlaceholder],
              }
            : thread
        )
      );
      setInput("");
      setIsLoading(true);

      try {
        const allMessages = [
          ...(activeThread?.messages ?? []).map((message) => ({
            role: message.role,
            content: message.content,
          })),
          { role: "user" as const, content: content.trim() },
        ];

        const response = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ messages: allMessages, threadId }),
        });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(payload?.error || payload?.message || `Server error: ${response.status}`);
        }

        setThreads((prev) =>
          prev.map((thread) =>
            thread.id === threadId
              ? {
                  ...thread,
                  messages: thread.messages.map((message) =>
                    message.id === assistantId
                      ? {
                          ...message,
                          content: payload.message,
                          artifact: {
                            type: payload.type,
                            downloadUrl: payload.download_url,
                            questions: payload.questions || [],
                            disclaimer: payload.disclaimer || undefined,
                            preview: payload.preview || undefined,
                          },
                        }
                      : message
                  ),
                }
              : thread
          )
        );
      } catch (error: unknown) {
        const message = error instanceof Error ? error.message : "Unknown error";
        setThreads((prev) =>
          prev.map((thread) =>
            thread.id === threadId
              ? {
                  ...thread,
                  messages: thread.messages.map((item) =>
                    item.id === assistantId
                      ? {
                          ...item,
                          content: `I could not process that request: ${message}`,
                          artifact: {
                            type: "error",
                          },
                        }
                      : item
                  ),
                }
              : thread
          )
        );
      } finally {
        setIsLoading(false);
      }
    },
    [activeThread, activeThreadId, isLoading]
  );

  const handleKeyDown = (event: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      void sendMessage(input);
    }
  };

  return (
    <>
      <style>{`
        @keyframes lawgpt-bounce {
          0%, 80%, 100% { transform: translateY(0); opacity: 0.4; }
          40% { transform: translateY(-5px); opacity: 1; }
        }
        @keyframes fadein {
          from { opacity: 0; transform: translateY(8px); }
          to { opacity: 1; transform: translateY(0); }
        }
        .lawgpt-msg { animation: fadein 0.25s ease; }
        .lawgpt-thread-item {
          padding: 0.6rem 0.8rem;
          border-radius: var(--radius-sm);
          cursor: pointer;
          transition: background 0.15s;
          font-size: 0.82rem;
          color: var(--text-muted);
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
          border: 1px solid transparent;
        }
        .lawgpt-thread-item:hover {
          background: color-mix(in srgb, var(--surface-strong) 70%, transparent);
        }
        .lawgpt-thread-item.active {
          background: color-mix(in srgb, var(--primary) 10%, transparent);
          border-color: color-mix(in srgb, var(--primary) 30%, transparent);
          color: var(--primary);
          font-weight: 600;
        }
        .lawgpt-suggestion {
          display: inline-flex;
          padding: 0.5rem 0.85rem;
          border-radius: 999px;
          border: 1px solid var(--border);
          background: color-mix(in srgb, var(--surface) 80%, transparent);
          color: var(--text-muted);
          font-size: 0.8rem;
          cursor: pointer;
          transition: border-color 0.15s, color 0.15s, background 0.15s;
          line-height: 1.4;
        }
        .lawgpt-suggestion:hover {
          border-color: var(--primary);
          color: var(--primary);
          background: color-mix(in srgb, var(--primary) 8%, transparent);
        }
        .lawgpt-textarea {
          flex: 1;
          resize: none;
          border: none;
          outline: none;
          background: transparent;
          color: var(--text);
          font-size: 0.93rem;
          line-height: 1.6;
          min-height: 22px;
          max-height: 140px;
          overflow-y: auto;
          padding: 0;
        }
        .lawgpt-send-btn {
          background: var(--primary);
          color: white;
          border: none;
          border-radius: 50%;
          width: 40px;
          height: 40px;
          flex-shrink: 0;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: background 0.15s, transform 0.1s;
        }
        .lawgpt-send-btn:hover:not(:disabled) {
          background: var(--primary-strong);
          transform: scale(1.06);
        }
        .lawgpt-send-btn:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }
      `}</style>

      <div
        style={{
          display: "flex",
          height: "calc(100dvh - var(--header-h, 68px))",
          overflow: "hidden",
        }}
      >
        <aside
          style={{
            width: sidebarOpen ? 260 : 0,
            minWidth: sidebarOpen ? 260 : 0,
            overflow: "hidden",
            transition: "width 0.25s ease, min-width 0.25s ease",
            background: "color-mix(in srgb, var(--surface) 97%, white)",
            borderRight: "1px solid var(--border)",
            display: "flex",
            flexDirection: "column",
          }}
        >
          <div style={{ padding: "1rem", flexShrink: 0 }}>
            <div style={{ display: "flex", alignItems: "center", gap: "0.6rem", marginBottom: "1rem" }}>
              <div
                style={{
                  width: 32,
                  height: 32,
                  borderRadius: 10,
                  background: "linear-gradient(135deg, var(--primary), var(--primary-strong))",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  color: "white",
                  fontWeight: 800,
                  fontSize: "0.75rem",
                }}
              >
                LAW
              </div>
              <span style={{ fontWeight: 800, fontSize: "1rem", letterSpacing: "0.01em" }}>LawGPT</span>
            </div>

            <button
              onClick={newThread}
              style={{
                display: "flex",
                alignItems: "center",
                gap: "0.5rem",
                width: "100%",
                padding: "0.6rem 0.8rem",
                borderRadius: "var(--radius-sm)",
                border: "1px dashed var(--border)",
                background: "transparent",
                cursor: "pointer",
                color: "var(--text-muted)",
                fontSize: "0.83rem",
                fontWeight: 600,
              }}
            >
              <span style={{ fontSize: "1.1rem", lineHeight: 1 }}>+</span>
              New conversation
            </button>
          </div>

          <div style={{ flex: 1, overflowY: "auto", padding: "0 0.75rem 1rem" }}>
            {threads.map((thread) => (
              <div
                key={thread.id}
                className={`lawgpt-thread-item${thread.id === activeThreadId ? " active" : ""}`}
                onClick={() => setActiveThreadId(thread.id)}
                title={thread.title}
              >
                Chat: {thread.title}
              </div>
            ))}
          </div>

          <div
            style={{
              padding: "0.75rem 1rem",
              borderTop: "1px solid var(--border)",
              fontSize: "0.7rem",
              color: "var(--text-muted)",
              lineHeight: 1.5,
            }}
          >
            LawGPT provides general legal information, not formal legal advice. Consult a qualified advocate for your
            specific matter.
          </div>
        </aside>

        <main
          style={{
            flex: 1,
            display: "flex",
            flexDirection: "column",
            overflow: "hidden",
            background: "var(--background)",
          }}
        >
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "0.75rem",
              padding: "0.75rem 1.25rem",
              borderBottom: "1px solid var(--border)",
              background: "color-mix(in srgb, var(--surface) 90%, transparent)",
              flexShrink: 0,
            }}
          >
            <button
              onClick={() => setSidebarOpen((value) => !value)}
              style={{
                background: "transparent",
                border: "1px solid var(--border)",
                borderRadius: 8,
                padding: "0.35rem 0.5rem",
                cursor: "pointer",
                color: "var(--text-muted)",
                fontSize: "0.9rem",
              }}
              title="Toggle sidebar"
            >
              Menu
            </button>
            <div>
              <div style={{ fontWeight: 700, fontSize: "0.95rem" }}>LawGPT</div>
              <div style={{ fontSize: "0.7rem", color: "var(--text-muted)" }}>
                Powered by Gemini and tuned for Indian legal workflows
              </div>
            </div>
            <div
              style={{
                marginLeft: "auto",
                display: "flex",
                alignItems: "center",
                gap: "0.4rem",
                fontSize: "0.72rem",
                color: "var(--success)",
                fontWeight: 600,
              }}
            >
              <span
                style={{
                  width: 7,
                  height: 7,
                  borderRadius: "50%",
                  background: "var(--success)",
                  display: "inline-block",
                }}
              />
              Online
            </div>
          </div>

          <div
            style={{
              flex: 1,
              overflowY: "auto",
              padding: "1.5rem 1.5rem 0.5rem",
            }}
          >
            {(!activeThread || activeThread.messages.length === 0) && (
              <div
                style={{
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  justifyContent: "center",
                  minHeight: "55%",
                  textAlign: "center",
                  gap: "1.5rem",
                }}
              >
                <div
                  style={{
                    width: 72,
                    height: 72,
                    borderRadius: 20,
                    background: "linear-gradient(135deg, var(--primary), var(--primary-strong))",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    fontSize: "1.8rem",
                    boxShadow: "0 8px 32px color-mix(in srgb, var(--primary) 35%, transparent)",
                  }}
                >
                  Law
                </div>
                <div>
                  <h1
                    style={{
                      fontSize: "clamp(1.4rem, 3vw, 1.9rem)",
                      fontWeight: 800,
                      margin: "0 0 0.5rem",
                    }}
                  >
                    Ask your legal question or draft a document
                  </h1>
                  <p style={{ color: "var(--text-muted)", fontSize: "0.93rem", maxWidth: "38rem" }}>
                    LawGPT can answer India-focused legal questions, collect missing inputs, and generate downloadable
                    document drafts such as NDAs, service agreements, employment agreements, and rental agreements.
                  </p>
                </div>

                <div
                  style={{
                    display: "flex",
                    flexWrap: "wrap",
                    gap: "0.5rem",
                    justifyContent: "center",
                    maxWidth: "700px",
                  }}
                >
                  {SUGGESTIONS.map((suggestion) => (
                    <button key={suggestion} className="lawgpt-suggestion" onClick={() => void sendMessage(suggestion)}>
                      {suggestion}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {activeThread?.messages.map((message, index) => {
              const isLastAssistant =
                message.role === "assistant" &&
                index === activeThread.messages.length - 1 &&
                isLoading;
              return (
                <div key={message.id} className="lawgpt-msg">
                  <MessageBubble msg={message} isLoading={isLastAssistant} />
                </div>
              );
            })}
            <div ref={messagesEndRef} />
          </div>

          <div
            style={{
              padding: "1rem 1.5rem 1.25rem",
              borderTop: "1px solid var(--border)",
              background: "color-mix(in srgb, var(--surface) 95%, transparent)",
              flexShrink: 0,
            }}
          >
            <div
              style={{
                display: "flex",
                alignItems: "flex-end",
                gap: "0.75rem",
                background: "var(--surface)",
                border: "1.5px solid var(--border)",
                borderRadius: "var(--radius-md)",
                padding: "0.7rem 0.75rem 0.7rem 1rem",
                boxShadow: "0 2px 12px rgba(0,0,0,0.06)",
              }}
            >
              <textarea
                className="lawgpt-textarea"
                value={input}
                onChange={(event) => {
                  setInput(event.target.value);
                  event.target.style.height = "auto";
                  event.target.style.height = `${Math.min(event.target.scrollHeight, 140)}px`;
                }}
                onKeyDown={handleKeyDown}
                placeholder="Ask a legal question or describe the document you need..."
                disabled={isLoading}
                rows={1}
              />

              <button
                onClick={() => void sendMessage(input)}
                className="lawgpt-send-btn"
                disabled={!input.trim() || isLoading}
                title="Send message"
              >
                Send
              </button>
            </div>

            <p
              style={{
                textAlign: "center",
                fontSize: "0.68rem",
                color: "var(--text-muted)",
                margin: "0.5rem 0 0",
              }}
            >
              LawGPT may make mistakes. Always verify important legal positions and document terms with a licensed
              advocate.
            </p>
          </div>
        </main>
      </div>
    </>
  );
}
