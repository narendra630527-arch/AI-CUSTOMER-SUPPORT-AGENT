import React, { useState, useEffect, useCallback } from 'react';
import { Shield, LayoutDashboard, AlertCircle, LogOut } from 'lucide-react';
import {
  Ticket,
  AnalyticsSummary,
  TicketFilterParams,
  UserProfile,
  fetchTickets,
  fetchAnalytics,
  setAuthToken,
  setOnUnauthorized
} from './api';
import { LoginPage } from './components/LoginPage';
import { KPICards } from './components/KPICards';
import { AnalyticsCharts } from './components/AnalyticsCharts';
import { FilterBar } from './components/FilterBar';
import { TicketTable } from './components/TicketTable';
import { TicketDetailModal } from './components/TicketDetailModal';

export function App() {
  const [currentUser, setCurrentUser] = useState<UserProfile | null>(null);
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [totalTickets, setTotalTickets] = useState(0);
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [selectedTicket, setSelectedTicket] = useState<Ticket | null>(null);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [filters, setFilters] = useState<TicketFilterParams>({
    status: 'all',
    priority: 'all',
    assigned_team: 'all',
    search: '',
    sortBy: 'created_at',
    sortOrder: 'desc',
    limit: 50,
    offset: 0
  });

  // Intercept 401 Unauthorized to trigger login page
  useEffect(() => {
    setOnUnauthorized(() => {
      setCurrentUser(null);
      setError('Session expired. Please log in again.');
    });
  }, []);

  const loadData = useCallback(async () => {
    if (!currentUser) return;
    setIsRefreshing(true);
    setError(null);
    try {
      const [ticketData, analyticsData] = await Promise.all([
        fetchTickets(filters),
        fetchAnalytics()
      ]);
      setTickets(ticketData.tickets);
      setTotalTickets(ticketData.total);
      setAnalytics(analyticsData);
    } catch (err: any) {
      setError(err.message || 'Failed to load tickets from backend');
    } finally {
      setIsRefreshing(false);
    }
  }, [filters, currentUser]);

  useEffect(() => {
    if (currentUser) {
      loadData();
    }
  }, [loadData, currentUser]);

  // 30s Polling interval
  useEffect(() => {
    if (!autoRefresh || !currentUser) return;
    const interval = setInterval(() => {
      loadData();
    }, 30000);
    return () => clearInterval(interval);
  }, [autoRefresh, loadData, currentUser]);

  const handleFilterChange = (newFilters: Partial<TicketFilterParams>) => {
    setFilters((prev) => ({ ...prev, ...newFilters }));
  };

  const handleSortChange = (column: string) => {
    setFilters((prev) => {
      const isSameCol = prev.sortBy === column;
      const newOrder = isSameCol && prev.sortOrder === 'desc' ? 'asc' : 'desc';
      return { ...prev, sortBy: column, sortOrder: newOrder, offset: 0 };
    });
  };

  const handleTicketUpdated = (updated: Ticket) => {
    setSelectedTicket(updated);
    setTickets((prev) => prev.map((t) => (t.ticket_id === updated.ticket_id ? updated : t)));
    fetchAnalytics().then(setAnalytics).catch(() => {});
  };

  const handleLogout = () => {
    setAuthToken(null);
    setCurrentUser(null);
  };

  if (!currentUser) {
    return <LoginPage onLoginSuccess={(user) => setCurrentUser(user)} />;
  }

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      {/* Top Navigation Bar */}
      <header style={{
        background: 'rgba(15, 23, 42, 0.9)',
        backdropFilter: 'blur(12px)',
        borderBottom: '1px solid rgba(255, 255, 255, 0.08)',
        padding: '14px 32px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        position: 'sticky',
        top: 0,
        zIndex: 100
      }}>
        {/* Brand */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{
            width: '38px',
            height: '38px',
            borderRadius: '10px',
            background: 'linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: '#fff',
            boxShadow: '0 4px 12px rgba(79, 70, 229, 0.35)'
          }}>
            <Shield size={20} />
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <h1 style={{ fontSize: '17px', fontWeight: 800, color: '#f8fafc', margin: 0, letterSpacing: '-0.02em' }}>
                NovaCart Support Central
              </h1>
              <span style={{
                background: 'rgba(79, 70, 229, 0.2)',
                color: '#a5b4fc',
                fontSize: '11px',
                fontWeight: 700,
                padding: '2px 8px',
                borderRadius: '6px',
                border: '1px solid rgba(79, 70, 229, 0.4)'
              }}>
                OPERATIONS DASHBOARD
              </span>
            </div>
            <p style={{ fontSize: '11px', color: '#94a3b8', margin: 0 }}>
              AI Grounded Ticket Management & Specialist Handover System
            </p>
          </div>
        </div>

        {/* Operator Profile & Logout */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            background: 'rgba(30, 41, 59, 0.6)',
            padding: '6px 14px',
            borderRadius: '20px',
            border: '1px solid rgba(255, 255, 255, 0.08)'
          }}>
            <span style={{
              width: '8px',
              height: '8px',
              borderRadius: '50%',
              backgroundColor: '#10b981',
              boxShadow: '0 0 8px #10b981'
            }} />
            <span style={{ fontSize: '12px', color: '#cbd5e1', fontWeight: 500 }}>Live Queue Sync Active</span>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div style={{
              width: '36px',
              height: '36px',
              borderRadius: '50%',
              background: currentUser.role === 'admin' ? 'linear-gradient(135deg, #7c3aed 0%, #a855f7 100%)' : 'linear-gradient(135deg, #059669 0%, #10b981 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#fff',
              fontWeight: 700,
              fontSize: '13px'
            }}>
              {currentUser.name.split(' ').map(n => n[0]).join('').toUpperCase() || 'OP'}
            </div>
            <div style={{ textAlign: 'left' }}>
              <div style={{ fontSize: '13px', fontWeight: 600, color: '#f8fafc' }}>{currentUser.name}</div>
              <div style={{ fontSize: '11px', color: '#94a3b8' }}>{currentUser.team} ({currentUser.role.toUpperCase()})</div>
            </div>
          </div>

          <button
            onClick={handleLogout}
            style={{
              background: 'rgba(239, 68, 68, 0.1)',
              border: '1px solid rgba(239, 68, 68, 0.25)',
              color: '#f87171',
              borderRadius: '8px',
              padding: '6px 12px',
              fontSize: '12px',
              fontWeight: 600,
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              transition: 'all 0.2s'
            }}
            title="Log out from dashboard"
          >
            <LogOut size={14} />
            <span>Logout</span>
          </button>
        </div>
      </header>

      {/* Main Content Area */}
      <main style={{ flex: 1, padding: '28px 32px', maxWidth: '1600px', margin: '0 auto', width: '100%' }}>
        {/* Error Notification */}
        {error && (
          <div style={{
            background: 'rgba(239, 68, 68, 0.15)',
            border: '1px solid rgba(239, 68, 68, 0.3)',
            borderRadius: '10px',
            padding: '12px 16px',
            color: '#fca5a5',
            fontSize: '13px',
            marginBottom: '20px',
            display: 'flex',
            alignItems: 'center',
            gap: '8px'
          }}>
            <AlertCircle size={16} />
            <span>{error}</span>
          </div>
        )}

        {/* KPI Metrics Header */}
        <KPICards analytics={analytics} />

        {/* Analytics Distribution Charts */}
        <AnalyticsCharts analytics={analytics} />

        {/* Filter Controls Bar */}
        <FilterBar
          filters={filters}
          onFilterChange={handleFilterChange}
          onRefresh={loadData}
          isRefreshing={isRefreshing}
          autoRefresh={autoRefresh}
          onToggleAutoRefresh={() => setAutoRefresh(!autoRefresh)}
        />

        {/* Ticket List Table */}
        <TicketTable
          tickets={tickets}
          total={totalTickets}
          limit={filters.limit || 50}
          offset={filters.offset || 0}
          sortBy={filters.sortBy || 'created_at'}
          sortOrder={filters.sortOrder || 'desc'}
          onSortChange={handleSortChange}
          onPageChange={(newOffset) => handleFilterChange({ offset: newOffset })}
          onSelectTicket={(ticket) => setSelectedTicket(ticket)}
          selectedTicketId={selectedTicket?.ticket_id || null}
        />
      </main>

      {/* Ticket Detailed Inspection Drawer */}
      <TicketDetailModal
        ticket={selectedTicket}
        onClose={() => setSelectedTicket(null)}
        onTicketUpdated={handleTicketUpdated}
      />
    </div>
  );
}
