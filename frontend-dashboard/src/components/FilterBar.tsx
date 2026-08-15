import React from 'react';
import { Search, Filter, RefreshCw, X, Clock } from 'lucide-react';
import { TicketFilterParams } from '../api';

interface FilterBarProps {
  filters: TicketFilterParams;
  onFilterChange: (newFilters: Partial<TicketFilterParams>) => void;
  onRefresh: () => void;
  isRefreshing: boolean;
  autoRefresh: boolean;
  onToggleAutoRefresh: () => void;
}

export const FilterBar: React.FC<FilterBarProps> = ({
  filters,
  onFilterChange,
  onRefresh,
  isRefreshing,
  autoRefresh,
  onToggleAutoRefresh
}) => {
  return (
    <div style={{
      display: 'flex',
      flexWrap: 'wrap',
      gap: '12px',
      alignItems: 'center',
      justifyContent: 'space-between',
      marginBottom: '16px',
      background: 'rgba(17, 24, 39, 0.6)',
      padding: '12px 16px',
      borderRadius: '12px',
      border: '1px solid rgba(255, 255, 255, 0.08)'
    }}>
      {/* Left controls: Search & Filters */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px', alignItems: 'center', flex: 1, minWidth: '300px' }}>
        {/* Search Bar */}
        <div style={{
          position: 'relative',
          display: 'flex',
          alignItems: 'center',
          minWidth: '240px',
          flex: 1
        }}>
          <Search size={15} style={{ position: 'absolute', left: '12px', color: '#94a3b8' }} />
          <input
            type="text"
            placeholder="Search query, ticket ID, or team..."
            value={filters.search || ''}
            onChange={(e) => onFilterChange({ search: e.target.value, offset: 0 })}
            style={{
              width: '100%',
              background: 'rgba(30, 41, 59, 0.8)',
              border: '1px solid rgba(255, 255, 255, 0.12)',
              borderRadius: '8px',
              padding: '8px 32px 8px 34px',
              color: '#f8fafc',
              fontSize: '13px',
              outline: 'none',
              fontFamily: 'inherit'
            }}
          />
          {filters.search && (
            <button
              onClick={() => onFilterChange({ search: '', offset: 0 })}
              style={{
                position: 'absolute',
                right: '10px',
                background: 'none',
                border: 'none',
                color: '#94a3b8',
                cursor: 'pointer',
                padding: '2px'
              }}
            >
              <X size={14} />
            </button>
          )}
        </div>

        {/* Status Dropdown */}
        <select
          value={filters.status || 'all'}
          onChange={(e) => onFilterChange({ status: e.target.value, offset: 0 })}
          style={{
            background: 'rgba(30, 41, 59, 0.8)',
            border: '1px solid rgba(255, 255, 255, 0.12)',
            borderRadius: '8px',
            padding: '8px 12px',
            color: '#f8fafc',
            fontSize: '13px',
            outline: 'none',
            cursor: 'pointer'
          }}
        >
          <option value="all">All Statuses</option>
          <option value="open">Open</option>
          <option value="escalated">Escalated</option>
          <option value="in_progress">In Progress</option>
          <option value="resolved">Resolved</option>
          <option value="resolved_by_ai">Resolved by AI</option>
        </select>

        {/* Priority Dropdown */}
        <select
          value={filters.priority || 'all'}
          onChange={(e) => onFilterChange({ priority: e.target.value, offset: 0 })}
          style={{
            background: 'rgba(30, 41, 59, 0.8)',
            border: '1px solid rgba(255, 255, 255, 0.12)',
            borderRadius: '8px',
            padding: '8px 12px',
            color: '#f8fafc',
            fontSize: '13px',
            outline: 'none',
            cursor: 'pointer'
          }}
        >
          <option value="all">All Priorities</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>

        {/* Assigned Team Dropdown */}
        <select
          value={filters.assigned_team || 'all'}
          onChange={(e) => onFilterChange({ assigned_team: e.target.value, offset: 0 })}
          style={{
            background: 'rgba(30, 41, 59, 0.8)',
            border: '1px solid rgba(255, 255, 255, 0.12)',
            borderRadius: '8px',
            padding: '8px 12px',
            color: '#f8fafc',
            fontSize: '13px',
            outline: 'none',
            cursor: 'pointer'
          }}
        >
          <option value="all">All Teams</option>
          <option value="Security Operations">Security Operations</option>
          <option value="Billing Support">Billing Support</option>
          <option value="Tier-2 Technical Support">Tier-2 Tech Support</option>
          <option value="Logistics Support">Logistics Support</option>
          <option value="General Customer Care">General Customer Care</option>
        </select>
      </div>

      {/* Right controls: Refresh & Auto-Refresh Toggle */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
        <button
          onClick={onToggleAutoRefresh}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            background: autoRefresh ? 'rgba(16, 185, 129, 0.15)' : 'rgba(255, 255, 255, 0.05)',
            border: autoRefresh ? '1px solid rgba(16, 185, 129, 0.3)' : '1px solid rgba(255, 255, 255, 0.1)',
            color: autoRefresh ? '#34d399' : '#94a3b8',
            borderRadius: '8px',
            padding: '7px 12px',
            fontSize: '12px',
            fontWeight: 600,
            cursor: 'pointer',
            transition: 'all 0.2s'
          }}
          title="Toggle 30s auto-refresh polling"
        >
          <Clock size={13} />
          <span>Auto-Refresh (30s): {autoRefresh ? 'ON' : 'OFF'}</span>
        </button>

        <button
          onClick={onRefresh}
          disabled={isRefreshing}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            background: 'rgba(79, 70, 229, 0.2)',
            border: '1px solid rgba(79, 70, 229, 0.4)',
            color: '#a5b4fc',
            borderRadius: '8px',
            padding: '7px 14px',
            fontSize: '12px',
            fontWeight: 600,
            cursor: isRefreshing ? 'default' : 'pointer',
            transition: 'all 0.2s'
          }}
        >
          <RefreshCw size={13} style={{ animation: isRefreshing ? 'spin 1s linear infinite' : 'none' }} />
          <span>Refresh</span>
        </button>
      </div>
    </div>
  );
};
