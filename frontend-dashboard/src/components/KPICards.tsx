import React from 'react';
import { Layers, AlertTriangle, ShieldAlert, CheckCircle2, TrendingUp } from 'lucide-react';
import { AnalyticsSummary } from '../api';

interface KPICardsProps {
  analytics: AnalyticsSummary | null;
}

export const KPICards: React.FC<KPICardsProps> = ({ analytics }) => {
  if (!analytics) return null;

  const total = analytics.total_tickets || 0;
  const escalated = analytics.escalated_unresolved || 0;
  const critical = analytics.critical_count || 0;
  const resolved = analytics.resolved_count || (analytics.status_counts?.['resolved'] || 0) + (analytics.status_counts?.['resolved_by_ai'] || 0);
  const resolutionRate = total > 0 ? Math.round((resolved / total) * 100) : 0;

  return (
    <div style={{
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
      gap: '16px',
      marginBottom: '24px'
    }}>
      {/* Total Tickets Card */}
      <div style={{
        background: 'rgba(17, 24, 39, 0.75)',
        border: '1px solid rgba(255, 255, 255, 0.08)',
        borderRadius: '14px',
        padding: '18px 20px',
        backdropFilter: 'blur(10px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <div>
          <div style={{ fontSize: '12px', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
            Total Tickets
          </div>
          <div style={{ fontSize: '28px', fontWeight: 800, color: '#f8fafc', marginTop: '4px' }}>
            {total}
          </div>
          <div style={{ fontSize: '11px', color: '#64748b', marginTop: '2px' }}>
            Across all queues
          </div>
        </div>
        <div style={{
          width: '46px',
          height: '46px',
          borderRadius: '12px',
          background: 'rgba(79, 70, 229, 0.15)',
          color: '#818cf8',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center'
        }}>
          <Layers size={22} />
        </div>
      </div>

      {/* Escalated Unresolved Card */}
      <div style={{
        background: escalated > 0 ? 'rgba(239, 68, 68, 0.1)' : 'rgba(17, 24, 39, 0.75)',
        border: escalated > 0 ? '1px solid rgba(239, 68, 68, 0.3)' : '1px solid rgba(255, 255, 255, 0.08)',
        borderRadius: '14px',
        padding: '18px 20px',
        backdropFilter: 'blur(10px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }} className={escalated > 0 ? 'critical-pulse' : ''}>
        <div>
          <div style={{ fontSize: '12px', fontWeight: 600, color: '#fca5a5', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
            Escalated & Open
          </div>
          <div style={{ fontSize: '28px', fontWeight: 800, color: '#ef4444', marginTop: '4px' }}>
            {escalated}
          </div>
          <div style={{ fontSize: '11px', color: '#f87171', marginTop: '2px' }}>
            Requires human handover
          </div>
        </div>
        <div style={{
          width: '46px',
          height: '46px',
          borderRadius: '12px',
          background: 'rgba(239, 68, 68, 0.2)',
          color: '#f87171',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center'
        }}>
          <AlertTriangle size={22} />
        </div>
      </div>

      {/* Critical Security Incidents */}
      <div style={{
        background: 'rgba(17, 24, 39, 0.75)',
        border: '1px solid rgba(255, 255, 255, 0.08)',
        borderRadius: '14px',
        padding: '18px 20px',
        backdropFilter: 'blur(10px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <div>
          <div style={{ fontSize: '12px', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
            Critical Incidents
          </div>
          <div style={{ fontSize: '28px', fontWeight: 800, color: '#fb923c', marginTop: '4px' }}>
            {critical}
          </div>
          <div style={{ fontSize: '11px', color: '#64748b', marginTop: '2px' }}>
            Security / Outage triggers
          </div>
        </div>
        <div style={{
          width: '46px',
          height: '46px',
          borderRadius: '12px',
          background: 'rgba(249, 115, 22, 0.15)',
          color: '#fb923c',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center'
        }}>
          <ShieldAlert size={22} />
        </div>
      </div>

      {/* AI Resolution Rate */}
      <div style={{
        background: 'rgba(17, 24, 39, 0.75)',
        border: '1px solid rgba(255, 255, 255, 0.08)',
        borderRadius: '14px',
        padding: '18px 20px',
        backdropFilter: 'blur(10px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <div>
          <div style={{ fontSize: '12px', fontWeight: 600, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
            Resolution Rate
          </div>
          <div style={{ fontSize: '28px', fontWeight: 800, color: '#34d399', marginTop: '4px' }}>
            {resolutionRate}%
          </div>
          <div style={{ fontSize: '11px', color: '#6ee7b7', marginTop: '2px' }}>
            {resolved} tickets resolved
          </div>
        </div>
        <div style={{
          width: '46px',
          height: '46px',
          borderRadius: '12px',
          background: 'rgba(16, 185, 129, 0.15)',
          color: '#34d399',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center'
        }}>
          <CheckCircle2 size={22} />
        </div>
      </div>
    </div>
  );
};
