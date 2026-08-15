import React, { useState, useMemo, useEffect } from 'react';
import { Search, X, ChevronDown, ChevronRight, HelpCircle, Sparkles, CheckCircle2 } from 'lucide-react';
import { QUESTION_LIBRARY_DATA, QuestionCategory, getRecommendedQuestions } from '../data/questionLibraryData';

interface QuestionLibraryModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSelectQuestion: (question: string) => void;
  conversationContext?: string;
}

export const QuestionLibraryModal: React.FC<QuestionLibraryModalProps> = ({
  isOpen,
  onClose,
  onSelectQuestion,
  conversationContext = ''
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [expandedCategories, setExpandedCategories] = useState<Record<string, boolean>>({
    billing: true,
    shipping: true,
    returns: false,
    account: false,
    technical: false,
    security: false,
    escalation: false,
    general: false
  });

  // Handle ESC key to close modal
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  // Recommended Questions based on conversation context
  const recommendedQuestions = useMemo(() => {
    return getRecommendedQuestions(conversationContext);
  }, [conversationContext]);

  // Search filtering logic
  const filteredCategories = useMemo(() => {
    if (!searchTerm.trim()) return QUESTION_LIBRARY_DATA;
    const term = searchTerm.toLowerCase().trim();

    return QUESTION_LIBRARY_DATA.map((cat) => {
      const matchingQuestions = cat.questions.filter((q) => q.toLowerCase().includes(term));
      const catMatches = cat.title.toLowerCase().includes(term);

      return {
        ...cat,
        questions: catMatches ? cat.questions : matchingQuestions
      };
    }).filter((cat) => cat.questions.length > 0);
  }, [searchTerm]);

  const toggleCategory = (catId: string) => {
    setExpandedCategories((prev) => ({
      ...prev,
      [catId]: !prev[catId]
    }));
  };

  const handleSelect = (question: string) => {
    onSelectQuestion(question);
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div
      style={{
        position: 'fixed',
        inset: 0,
        backgroundColor: 'rgba(15, 23, 42, 0.55)',
        backdropFilter: 'blur(4px)',
        zIndex: 10000,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '16px'
      }}
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label="Suggested Customer Support Questions Library"
    >
      <div
        style={{
          width: '680px',
          maxWidth: '100%',
          maxHeight: '88vh',
          backgroundColor: '#ffffff',
          borderRadius: '20px',
          boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)',
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden',
          border: '1px solid #cbd5e1',
          animation: 'fadeIn 0.2s cubic-bezier(0.16, 1, 0.3, 1)'
        }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div
          style={{
            padding: '18px 24px',
            borderBottom: '1px solid #e2e8f0',
            background: 'linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between'
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div
              style={{
                width: '36px',
                height: '36px',
                borderRadius: '10px',
                background: 'linear-gradient(135deg, #2563eb 0%, #3b82f6 100%)',
                color: '#ffffff',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: '18px'
              }}
            >
              💡
            </div>
            <div>
              <h2 style={{ fontSize: '17px', fontWeight: 700, color: '#0f172a', margin: 0, letterSpacing: '-0.01em' }}>
                Suggested Questions Library
              </h2>
              <p style={{ fontSize: '12px', color: '#64748b', margin: '2px 0 0 0' }}>
                Browse categories or search questions to ask the AI assistant
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            aria-label="Close question library"
            style={{
              background: '#ffffff',
              border: '1px solid #cbd5e1',
              borderRadius: '8px',
              color: '#64748b',
              cursor: 'pointer',
              padding: '6px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              transition: 'all 0.2s'
            }}
          >
            <X size={18} />
          </button>
        </div>

        {/* Search Bar */}
        <div style={{ padding: '14px 24px', background: '#ffffff', borderBottom: '1px solid #e2e8f0' }}>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '10px',
              background: '#f8fafc',
              border: '1px solid #cbd5e1',
              borderRadius: '12px',
              padding: '10px 14px'
            }}
          >
            <Search size={18} color="#64748b" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search questions... (e.g., refund, password, shipping, 429)"
              style={{
                flex: 1,
                background: 'transparent',
                border: 'none',
                outline: 'none',
                color: '#0f172a',
                fontSize: '14px',
                fontFamily: 'inherit'
              }}
              autoFocus
            />
            {searchTerm && (
              <button
                onClick={() => setSearchTerm('')}
                style={{ background: 'none', border: 'none', color: '#94a3b8', cursor: 'pointer' }}
              >
                <X size={14} />
              </button>
            )}
          </div>
        </div>

        {/* Body Content */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '18px 24px', background: '#f8fafc' }}>
          {/* Recommended Section (Visible when search is empty) */}
          {!searchTerm && recommendedQuestions.length > 0 && (
            <div style={{ marginBottom: '22px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '13px', fontWeight: 700, color: '#1e40af', marginBottom: '10px' }}>
                <Sparkles size={15} color="#2563eb" />
                <span>Recommended Questions for You</span>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(290px, 1fr))', gap: '8px' }}>
                {recommendedQuestions.map((q, idx) => (
                  <button
                    key={idx}
                    onClick={() => handleSelect(q)}
                    style={{
                      textAlign: 'left',
                      background: '#ffffff',
                      border: '1px solid #bfdbfe',
                      color: '#1e3a8a',
                      padding: '10px 14px',
                      borderRadius: '10px',
                      fontSize: '13px',
                      fontWeight: 500,
                      cursor: 'pointer',
                      transition: 'all 0.2s',
                      boxShadow: '0 2px 4px rgba(37, 99, 235, 0.05)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      gap: '8px'
                    }}
                    onMouseEnter={(e) => {
                      e.currentTarget.style.backgroundColor = '#eff6ff';
                      e.currentTarget.style.borderColor = '#3b82f6';
                    }}
                    onMouseLeave={(e) => {
                      e.currentTarget.style.backgroundColor = '#ffffff';
                      e.currentTarget.style.borderColor = '#bfdbfe';
                    }}
                  >
                    <span>{q}</span>
                    <span style={{ fontSize: '14px', opacity: 0.6 }}>›</span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Categories & Questions Accordion */}
          {filteredCategories.length > 0 ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {filteredCategories.map((cat) => {
                const isExpanded = searchTerm ? true : expandedCategories[cat.id];
                return (
                  <div
                    key={cat.id}
                    style={{
                      background: '#ffffff',
                      border: '1px solid #cbd5e1',
                      borderRadius: '14px',
                      overflow: 'hidden',
                      transition: 'all 0.2s'
                    }}
                  >
                    {/* Category Header */}
                    <button
                      onClick={() => toggleCategory(cat.id)}
                      style={{
                        width: '100%',
                        padding: '12px 16px',
                        background: '#ffffff',
                        border: 'none',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        cursor: 'pointer',
                        textAlign: 'left'
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                        <span style={{ fontSize: '18px' }}>{cat.icon}</span>
                        <span style={{ fontSize: '14px', fontWeight: 700, color: '#0f172a' }}>{cat.title}</span>
                      </div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                        <span
                          style={{
                            background: '#f1f5f9',
                            color: '#475569',
                            fontSize: '12px',
                            fontWeight: 700,
                            padding: '2px 8px',
                            borderRadius: '12px',
                            border: '1px solid #e2e8f0'
                          }}
                        >
                          {cat.questions.length}
                        </span>
                        {isExpanded ? <ChevronDown size={16} color="#64748b" /> : <ChevronRight size={16} color="#64748b" />}
                      </div>
                    </button>

                    {/* Question List */}
                    {isExpanded && (
                      <div
                        style={{
                          padding: '0 12px 12px 12px',
                          display: 'flex',
                          flexDirection: 'column',
                          gap: '4px',
                          borderTop: '1px solid #f1f5f9'
                        }}
                      >
                        {cat.questions.map((q, qIdx) => (
                          <button
                            key={qIdx}
                            onClick={() => handleSelect(q)}
                            style={{
                              textAlign: 'left',
                              padding: '9px 12px',
                              borderRadius: '8px',
                              background: 'transparent',
                              border: '1px solid transparent',
                              color: '#334155',
                              fontSize: '13px',
                              cursor: 'pointer',
                              transition: 'all 0.15s',
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'space-between',
                              gap: '8px'
                            }}
                            onMouseEnter={(e) => {
                              e.currentTarget.style.backgroundColor = '#f1f5f9';
                              e.currentTarget.style.borderColor = '#cbd5e1';
                              e.currentTarget.style.color = '#1e293b';
                            }}
                            onMouseLeave={(e) => {
                              e.currentTarget.style.backgroundColor = 'transparent';
                              e.currentTarget.style.borderColor = 'transparent';
                              e.currentTarget.style.color = '#334155';
                            }}
                          >
                            <span>• {q}</span>
                            <span style={{ fontSize: '12px', color: '#2563eb', opacity: 0.8 }}>Ask →</span>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          ) : (
            <div style={{ textAlign: 'center', padding: '40px 20px', color: '#64748b' }}>
              <HelpCircle size={36} color="#94a3b8" style={{ marginBottom: '8px' }} />
              <p style={{ fontSize: '14px', fontWeight: 600 }}>No matching questions found.</p>
              <p style={{ fontSize: '12px', color: '#94a3b8' }}>Try searching with a different keyword like "refund", "password", or "shipping".</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
