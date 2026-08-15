import React from 'react';
import { Bot, User, AlertCircle, Check, Copy } from 'lucide-react';

export interface ChatMessage {
  id: string;
  sender: 'user' | 'assistant';
  text: string;
  timestamp: string;
  escalated?: boolean;
  noticeText?: string;
}

interface MessageItemProps {
  message: ChatMessage;
}

export const MessageItem: React.FC<MessageItemProps> = ({ message }) => {
  const [copied, setCopied] = React.useState(false);
  const isUser = message.sender === 'user';

  const handleCopy = () => {
    navigator.clipboard.writeText(message.text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className={`flex flex-col mb-4 animate-fade-in ${isUser ? 'items-end' : 'items-start'}`} style={{
      display: 'flex',
      flexDirection: 'column',
      alignItems: isUser ? 'flex-end' : 'flex-start',
      marginBottom: '14px'
    }}>
      <div style={{
        display: 'flex',
        alignItems: 'flex-start',
        gap: '8px',
        maxWidth: '85%',
        flexDirection: isUser ? 'row-reverse' : 'row'
      }}>
        {/* Avatar */}
        <div style={{
          width: '32px',
          height: '32px',
          borderRadius: '50%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          background: isUser ? 'linear-gradient(135deg, #2563eb 0%, #3b82f6 100%)' : 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
          color: '#ffffff',
          flexShrink: 0,
          boxShadow: '0 2px 5px rgba(0,0,0,0.1)'
        }}>
          {isUser ? <User size={16} /> : <Bot size={16} />}
        </div>

        {/* Message Bubble */}
        <div style={{
          background: isUser 
            ? 'linear-gradient(135deg, #2563eb 0%, #3b82f6 100%)' 
            : '#ffffff',
          color: isUser ? '#ffffff' : '#0f172a',
          padding: '12px 16px',
          borderRadius: isUser ? '18px 4px 18px 18px' : '4px 18px 18px 18px',
          fontSize: '14px',
          lineHeight: '1.5',
          border: isUser ? 'none' : '1px solid #e2e8f0',
          boxShadow: isUser ? '0 4px 12px rgba(37, 99, 235, 0.25)' : '0 2px 8px rgba(0, 0, 0, 0.05)',
          position: 'relative',
          wordBreak: 'break-word'
        }}>
          <div>{message.text}</div>

          {/* Escalation Notice Banner */}
          {message.escalated && (
            <div style={{
              marginTop: '10px',
              padding: '8px 12px',
              backgroundColor: '#fffbeb',
              border: '1px solid #fde68a',
              borderRadius: '8px',
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              fontSize: '12px',
              color: '#b45309'
            }}>
              <AlertCircle size={14} style={{ flexShrink: 0 }} />
              <span>{message.noticeText || 'This has been flagged for a specialist -- someone will follow up shortly.'}</span>
            </div>
          )}

          {/* Message Footer */}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '12px',
            marginTop: '6px',
            fontSize: '11px',
            color: isUser ? 'rgba(255,255,255,0.85)' : '#64748b'
          }}>
            <span>{message.timestamp}</span>
            {!isUser && (
              <button
                onClick={handleCopy}
                style={{
                  background: 'none',
                  border: 'none',
                  color: '#64748b',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '4px',
                  fontSize: '10px',
                  padding: '2px 4px'
                }}
                title="Copy response"
              >
                {copied ? <Check size={12} color="#10b981" /> : <Copy size={12} />}
                <span>{copied ? 'Copied' : 'Copy'}</span>
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
