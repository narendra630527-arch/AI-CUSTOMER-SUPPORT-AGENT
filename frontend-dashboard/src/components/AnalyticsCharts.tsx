import React from 'react';
import { BarChart3, PieChart, Users2, ShieldAlert } from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell } from 'recharts';
import { AnalyticsSummary } from '../api';

interface AnalyticsChartsProps {
  analytics: AnalyticsSummary | null;
}

export const AnalyticsCharts: React.FC<AnalyticsChartsProps> = ({ analytics }) => {
  if (!analytics) return null;

  const total = Math.max(analytics.total_tickets || 1, 1);
  const pCounts = analytics.priority_counts || {};
  const intentCounts = analytics.intent_counts || {};
  const teamCounts = analytics.team_counts || {};

  const priorityData = [
    { name: 'Critical', count: pCounts['critical'] || 0, color: '#ef4444' },
    { name: 'High', count: pCounts['high'] || 0, color: '#f97316' },
    { name: 'Medium', count: pCounts['medium'] || 0, color: '#eab308' },
    { name: 'Low', count: pCounts['low'] || 0, color: '#64748b' }
  ];

  const intentData = Object.entries(intentCounts).map(([intent, count]) => ({
    name: intent.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
    count
  })).sort((a, b) => b.count - a.count);

  const teamEntries = Object.entries(teamCounts).sort((a, b) => b[1] - a[1]);

  return (
    <div style={{
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
      gap: '20px',
      marginBottom: '28px'
    }}>
      {/* 1. Priority Breakdown Meter */}
      <div style={{
        background: 'rgba(17, 24, 39, 0.75)',
        border: '1px solid rgba(255, 255, 255, 0.08)',
        borderRadius: '14px',
        padding: '20px',
        backdropFilter: 'blur(10px)'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
          <ShieldAlert size={18} color="#ef4444" />
          <h4 style={{ fontSize: '14px', fontWeight: 700, color: '#f8fafc', margin: 0 }}>
            Tickets by Priority Level
          </h4>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {priorityData.map((item) => {
            const pct = Math.round((item.count / total) * 100);
            return (
              <div key={item.name}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '4px' }}>
                  <span style={{ color: '#cbd5e1', fontWeight: 600 }}>{item.name}</span>
                  <span style={{ color: '#94a3b8' }}>{item.count} tickets ({pct}%)</span>
                </div>
                <div style={{
                  height: '8px',
                  background: 'rgba(255, 255, 255, 0.08)',
                  borderRadius: '4px',
                  overflow: 'hidden'
                }}>
                  <div style={{
                    height: '100%',
                    width: `${pct}%`,
                    background: item.color,
                    borderRadius: '4px',
                    transition: 'width 0.4s ease'
                  }} />
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* 2. Recharts Bar Chart: Tickets per Intent Category */}
      <div style={{
        background: 'rgba(17, 24, 39, 0.75)',
        border: '1px solid rgba(255, 255, 255, 0.08)',
        borderRadius: '14px',
        padding: '20px',
        backdropFilter: 'blur(10px)',
        display: 'flex',
        flexDirection: 'column'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
          <BarChart3 size={18} color="#60a5fa" />
          <h4 style={{ fontSize: '14px', fontWeight: 700, color: '#f8fafc', margin: 0 }}>
            Tickets by Intent Category (Recharts)
          </h4>
        </div>
        
        <div style={{ flex: 1, minHeight: '160px', width: '100%' }}>
          <ResponsiveContainer width="100%" height={160}>
            <BarChart data={intentData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <XAxis dataKey="name" stroke="#64748b" fontSize={10} tickLine={false} />
              <YAxis stroke="#64748b" fontSize={10} tickLine={false} allowDecimals={false} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#0f172a',
                  border: '1px solid rgba(255,255,255,0.1)',
                  borderRadius: '8px',
                  fontSize: '12px',
                  color: '#fff'
                }}
              />
              <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]}>
                {intentData.map((_, index) => (
                  <Cell key={`cell-${index}`} fill={['#3b82f6', '#6366f1', '#10b981', '#f59e0b', '#ec4899'][index % 5]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* 3. Assigned Team Queue Load */}
      <div style={{
        background: 'rgba(17, 24, 39, 0.75)',
        border: '1px solid rgba(255, 255, 255, 0.08)',
        borderRadius: '14px',
        padding: '20px',
        backdropFilter: 'blur(10px)'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
          <Users2 size={18} color="#a855f7" />
          <h4 style={{ fontSize: '14px', fontWeight: 700, color: '#f8fafc', margin: 0 }}>
            Assigned Team Load
          </h4>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          {teamEntries.slice(0, 4).map(([team, count]) => {
            const pct = Math.round((count / total) * 100);
            return (
              <div key={team}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '4px' }}>
                  <span style={{ color: '#cbd5e1' }}>{team}</span>
                  <span style={{ color: '#94a3b8', fontWeight: 600 }}>{count} cases</span>
                </div>
                <div style={{
                  height: '6px',
                  background: 'rgba(255, 255, 255, 0.08)',
                  borderRadius: '3px',
                  overflow: 'hidden'
                }}>
                  <div style={{
                    height: '100%',
                    width: `${pct}%`,
                    background: '#a855f7',
                    borderRadius: '3px'
                  }} />
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
