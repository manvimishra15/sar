import { useEffect, useRef, useState } from "react";
import { Bot, MessageCircle, Send, X } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

function getStoredReports() {
  try {
    const stored = JSON.parse(localStorage.getItem("reports") || "[]");
    return Array.isArray(stored) ? stored : [];
  } catch {
    return [];
  }
}

function buildReply(message, reports) {
  const text = message.toLowerCase();
  const high = reports.filter((report) => report.risk === "HIGH").length;
  const medium = reports.filter((report) => report.risk === "MEDIUM").length;
  const low = reports.filter((report) => report.risk === "LOW").length;
  const alerts = high + medium;

  if (text.includes("high risk")) {
    return `High-risk cases currently total ${high}. These cases usually reflect concentrated typologies such as structuring, offshore transfers, or crypto-linked movement and should be prioritized for analyst review.`;
  }

  if (text.includes("crypto")) {
    return "Crypto-related fraud patterns often include exchange funding spikes, rapid wallet transfers, layering through virtual asset rails, and activity routed through high-risk geographies.";
  }

  if (text.includes("cases")) {
    return `Current case distribution is ${high} high-risk, ${medium} medium-risk, and ${low} low-risk SAR records based on the latest dashboard data.`;
  }

  if (text.includes("alerts")) {
    return `The alert summary shows ${alerts} active monitoring signals derived from high and medium-risk SAR activity. High-risk cases contribute the most urgent alert load.`;
  }

  return "I can help summarize AML risks, case distribution, crypto activity patterns, and active alerts across the dashboard.";
}

export default function ChatBot() {
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([
    {
      id: "welcome",
      role: "bot",
      content: "Hi 👋 I'm AML Assistant. Ask me about risks, cases, crypto activity, or alerts.",
    },
  ]);
  const [typing, setTyping] = useState(false);
  const [hovered, setHovered] = useState(false);
  const scrollRef = useRef(null);

  useEffect(() => {
    if (!scrollRef.current) return;
    scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
  }, [messages, typing, open]);

  const handleSend = () => {
    const trimmed = input.trim();
    if (!trimmed) return;

    const userMessage = {
      id: `user-${Date.now()}`,
      role: "user",
      content: trimmed,
    };

    setMessages((current) => [...current, userMessage]);
    setInput("");
    setTyping(true);

    window.setTimeout(() => {
      setMessages((current) => [
        ...current,
        {
          id: `bot-${Date.now()}`,
          role: "bot",
          content: buildReply(trimmed, getStoredReports()),
        },
      ]);
      setTyping(false);
    }, 600);
  };

  return (
    <>
      <style>{`
        @keyframes chatbot-pulse {
          0% { transform: scale(1); }
          50% { transform: scale(1.08); }
          100% { transform: scale(1); }
        }
      `}</style>

      <div style={{ position: "fixed", bottom: "30px", right: "30px", zIndex: 9999 }}>
        {open ? (
          <div
            style={{
              position: "fixed",
              bottom: "100px",
              right: "30px",
              width: "360px",
              height: "460px",
            }}
            className="flex flex-col overflow-hidden rounded-2xl border border-border bg-card shadow-2xl"
          >
            <div className="flex items-center justify-between border-b bg-muted/30 px-4 py-3">
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/10">
                  <Bot className="h-5 w-5 text-primary" />
                </div>
                <div>
                  <p className="text-sm font-semibold">AML Assistant</p>
                  <p className="text-xs text-muted-foreground">Security-aware guidance</p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setOpen(false)}
                className="rounded-md p-1 text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div ref={scrollRef} className="flex-1 space-y-3 overflow-y-auto bg-background/70 p-4">
              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-6 shadow-sm ${
                    message.role === "user"
                      ? "ml-auto bg-primary text-primary-foreground"
                      : "bg-muted text-foreground"
                  }`}
                >
                  {message.content}
                </div>
              ))}
              {typing ? (
                <div className="max-w-[85%] rounded-2xl bg-muted px-4 py-3 text-sm text-foreground shadow-sm">
                  AML Assistant is typing...
                </div>
              ) : null}
            </div>

            <div className="border-t bg-card p-3">
              <div className="flex items-center gap-2">
                <Input
                  value={input}
                  onChange={(event) => setInput(event.target.value)}
                  onKeyDown={(event) => {
                    if (event.key === "Enter") {
                      event.preventDefault();
                      handleSend();
                    }
                  }}
                  placeholder="Ask about high risk, crypto, cases, or alerts"
                  className="h-10"
                />
                <Button size="icon" onClick={handleSend} className="shrink-0">
                  <Send className="h-4 w-4" />
                </Button>
              </div>
            </div>
          </div>
        ) : null}

        <div style={{ position: "relative", display: "flex", justifyContent: "flex-end" }}>
          {hovered && !open ? (
            <div className="pointer-events-none absolute right-[74px] top-1/2 -translate-y-1/2 rounded-full bg-slate-900 px-3 py-1.5 text-xs font-medium text-white shadow-lg">
              Ask AML Assistant
            </div>
          ) : null}

          <button
            type="button"
            onClick={() => setOpen((current) => !current)}
            onMouseEnter={() => setHovered(true)}
            onMouseLeave={() => setHovered(false)}
            style={{
              position: "fixed",
              bottom: "30px",
              right: "30px",
              width: "60px",
              height: "60px",
              background: "linear-gradient(135deg, #1e293b, #2563eb)",
              color: "white",
              borderRadius: "50%",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: "24px",
              cursor: "pointer",
              boxShadow: "0 10px 25px rgba(0,0,0,0.3)",
              zIndex: 9999,
              transition: "all 0.3s ease",
              transform: hovered ? "scale(1.1)" : "scale(1)",
              animation: hovered ? "none" : "chatbot-pulse 2s infinite",
              border: "none",
            }}
            aria-label="Ask AML Assistant"
            title="Ask AML Assistant"
          >
            <MessageCircle className="h-7 w-7" />
          </button>
        </div>
      </div>
    </>
  );
}
