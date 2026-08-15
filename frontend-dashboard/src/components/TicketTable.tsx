import React from 'react';
import { ChevronLeft, ChevronRight, ArrowUpDown, ShieldAlert, Sparkles, User, ExternalLink } from 'lucide-react';
import { Ticket } from '../api';

interface TicketTableProps {
  tickets: Ticket[];
  total: number;
  limit: number;
  offset: number;
  sortBy: string;
  sortOrder: 'asc' | 'desc';
  onSortChange: (column: string) => void;
  onPageChange: (newOffset: number) => void;
  onSelectTicket: (ticket: Ticket) => void;
  selectedTicketId: string | null;
}

export const TicketTable: React.FC<TicketTableProps> = ({
  tickets,
  total,
  limit,
  offset,
  sortBy,
  sortOrder,
  onSortChange,
  onPageChange,
  onSelectTicket,
  selectedTicketId
}) => {
  const currentPage = Math.floor(offset / limit) + 1;
  const totalPages = Math.max(1, Math.ceil(total / limit));

  const formatIntent = (intent: string) => {
    return intent.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
  };

  const formatDate = (dateStr: string) => {
    try {
      const d = new Date(dateStr);
      return d.toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
    } catch {
      return dateStr;
    }
  };

  return (
    <div style={{
      background: 'rgba(17, 24, 39, 0.85)',
      border: '1px solid rgba(255, 255, 255, 0.08)',
      borderRadius: '14px',
      overflow: 'hidden',
      backdropFilter: 'blur(10px)'
    }}>
      <div style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '13px' }}>
          <thead>
            <tr style={{
              background: 'rgba(30, 41, 59, 0.6)',
              borderBottom: '1px solid rgba(255, 255, 255, 0.1)',
              color: '#94a3b8',
              fontSize: '11px',
              textTransform: 'uppercase',
              letterSpacing: '0.05em'
            }}>
              <th style={{ padding: '14px 16px' }}>Ticket ID</th>
              <th style={{ padding: '14px 16px' }}>Customer Query</th>
              <th style={{ padding: '14px 16px' }}>Primary Intent</th>
              <th style={{ padding: '14px 16px' }}>Sentiment</th>
              <th
                onClick={() => onSortChange('priority')}
                style={{ padding: '14px 16px', cursor: 'pointer' }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <span>Priority</span>
                  <ArrowUpDown size={12} />
                </div>
              </th>
              <th style={{ padding: '14px 16px' }}>Status</th>
              <th style={{ padding: '14px 16px' }}>Assigned Team</th>
              <th
                onClick={() => onSortChange('created_at')}
                style={{ padding: '14px 16px', cursor: 'pointer' }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <span>Created</span>
                  <ArrowUpDown size={12} />
                </div>
              </th>
              <th style={{ padding: '14px 16px', textAlign: 'right' }}>Action</th>
            </tr>
          </thead>
          <tbody>
            {tickets.length === 0 ? (
              <tr>
                <td colSpan={9} style={{ padding: '40px', textAlign: 'center', color: '#64748b' }}>
                  No support tickets found matching current filters.
                </td>
              </tr>
            ) : (
              tickets.map((t) => {
                const isSelected = selectedTicketId === t.ticket_id;
                return (
                  <tr
                    key={t.ticket_id}
                    onClick={() => onSelectTicket(t)}
                    style={{
                      borderBottom: '1px solid rgba(255, 255, 255, 0.05)',
                      backgroundColor: isSelected ? 'rgba(79, 70, 229, 0.12)' : 'transparent',
                      cursor: 'pointer',
                      transition: 'background-color 0.15s ease'
                    }}
                    onMouseEnter={(e) => {
                      if (!isSelected) e.currentTarget.style.backgroundColor = 'rgba(255, 255, 255, 0.03)';
                    }}
                    onMouseLeave={(e) => {
                      if (!isSelected) e.currentTarget.style.backgroundColor = 'transparent';
                    }}
                  >
                    {/* Ticket ID */}
                    <td style={{ padding: '14px 16px', fontFamily: 'var(--font-mono)', fontWeight: 600, color: '#60a5fa' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                        {t.escalate && <ShieldAlert size={14} color="#f87171" />}
                        <span>{t.ticket_id}</span>
                      </div>
                    </td>

                    {/* Customer Query */}
                    <td style={{ padding: '14px 16px', color: '#f1f5f9', maxWidth: '300px' }}>
                      <div style={{
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        whiteSpace: 'nowrap',
                        fontWeight: 500
                      }}>
                        {t.customer_query}
                      </div>
                    </td>

                    {/* Intent */}
                    <td style={{ padding: '14px 16px', color: '#cbd5e1' }}>
                      {formatIntent(t.primary_intent)}
                    </td>

                    {/* Sentiment */}
                    <td style={{ padding: '14px 16px' }}>
                      <span style={{
                        fontSize: '11px',
                        textTransform: 'capitalize',
                        color: t.sentiment === 'angry' || t.sentiment === 'urgent' ? '#f87171' : t.sentiment === 'frustrated' ? '#facc15' : '#94a3b8'
                      }}>
                        {t.sentiment}
                      </span>
                    </td>

                    {/* Priority */}
                    <td style={{ padding: '14px 16px' }}>
                      <span className={`badge badge-${t.priority.toLowerCase()}`}>
                        {t.priority}
                      </span>
                    </td>

                    {/* Status */}
                    <td style={{ padding: '14px 16px' }}>
                      <span className={`badge badge-${t.status.toLowerCase()}`}>
                        {t.status.replace(/_/g, ' ')}
                      </span>
                    </td>

                    {/* Assigned Team */}
                    <td style={{ padding: '14px 16px', color: '#cbd5e1' }}>
                      {t.assigned_team}
                    </td>

                    {/* Created */}
                    <td style={{ padding: '14px 16px', color: '#94a3b8', fontSize: '12px' }}>
                      {formatDate(t.created_at)}
                    </td>

                    {/* Action */}
                    <td style={{ padding: '14px 16px', textAlign: 'right' }}>
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          onSelectTicket(t);
                        }}
                        style={{
                          background: 'rgba(59, 130, 246, 0.15)',
                          border: '1px solid rgba(59, 130, 246, 0.3)',
                          borderRadius: '6px',
                          color: '#60a5fa',
                          padding: '4px 8px',
                          fontSize: '11px',
                          fontWeight: 600,
                          cursor: 'pointer',
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '4px'
                        }}
                      >
                        <span>Inspect</span>
                        <ExternalLink size={11} />
                      </button>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination Footer */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '12px 20px',
        borderTop: '1px solid rgba(255, 255, 255, 0.08)',
        background: 'rgba(30, 41, 59, 0.4)',
        fontSize: '12px',
        color: '#94a3b8'
      }}>
        <div>
          Showing {Math.min(offset + 1, total)} - {Math.min(offset + limit, total)} of {total} tickets
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <button
            onClick={() => onPageChange(Math.max(0, offset - limit))}
            disabled={offset === 0}
            style={{
              background: 'rgba(255, 255, 255, 0.05)',
              border: '1px solid rgba(255, 255, 255, 0.1)',
              borderRadius: '6px',
              color: offset === 0 ? '#475569' : '#cbd5e1',
              padding: '6px 10px',
              cursor: offset === 0 ? 'default' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '4px'
            }}
          >
            <ChevronLeft size={14} />
            <span>Previous</span>
          </button>

          <span style={{ padding: '0 8px', color: '#f8fafc', fontWeight: 600 }}>
            Page {currentPage} of {totalPages}
          </span>

          <button
            onClick={() => onPageChange(offset + limit)}
            disabled={offset + limit >= total}
            style={{
              background: 'rgba(255, 255, 255, 0.05)',
              border: '1px solid rgba(255, 255, 255, 0.1)',
              borderRadius: '6px',
              color: offset + limit >= total ? '#475569' : '#cbd5e1',
              padding: '6px 10px',
              cursor: offset + limit >= total ? 'default' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '4px'
            }}
          >
            <span>Next</span>
            <ChevronRight size={14} />
          </button>
        </div>
      </div>
    </div>
  );
};
