import React, { useState } from 'react';
import { X, Send, ShieldAlert, Sparkles, BookOpen, Clock, User, Check, AlertTriangle, FileText } from 'lucide-react';
import { Ticket, updateTicket, appendTicketNote } from '../api';

interface TicketDetailModalProps {
  ticket: Ticket | null;
  onClose: () => void;
  onTicketUpdated: (updatedTicket: Ticket) => void;
}

export const TicketDetailModal: React.FC<TicketDetailModalProps> = ({
  ticket,
  onClose,
  onTicketUpdated
}) => {
  const [newNote, setNewNote] = useState('');
  const [isSubmittingNote, setIsSubmittingNote] = useState(false);
  const [isUpdatingStatus, setIsUpdatingStatus] = useState(false);
  const [assignedAgent, setAssignedAgent] = useState(ticket?.assigned_agent || '');
  const [isSavingAgent, setIsSavingAgent] = useState(false);

  if (!ticket) return null;

  const handleStatusChange = async (newStatus: string) => {
    setIsUpdatingStatus(true);
    try {
      const updated = await updateTicket(ticket.ticket_id, { status: newStatus });
      onTicketUpdated(updated);
    } catch (err: any) {
      alert(`Error updating status: ${err.message}`);
    } finally {
      setIsUpdatingStatus(false);
    }
  };

  const handleSaveAgent = async () => {
    setIsSavingAgent(true);
    try {
      const updated = await updateTicket(ticket.ticket_id, { assigned_agent: assignedAgent });
      onTicketUpdated(updated);
    } catch (err: any) {
      alert(`Error updating assigned agent: ${err.message}`);
    } finally {
      setIsSavingAgent(false);
    }
  };

  const handleAddNote = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newNote.trim() || isSubmittingNote) return;

    setIsSubmittingNote(true);
    try {
      const updated = await appendTicketNote(ticket.ticket_id, newNote.trim(), assignedAgent || 'Support Agent');
      onTicketUpdated(updated);
      setNewNote('');
    } catch (err: any) {
      alert(`Error appending note: ${err.message}`);
    } finally {
      setIsSubmittingNote(false);
    }
  };

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      backgroundColor: 'rgba(0, 0, 0, 0.75)',
      backdropFilter: 'blur(8px)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'flex-end',
      zIndex: 10000,
      animation: 'fadeIn 0.2s ease-out'
    }}>
      {/* Sliding Inspector Drawer */}
      <div style={{
        width: '680px',
        maxWidth: '100vw',
        height: '100vh',
        background: '#0f172a',
        borderLeft: '1px solid rgba(255, 255, 255, 0.12)',
        display: 'flex',
        flexDirection: 'column',
        boxShadow: '-10px 0 30px rgba(0, 0, 0, 0.7)',
        overflowY: 'auto'
      }}>
        {/* Drawer Header */}
        <div style={{
          padding: '20px 24px',
          background: 'rgba(30, 41, 59, 0.7)',
          borderBottom: '1px solid rgba(255, 255, 255, 0.1)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          position: 'sticky',
          top: 0,
          zIndex: 10,
          backdropFilter: 'blur(12px)'
        }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <span style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '18px',
                fontWeight: 700,
                color: '#60a5fa'
              }}>
                {ticket.ticket_id}
              </span>
              <span className={`badge badge-${ticket.priority.toLowerCase()}`}>
                {ticket.priority}
              </span>
              {ticket.escalate && (
                <span style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '4px',
                  background: 'rgba(239, 68, 68, 0.2)',
                  color: '#f87171',
                  padding: '3px 8px',
                  borderRadius: '6px',
                  fontSize: '11px',
                  fontWeight: 700
                }}>
                  <ShieldAlert size={12} />
                  <span>ESCALATED</span>
                </span>
              )}
            </div>
            <div style={{ fontSize: '12px', color: '#94a3b8', marginTop: '4px' }}>
              Created {new Date(ticket.created_at).toLocaleString()} • Session ID: {ticket.session_id}
            </div>
          </div>

          <button
            onClick={onClose}
            style={{
              background: 'rgba(255, 255, 255, 0.05)',
              border: '1px solid rgba(255, 255, 255, 0.1)',
              borderRadius: '8px',
              color: '#94a3b8',
              padding: '6px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}
          >
            <X size={18} />
          </button>
        </div>

        {/* Drawer Body */}
        <div style={{ padding: '24px', flex: 1, display: 'flex', flexDirection: 'column', gap: '24px' }}>
          {/* Status & Assignment Bar */}
          <div style={{
            background: 'rgba(30, 41, 59, 0.5)',
            border: '1px solid rgba(255, 255, 255, 0.08)',
            borderRadius: '12px',
            padding: '16px',
            display: 'grid',
            gridTemplateColumns: '1fr 1fr',
            gap: '16px'
          }}>
            {/* Status Control */}
            <div>
              <label style={{ fontSize: '11px', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase' }}>
                Ticket Status
              </label>
              <select
                value={ticket.status}
                onChange={(e) => handleStatusChange(e.target.value)}
                disabled={isUpdatingStatus}
                style={{
                  width: '100%',
                  marginTop: '6px',
                  background: 'rgba(15, 23, 42, 0.8)',
                  border: '1px solid rgba(255, 255, 255, 0.15)',
                  borderRadius: '8px',
                  padding: '8px 12px',
                  color: '#f8fafc',
                  fontSize: '13px',
                  outline: 'none',
                  cursor: 'pointer'
                }}
              >
                <option value="open">Open</option>
                <option value="in_progress">In Progress</option>
                <option value="escalated">Escalated</option>
                <option value="resolved">Resolved</option>
                <option value="resolved_by_ai">Resolved by AI</option>
              </select>
            </div>

            {/* Assigned Agent Control */}
            <div>
              <label style={{ fontSize: '11px', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase' }}>
                Assigned Agent
              </label>
              <div style={{ display: 'flex', gap: '6px', marginTop: '6px' }}>
                <input
                  type="text"
                  placeholder="e.g. Sarah Jenkins"
                  value={assignedAgent}
                  onChange={(e) => setAssignedAgent(e.target.value)}
                  style={{
                    flex: 1,
                    background: 'rgba(15, 23, 42, 0.8)',
                    border: '1px solid rgba(255, 255, 255, 0.15)',
                    borderRadius: '8px',
                    padding: '8px 12px',
                    color: '#f8fafc',
                    fontSize: '13px',
                    outline: 'none'
                  }}
                />
                <button
                  onClick={handleSaveAgent}
                  disabled={isSavingAgent || assignedAgent === (ticket.assigned_agent || '')}
                  style={{
                    background: 'rgba(79, 70, 229, 0.3)',
                    border: '1px solid rgba(79, 70, 229, 0.5)',
                    borderRadius: '8px',
                    color: '#c7d2fe',
                    padding: '0 12px',
                    fontSize: '12px',
                    cursor: 'pointer'
                  }}
                >
                  Save
                </button>
              </div>
            </div>
          </div>

          {/* Customer Query Section */}
          <div style={{
            background: 'rgba(30, 41, 59, 0.4)',
            border: '1px solid rgba(255, 255, 255, 0.08)',
            borderRadius: '12px',
            padding: '18px'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#94a3b8', fontSize: '12px', fontWeight: 600 }}>
                <User size={14} color="#60a5fa" />
                <span>CUSTOMER INQUIRY</span>
              </div>
              <div style={{ display: 'flex', gap: '6px' }}>
                <span style={{ fontSize: '11px', background: 'rgba(59, 130, 246, 0.15)', color: '#93c5fd', padding: '2px 8px', borderRadius: '4px' }}>
                  Intent: {ticket.primary_intent}
                </span>
                <span style={{ fontSize: '11px', background: 'rgba(255, 255, 255, 0.08)', color: '#cbd5e1', padding: '2px 8px', borderRadius: '4px' }}>
                  Sentiment: {ticket.sentiment}
                </span>
                <span style={{ fontSize: '11px', background: 'rgba(255, 255, 255, 0.08)', color: '#cbd5e1', padding: '2px 8px', borderRadius: '4px' }}>
                  Confidence: {Math.round((ticket.confidence_score || 0.8) * 100)}%
                </span>
              </div>
            </div>
            <div style={{ fontSize: '15px', color: '#f8fafc', lineHeight: '1.5', fontWeight: 500 }}>
              "{ticket.customer_query}"
            </div>
          </div>

          {/* Escalation Diagnosis Banner (if escalated) */}
          {ticket.escalate && (
            <div style={{
              background: 'rgba(239, 68, 68, 0.12)',
              border: '1px solid rgba(239, 68, 68, 0.3)',
              borderRadius: '12px',
              padding: '16px'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#f87171', fontWeight: 700, fontSize: '13px', marginBottom: '6px' }}>
                <AlertTriangle size={16} />
                <span>ESCALATION DIAGNOSIS & HANDOVER</span>
              </div>
              <div style={{ fontSize: '13px', color: '#fca5a5', lineHeight: '1.5' }}>
                <strong>Reason:</strong> {ticket.escalation_reason || 'Policy rule triggered'}
              </div>
              <div style={{ fontSize: '12px', color: '#cbd5e1', marginTop: '6px' }}>
                <strong>Assigned Routing:</strong> {ticket.assigned_team} (Priority: {ticket.priority.toUpperCase()})
              </div>
            </div>
          )}

          {/* AI Response Block */}
          <div style={{
            background: 'rgba(30, 41, 59, 0.4)',
            border: '1px solid rgba(255, 255, 255, 0.08)',
            borderRadius: '12px',
            padding: '18px'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#94a3b8', fontSize: '12px', fontWeight: 600, marginBottom: '10px' }}>
              <Sparkles size={14} color="#34d399" />
              <span>AI SUGGESTED RESPONSE (GROUNDED)</span>
            </div>
            <div style={{
              background: 'rgba(15, 23, 42, 0.6)',
              padding: '14px',
              borderRadius: '8px',
              fontSize: '13px',
              color: '#e2e8f0',
              lineHeight: '1.6',
              whiteSpace: 'pre-wrap'
            }}>
              {ticket.ai_suggested_response}
            </div>
          </div>

          {/* Knowledge Base Evidence Block */}
          <div style={{
            background: 'rgba(30, 41, 59, 0.4)',
            border: '1px solid rgba(255, 255, 255, 0.08)',
            borderRadius: '12px',
            padding: '18px'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#94a3b8', fontSize: '12px', fontWeight: 600, marginBottom: '10px' }}>
              <BookOpen size={14} color="#818cf8" />
              <span>CITED POLICY EVIDENCE DOCUMENTS</span>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
              {ticket.retrieved_doc_titles && ticket.retrieved_doc_titles.length > 0 ? (
                ticket.retrieved_doc_titles.map((title, i) => (
                  <div key={i} style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    background: 'rgba(15, 23, 42, 0.5)',
                    padding: '8px 12px',
                    borderRadius: '6px',
                    fontSize: '12px',
                    color: '#93c5fd'
                  }}>
                    <FileText size={14} />
                    <span>{title}</span>
                  </div>
                ))
              ) : (
                <div style={{ fontSize: '12px', color: '#64748b' }}>No documents cited.</div>
              )}
            </div>
          </div>

          {/* Agent Notes Timeline & Input */}
          <div style={{
            background: 'rgba(30, 41, 59, 0.4)',
            border: '1px solid rgba(255, 255, 255, 0.08)',
            borderRadius: '12px',
            padding: '18px'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#94a3b8', fontSize: '12px', fontWeight: 600, marginBottom: '12px' }}>
              <Clock size={14} color="#fbbf24" />
              <span>INTERNAL AGENT AUDIT NOTES</span>
            </div>

            {/* Existing Notes */}
            <div style={{
              background: 'rgba(15, 23, 42, 0.6)',
              padding: '12px',
              borderRadius: '8px',
              fontSize: '12px',
              color: '#cbd5e1',
              lineHeight: '1.5',
              maxHeight: '150px',
              overflowY: 'auto',
              whiteSpace: 'pre-wrap',
              marginBottom: '12px'
            }}>
              {ticket.agent_notes ? ticket.agent_notes : 'No internal agent notes added yet.'}
            </div>

            {/* Append Note Form */}
            <form onSubmit={handleAddNote} style={{ display: 'flex', gap: '8px' }}>
              <input
                type="text"
                placeholder="Add an internal note or action taken..."
                value={newNote}
                onChange={(e) => setNewNote(e.target.value)}
                style={{
                  flex: 1,
                  background: 'rgba(15, 23, 42, 0.8)',
                  border: '1px solid rgba(255, 255, 255, 0.15)',
                  borderRadius: '8px',
                  padding: '8px 12px',
                  color: '#f8fafc',
                  fontSize: '13px',
                  outline: 'none'
                }}
              />
              <button
                type="submit"
                disabled={isSubmittingNote || !newNote.trim()}
                style={{
                  background: 'linear-gradient(135deg, #4f46e5 0%, #3b82f6 100%)',
                  border: 'none',
                  borderRadius: '8px',
                  color: '#ffffff',
                  padding: '0 16px',
                  fontSize: '12px',
                  fontWeight: 600,
                  cursor: newNote.trim() && !isSubmittingNote ? 'pointer' : 'default',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px'
                }}
              >
                <Send size={13} />
                <span>Append</span>
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
};
