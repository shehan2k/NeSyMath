"use client";
import { Fragment, useState } from "react";
import 'katex/dist/katex.min.css'; // Import KaTeX CSS
import './animations.css'; // Import our new animations
import { InlineMath } from 'react-katex'; // Import the component for rendering math


// A component to render the fluid background.
// Moved outside ChatHome to prevent re-renders on state changes (e.g., typing).
const FluidBackground = () => (
  <div aria-hidden="true" className="fixed inset-0 -z-10 overflow-hidden bg-neutral-950">
    {/* The filter container creates the "gooey" or "metaball" effect */}
    <div className="absolute inset-0 filter contrast-30 blur-3xl">
      {/* These are the blobs that create the continuous liquid flow effect. */}
      <div
        style={{ animation: 'float 8s ease-in-out infinite' }}
        className="absolute rounded-full bg-red-500/30 w-96 h-96 top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2"
      ></div>
      <div
        style={{ animation: 'float 10s ease-in-out infinite 1s' }}
        className="absolute rounded-full bg-emerald-500/30 w-80 h-80 top-1/2 left-1/2 translate-x-10 translate-y-10"
      ></div>
      <div
        style={{ animation: 'float 12s ease-in-out infinite 0.5s' }}
        className="absolute rounded-full bg-purple-500/30 w-72 h-72 top-1/2 left-1/2 -translate-x-20 -translate-y-20"
      ></div>
    </div>
  </div>
);

export default function ChatHome() {
  const [messages, setMessages] = useState<{role: 'user' | 'assistant', content: string}[]>([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  // Component to render a piece of text, parsing for LaTeX
  const TexContent = ({ text }: { text: string }) => {
    // This regex splits the string by our math delimiter ($...$) 
    // while keeping the delimited parts in the resulting array.
    const parts = text.split(/(\$.*?\$)/g);

    return (
      <Fragment>
        {parts.map((part, index) => {
          if (part.startsWith('$') && part.endsWith('$')) {
            // If the part is a math expression, render it using InlineMath.
            return <InlineMath key={index} math={part.slice(1, -1)} />;
          }
          // Otherwise, it's just plain text.
          return <span key={index}>{part}</span>;
        })}
      </Fragment>
    );
  };

  // Component to parse and structure the assistant's message
  const MessageContent = ({ content }: { content: string }) => {
    // Split the content at "**Explanation:**" to separate answer from explanation.
    const explanationSplit = content.split(/\*\*\s*Explanation:\s*\*\*/);
    const answerPart = explanationSplit[0];
    const explanationPart = explanationSplit.length > 1 ? explanationSplit[1] : null;

    // Clean the "**Symbolic Answer:**" label from the answer part.
    const cleanAnswer = answerPart.replace(/\*\*\s*Symbolic Answer:\s*\*\*/, '').trim();

    return (
      <div>
        <div className="font-bold text-lg mb-2">
          <TexContent text={cleanAnswer} />
        </div>
        {explanationPart && (
          <div className="border-t border-neutral-700 pt-2 mt-2">
            <TexContent text={explanationPart} />
          </div>
        )}
      </div>
    );
  };

  const handleSend = async () => {
    const trimmedInput = input.trim();
    if (!trimmedInput || isLoading) return;

    // Add user message
    const userMessage = { role: "user" as const, content: trimmedInput };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);

    try {
      // Assumes your backend is running on localhost:5000 and has a /api/solve endpoint
      const response = await fetch("http://127.0.0.1:5000/api/solve", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ problem: trimmedInput }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      const assistantMessage = { role: "assistant" as const, content: data.answer };
      setMessages((prev) => [...prev, assistantMessage]);

    } catch (error) {
      console.error("Failed to fetch from backend:", error);
      const errorMessage = { role: "assistant" as const, content: "Sorry, I couldn't connect to the solver. Please check the backend and try again." };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex h-screen bg-transparent text-white font-sans">
      <FluidBackground />
      {/* Sidebar */}
      <aside className="w-64 bg-black/30 backdrop-blur-sm p-4 hidden md:flex flex-col justify-between border-r border-neutral-800">
        <div>
          <button className="w-full py-2 px-4 mb-4 border border-neutral-700 rounded-lg hover:bg-neutral-800 transition text-sm">
            + New Chat
          </button>
          
          <div className="text-xs text-neutral-500 uppercase tracking-wider px-2">History</div>
          {/* History items can go here */}
        </div>
        <div className="text-sm text-neutral-400 p-2">Neuro-Symbolic v1.0</div>
      </aside>

      {/* Main Chat Area */}
      <main className="flex-1 flex flex-col justify-between h-full bg-black/10 backdrop-blur-sm">
        {/* Top Header */}
        <header className="p-4 border-b border-neutral-800 text-center font-semibold text-lg text-neutral-200">
          Math Solver AI
        </header>

        {/* Message Log */}
        <section className="flex-1 overflow-y-auto p-4 space-y-6 max-w-3xl w-full mx-auto flex flex-col">
          {messages.length === 0 ? (
            // Gemini-style intro when no messages are present
            <div className="flex-1 flex flex-col items-center justify-center text-center">
              <h1 
                style={{ animation: 'text-gradient 5s ease-in-out infinite' }}
                className="text-4xl md:text-5xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-green-400 via-cyan-400 to-purple-400 bg-[length:200%_auto]"
              >
                How Can I Help You Today?
              </h1>
            </div>
          ) : (
            // Regular message display
            <div className="flex-1 flex flex-col justify-end">
              {messages.map((msg, idx) => (
                <div 
                  key={idx} 
                  className={`flex gap-4 p-4 rounded-xl ${
                    msg.role === "user" ? "bg-neutral-800/50 ml-auto max-w-[80%]" : "bg-transparent max-w-full"
                  }`}
                >
                  {msg.role !== "user" && <span className="text-cyan-400 font-bold">∑</span>}
                  <div className="prose prose-invert text-sm md:text-base leading-relaxed">
                    <MessageContent content={msg.content} />
                  </div>
                </div>
              ))}
            </div>
          )}
          {isLoading && (
            <div className="flex gap-4 p-4 rounded-xl bg-transparent">
              <span className="text-cyan-400 font-bold">∑</span>
              <div className="prose prose-invert text-sm md:text-base leading-relaxed">
                Thinking...
              </div>
            </div>
          )}
        </section>

        {/* Input Bar */}
        <footer className="p-4 max-w-3xl w-full mx-auto">
          <div className="relative flex items-center bg-neutral-900/70 backdrop-blur-md rounded-2xl border border-neutral-700 focus-within:border-neutral-500 p-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSend()}
              placeholder="Message Math Solver..."
              className="w-full bg-transparent outline-none px-4 py-2 text-white placeholder-neutral-500"
            />
            <button 
              onClick={handleSend}
              disabled={isLoading}
              className="bg-white text-black p-2 rounded-xl font-bold hover:bg-neutral-200 transition disabled:bg-neutral-400 disabled:cursor-not-allowed"
            >
              ↑
            </button>
          </div>
          <div className="text-center text-xs text-neutral-500 mt-2">
            Neuro-symbolic models can reason through symbolic execution and neural patterns. Always verify proofs.
          </div>
        </footer>
      </main>
    </div>
  );
}