import React, { useState, useRef, useEffect } from 'react';
import { MessageSquare, X, Send, Sparkles, ShieldCheck, RefreshCw, AlertTriangle, Plus, Clock, User, LogOut, LogIn, ChevronRight, Trash2, HelpCircle } from 'lucide-react';
import { MessageItem, ChatMessage } from './MessageItem';
import { QuestionLibraryModal } from './QuestionLibraryModal';
import { sendCustomerQuery } from '../api';

const QUICK_PROMPTS = [
  "What is your return policy and refund window?",
  "How fast is express shipping before 2 PM?",
  "I am getting error ERR-401, how do I fix it?",
  "How can I reset my password?",
  "I was charged twice for order #4092."
];

export interface ChatSession {
  id: string;
  title: string;
  timestamp: string;
  messages: ChatMessage[];
}

interface ChatWidgetProps {
  externalQuery?: string | null;
  isOpenControlled?: boolean;
  onCloseControlled?: () => void;
  currentUser?: { email: string; name: string; token: string } | null;
  onOpenAuthModal?: () => void;
  onSignOut?: () => void;
}

export const ChatWidget: React.FC<ChatWidgetProps> = ({
  externalQuery,
  isOpenControlled,
  onCloseControlled,
  currentUser,
  onOpenAuthModal,
  onSignOut
}) => {
  const [isOpen, setIsOpen] = useState(false);
  const [isQuestionLibOpen, setIsQuestionLibOpen] = useState(false);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Load ALL recent sessions from LocalStorage for persistence across page reloads
  const [sessions, setSessions] = useState<ChatSession[]>(() => {
    const saved = localStorage.getItem('instant_ai_recent_sessions');
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        if (Array.isArray(parsed) && parsed.length > 0) {
          return parsed;
        }
      } catch (e) {
        console.error('Failed to parse saved sessions', e);
      }
    }

    const initialSessionId = `sess-${Math.random().toString(36).substring(2, 10)}`;
    const welcomeMsg: ChatMessage = {
      id: 'welcome-01',
      sender: 'assistant',
      text: 'Hello! I am your Instant AI Support Assistant. How can I help you today with your orders, shipping, returns, or technical questions?',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    return [
      {
        id: initialSessionId,
        title: 'New Support Conversation',
        timestamp: 'Just now',
        messages: [welcomeMsg]
      }
    ];
  });

  const [activeSessionId, setActiveSessionId] = useState<string>(() => (sessions[0] ? sessions[0].id : ''));

  // Sync sessions to LocalStorage on change
  useEffect(() => {
    try {
      localStorage.setItem('instant_ai_recent_sessions', JSON.stringify(sessions));
    } catch (e) {
      console.error('Failed to save sessions to localStorage', e);
    }
  }, [sessions]);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Active session object
  const activeSession = sessions.find((s) => s.id === activeSessionId) || sessions[0];
  const messages = activeSession ? activeSession.messages : [];

  // Sync external controlled state
  useEffect(() => {
    if (isOpenControlled !== undefined) {
      setIsOpen(isOpenControlled);
    }
  }, [isOpenControlled]);

  // Handle external query triggers
  useEffect(() => {
    if (externalQuery) {
      setIsOpen(true);
      handleSend(externalQuery);
    }
  }, [externalQuery]);

  // Listen for global custom event 'novacart-open-chat'
  useEffect(() => {
    const handleGlobalOpen = (e: any) => {
      setIsOpen(true);
      if (e.detail?.query) {
        handleSend(e.detail.query);
      }
    };
    window.addEventListener('novacart-open-chat', handleGlobalOpen as EventListener);
    return () => window.removeEventListener('novacart-open-chat', handleGlobalOpen as EventListener);
  }, []);

  // Auto-scroll on new messages
  useEffect(() => {
    if (isOpen) {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, isLoading, isOpen, activeSessionId]);

  // Focus input when opened
  useEffect(() => {
    if (isOpen) {
      setTimeout(() => inputRef.current?.focus(), 150);
    }
  }, [isOpen]);

  const createNewChatSession = () => {
    const newSessionId = `sess-${Math.random().toString(36).substring(2, 10)}`;
    const welcomeMsg: ChatMessage = {
      id: `welcome-${Date.now()}`,
      sender: 'assistant',
      text: 'Hello! I am your Instant AI Support Assistant. How can I help you with your new inquiry?',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    const newSession: ChatSession = {
      id: newSessionId,
      title: 'New Conversation',
      timestamp: 'Just now',
      messages: [welcomeMsg]
    };

    setSessions((prev) => [newSession, ...prev]);
    setActiveSessionId(newSessionId);
  };

  const deleteChatSession = (e: React.MouseEvent, sessionIdToDelete: string) => {
    e.stopPropagation();
    setSessions((prev) => {
      const filtered = prev.filter((s) => s.id !== sessionIdToDelete);
      if (filtered.length === 0) {
        const initialSessionId = `sess-${Math.random().toString(36).substring(2, 10)}`;
        const welcomeMsg: ChatMessage = {
          id: 'welcome-01',
          sender: 'assistant',
          text: 'Hello! I am your Instant AI Support Assistant. How can I help you today?',
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };
        const freshSession: ChatSession = {
          id: initialSessionId,
          title: 'New Support Conversation',
          timestamp: 'Just now',
          messages: [welcomeMsg]
        };
        setActiveSessionId(initialSessionId);
        return [freshSession];
      }
      if (activeSessionId === sessionIdToDelete) {
        setActiveSessionId(filtered[0].id);
      }
      return filtered;
    });
  };

  const handleSend = async (textToSend?: string) => {
    const text = (textToSend || inputValue).trim();
    if (!text || isLoading) return;

    const userMessageId = `user-${Date.now()}`;
    const newMsg: ChatMessage = {
      id: userMessageId,
      sender: 'user',
      text,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    // Update active session messages & title
    setSessions((prev) =>
      prev.map((s) => {
        if (s.id === activeSessionId) {
          const updatedTitle = s.title === 'New Support Conversation' || s.title === 'New Conversation' ? text.substring(0, 26) + (text.length > 26 ? '...' : '') : s.title;
          return {
            ...s,
            title: updatedTitle,
            timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
            messages: [...s.messages, newMsg]
          };
        }
        return s;
      })
    );

    if (!textToSend) setInputValue('');
    setIsLoading(true);
    setErrorMsg(null);

    try {
      const response = await sendCustomerQuery(text, activeSessionId);
      const assistantMsg: ChatMessage = {
        id: `asst-${Date.now()}`,
        sender: 'assistant',
        text: response.response_text,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        escalated: response.escalate,
        noticeText: response.notice_text
      };

      setSessions((prev) =>
        prev.map((s) => {
          if (s.id === activeSessionId) {
            return {
              ...s,
              messages: [...s.messages, assistantMsg]
            };
          }
          return s;
        })
      );
    } catch (err: any) {
      setErrorMsg(err.message || 'Unable to connect to support assistant. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleToggle = () => {
    const nextState = !isOpen;
    setIsOpen(nextState);
    if (!nextState && onCloseControlled) {
      onCloseControlled();
    }
  };

  return (
    <div style={{ position: 'fixed', bottom: '20px', right: '20px', zIndex: 9999 }}>
      {/* 50% Screen Height Bottom Expanded Chat Box */}
      {isOpen && (
        <div
          style={{
            width: '940px',
            maxWidth: 'calc(100vw - 32px)',
            height: '50vh',
            minHeight: '420px',
            maxHeight: '50vh',
            background: '#ffffff',
            border: '1px solid #cbd5e1',
            borderRadius: '20px',
            display: 'flex',
            overflow: 'hidden',
            boxShadow: '0 20px 45px rgba(0, 0, 0, 0.15), 0 0 25px rgba(59, 130, 246, 0.12)',
            marginBottom: '14px',
            transition: 'all 0.3s cubic-bezier(0.16, 1, 0.3, 1)'
          }}
          className="animate-fade-in"
        >
          {/* LEFT SIDEBAR: ALL RECENT CHATS */}
          <div
            style={{
              width: '270px',
              minWidth: '250px',
              background: 'linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%)',
              borderRight: '1px solid #e2e8f0',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between'
            }}
          >
            {/* Sidebar Top: New Chat & Header */}
            <div>
              <div style={{ padding: '14px 16px', borderBottom: '1px solid #e2e8f0' }}>
                <button
                  onClick={createNewChatSession}
                  style={{
                    width: '100%',
                    background: 'linear-gradient(135deg, #2563eb 0%, #3b82f6 100%)',
                    border: 'none',
                    borderRadius: '10px',
                    color: '#ffffff',
                    padding: '10px 14px',
                    fontSize: '13px',
                    fontWeight: 700,
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '8px',
                    boxShadow: '0 4px 12px rgba(37, 99, 235, 0.25)',
                    transition: 'all 0.2s'
                  }}
                >
                  <Plus size={16} />
                  <span>New Chat</span>
                </button>
              </div>

              {/* Sidebar All Recent Chats List */}
              <div style={{ padding: '12px 10px', overflowY: 'auto', maxHeight: 'calc(50vh - 130px)' }}>
                <div style={{ fontSize: '11px', color: '#475569', fontWeight: 700, textTransform: 'uppercase', padding: '0 8px 8px 8px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <Clock size={12} />
                    <span>Every Recent Chat ({sessions.length})</span>
                  </div>
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                  {sessions.map((sess) => {
                    const isActive = sess.id === activeSessionId;
                    const lastMsg = sess.messages[sess.messages.length - 1];
                    return (
                      <div
                        key={sess.id}
                        onClick={() => setActiveSessionId(sess.id)}
                        style={{
                          padding: '10px 12px',
                          borderRadius: '10px',
                          background: isActive ? '#dbeafe' : 'transparent',
                          border: isActive ? '1px solid #93c5fd' : '1px solid transparent',
                          color: isActive ? '#1e40af' : '#334155',
                          cursor: 'pointer',
                          transition: 'all 0.2s',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          gap: '8px'
                        }}
                        onMouseEnter={(e) => {
                          if (!isActive) e.currentTarget.style.backgroundColor = 'rgba(0, 0, 0, 0.04)';
                        }}
                        onMouseLeave={(e) => {
                          if (!isActive) e.currentTarget.style.backgroundColor = 'transparent';
                        }}
                      >
                        <div style={{ overflow: 'hidden', flex: 1 }}>
                          <div style={{ fontSize: '13px', fontWeight: isActive ? 700 : 500, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                            {sess.title}
                          </div>
                          <div style={{ fontSize: '11px', color: '#64748b', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', marginTop: '2px' }}>
                            {lastMsg ? lastMsg.text.substring(0, 30) : 'No messages yet'}
                          </div>
                        </div>

                        <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                          <button
                            onClick={(e) => deleteChatSession(e, sess.id)}
                            title="Delete chat"
                            style={{ background: 'none', border: 'none', color: '#94a3b8', cursor: 'pointer', padding: '2px' }}
                            onMouseEnter={(e) => (e.currentTarget.style.color = '#ef4444')}
                            onMouseLeave={(e) => (e.currentTarget.style.color = '#94a3b8')}
                          >
                            <Trash2 size={13} />
                          </button>
                          {isActive && <ChevronRight size={14} color="#2563eb" />}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>

            {/* Sidebar Bottom: User Account Info */}
            <div style={{ padding: '14px 16px', borderTop: '1px solid #e2e8f0', background: '#f8fafc' }}>
              {currentUser ? (
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', overflow: 'hidden' }}>
                    <div style={{ width: '32px', height: '32px', borderRadius: '50%', background: '#2563eb', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#fff', fontWeight: 700, fontSize: '13px' }}>
                      {currentUser.name.charAt(0).toUpperCase()}
                    </div>
                    <div style={{ overflow: 'hidden' }}>
                      <div style={{ fontSize: '12px', fontWeight: 700, color: '#0f172a', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                        {currentUser.name}
                      </div>
                      <div style={{ fontSize: '10px', color: '#64748b', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                        {currentUser.email}
                      </div>
                    </div>
                  </div>
                  {onSignOut && (
                    <button
                      onClick={onSignOut}
                      title="Sign Out"
                      style={{ background: 'none', border: 'none', color: '#ef4444', cursor: 'pointer', padding: '4px' }}
                    >
                      <LogOut size={16} />
                    </button>
                  )}
                </div>
              ) : (
                <button
                  onClick={onOpenAuthModal}
                  style={{
                    width: '100%',
                    background: '#eff6ff',
                    border: '1px solid #bfdbfe',
                    borderRadius: '8px',
                    color: '#1d4ed8',
                    padding: '8px 12px',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px'
                  }}
                >
                  <LogIn size={14} />
                  <span>Sign In with Gmail</span>
                </button>
              )}
            </div>
          </div>

          {/* RIGHT COLUMN: MAIN CHAT VIEW */}
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column', background: '#ffffff' }}>
            {/* Header */}
            <div
              style={{
                padding: '14px 20px',
                background: 'linear-gradient(135deg, #ffffff 0%, #f8fafc 100%)',
                borderBottom: '1px solid #e2e8f0',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between'
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <div
                  style={{
                    width: '36px',
                    height: '36px',
                    borderRadius: '10px',
                    background: 'linear-gradient(135deg, #2563eb 0%, #3b82f6 100%)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: '#ffffff',
                    boxShadow: '0 4px 10px rgba(37, 99, 235, 0.3)'
                  }}
                >
                  <Sparkles size={18} />
                </div>
                <div>
                  <h3 style={{ fontSize: '15px', fontWeight: 700, color: '#0f172a', margin: 0, letterSpacing: '-0.01em' }}>
                    Instant AI Support Assistant
                  </h3>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginTop: '2px' }}>
                    <span
                      style={{
                        width: '7px',
                        height: '7px',
                        borderRadius: '50%',
                        backgroundColor: '#10b981',
                        display: 'inline-block'
                      }}
                    />
                    <span style={{ fontSize: '12px', color: '#64748b' }}>Session ID: {activeSessionId} • Policy POL-2026-V1</span>
                  </div>
                </div>
              </div>

              <button
                onClick={() => {
                  setIsOpen(false);
                  if (onCloseControlled) onCloseControlled();
                }}
                style={{
                  background: '#f1f5f9',
                  border: '1px solid #e2e8f0',
                  borderRadius: '8px',
                  color: '#64748b',
                  cursor: 'pointer',
                  padding: '6px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  transition: 'all 0.2s'
                }}
                title="Close chat"
              >
                <X size={18} />
              </button>
            </div>

            {/* Messages Scroll Area */}
            <div
              style={{
                flex: 1,
                padding: '16px 20px',
                overflowY: 'auto',
                display: 'flex',
                flexDirection: 'column',
                background: '#f8fafc'
              }}
            >
              {messages.map((msg) => (
                <MessageItem key={msg.id} message={msg} />
              ))}

              {/* Quick Suggestions if 1 message */}
              {messages.length === 1 && (
                <div style={{ marginTop: '8px', marginBottom: '16px' }}>
                  <div style={{ fontSize: '12px', color: '#64748b', marginBottom: '8px', fontWeight: 600 }}>
                    Suggested Questions:
                  </div>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '8px' }}>
                    {QUICK_PROMPTS.map((prompt, idx) => (
                      <button
                        key={idx}
                        onClick={() => handleSend(prompt)}
                        style={{
                          textAlign: 'left',
                          background: '#ffffff',
                          border: '1px solid #cbd5e1',
                          color: '#334155',
                          padding: '8px 12px',
                          borderRadius: '10px',
                          fontSize: '12px',
                          cursor: 'pointer',
                          transition: 'all 0.2s',
                          boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
                        }}
                        onMouseEnter={(e) => {
                          e.currentTarget.style.backgroundColor = '#eff6ff';
                          e.currentTarget.style.borderColor = '#93c5fd';
                        }}
                        onMouseLeave={(e) => {
                          e.currentTarget.style.backgroundColor = '#ffffff';
                          e.currentTarget.style.borderColor = '#cbd5e1';
                        }}
                      >
                        {prompt}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {/* Typing Indicator */}
              {isLoading && (
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
                  <div
                    style={{
                      width: '32px',
                      height: '32px',
                      borderRadius: '50%',
                      background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#ffffff'
                    }}
                  >
                    <Sparkles size={14} />
                  </div>
                  <div
                    style={{
                      background: '#ffffff',
                      border: '1px solid #e2e8f0',
                      padding: '10px 16px',
                      borderRadius: '4px 18px 18px 18px',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '5px',
                      boxShadow: '0 2px 6px rgba(0,0,0,0.05)'
                    }}
                  >
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                  </div>
                </div>
              )}

              {/* Error Message with Retry */}
              {errorMsg && (
                <div
                  style={{
                    background: '#fef2f2',
                    border: '1px solid #fecaca',
                    color: '#991b1b',
                    padding: '10px 14px',
                    borderRadius: '10px',
                    fontSize: '12px',
                    marginBottom: '12px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between'
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <AlertTriangle size={14} />
                    <span>{errorMsg}</span>
                  </div>
                  <button
                    onClick={() => handleSend()}
                    style={{
                      background: '#ef4444',
                      border: 'none',
                      color: '#fff',
                      padding: '4px 8px',
                      borderRadius: '6px',
                      fontSize: '11px',
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '4px'
                    }}
                  >
                    <RefreshCw size={11} /> Retry
                  </button>
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>

            {/* Footer Input Bar */}
            <div
              style={{
                padding: '12px 18px',
                background: '#ffffff',
                borderTop: '1px solid #e2e8f0'
              }}
            >
              {/* Suggested Questions Library Button */}
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                <button
                  type="button"
                  onClick={() => setIsQuestionLibOpen(true)}
                  title="Open suggested customer support questions library"
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '6px',
                    background: 'linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%)',
                    border: '1px solid #bfdbfe',
                    borderRadius: '8px',
                    color: '#1d4ed8',
                    padding: '5px 12px',
                    fontSize: '12px',
                    fontWeight: 700,
                    cursor: 'pointer',
                    transition: 'all 0.2s',
                    boxShadow: '0 1px 3px rgba(37, 99, 235, 0.1)'
                  }}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.backgroundColor = '#dbeafe';
                    e.currentTarget.style.borderColor = '#3b82f6';
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.backgroundColor = '#eff6ff';
                    e.currentTarget.style.borderColor = '#bfdbfe';
                  }}
                >
                  <HelpCircle size={14} color="#2563eb" />
                  <span>💡 Suggested Questions</span>
                </button>
                <span style={{ fontSize: '11px', color: '#64748b' }}>99+ Questions</span>
              </div>

              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  background: '#f8fafc',
                  border: '1px solid #cbd5e1',
                  borderRadius: '12px',
                  padding: '6px 12px'
                }}
              >
                <input
                  ref={inputRef}
                  type="text"
                  value={inputValue}
                  onChange={(e) => setInputValue(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Ask about returns, shipping, warranty..."
                  disabled={isLoading}
                  style={{
                    flex: 1,
                    background: 'transparent',
                    border: 'none',
                    outline: 'none',
                    color: '#0f172a',
                    fontSize: '14px',
                    fontFamily: 'inherit'
                  }}
                />
                <button
                  onClick={() => handleSend()}
                  disabled={isLoading || !inputValue.trim()}
                  style={{
                    width: '32px',
                    height: '32px',
                    borderRadius: '8px',
                    background: inputValue.trim() ? 'linear-gradient(135deg, #2563eb 0%, #3b82f6 100%)' : '#cbd5e1',
                    color: '#ffffff',
                    border: 'none',
                    cursor: inputValue.trim() && !isLoading ? 'pointer' : 'default',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    transition: 'all 0.2s'
                  }}
                >
                  <Send size={15} />
                </button>
              </div>
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '4px',
                  fontSize: '11px',
                  color: '#64748b',
                  marginTop: '8px'
                }}
              >
                <ShieldCheck size={12} color="#10b981" />
                <span>Grounded in Instant AI Support Policies</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Suggested Questions Library Modal */}
      <QuestionLibraryModal
        isOpen={isQuestionLibOpen}
        onClose={() => setIsQuestionLibOpen(false)}
        onSelectQuestion={(q) => {
          handleSend(q);
        }}
        conversationContext={messages.map((m) => m.text).join(' ')}
      />

      {/* Floating Toggle Launcher Button */}
      <button
        onClick={handleToggle}
        style={{
          width: '60px',
          height: '60px',
          borderRadius: '50%',
          background: 'linear-gradient(135deg, #2563eb 0%, #3b82f6 100%)',
          color: '#ffffff',
          border: 'none',
          cursor: 'pointer',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 10px 25px rgba(37, 99, 235, 0.4)',
          transition: 'all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1)',
          transform: isOpen ? 'rotate(90deg)' : 'rotate(0deg)'
        }}
        className={isOpen ? '' : 'animate-glow'}
        title="Open Support Chat"
      >
        {isOpen ? <X size={26} /> : <MessageSquare size={26} />}
      </button>
    </div>
  );
};
