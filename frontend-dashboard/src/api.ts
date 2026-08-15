/**
 * Unified API Client for NovaCart Agent Dashboard (Phase 7).
 * Handles JWT in-memory token storage, automatic authorization headers,
 * and intelligent IPv4 / localhost fallback.
 */

let inMemoryAuthToken: string | null = null;
let onUnauthorizedCallback: (() => void) | null = null;

const DEFAULT_API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';
let activeBaseUrl = DEFAULT_API_URL;

export function setAuthToken(token: string | null) {
  inMemoryAuthToken = token;
}

export function getAuthToken(): string | null {
  return inMemoryAuthToken;
}

export function setOnUnauthorized(callback: () => void) {
  onUnauthorizedCallback = callback;
}

export interface UserProfile {
  email: string;
  name: string;
  role: string;
  team: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: UserProfile;
}

export interface Ticket {
  ticket_id: string;
  session_id: string;
  created_at: string;
  updated_at: string;
  customer_query: string;
  primary_intent: string;
  matched_intents: string[];
  sentiment: string;
  urgency: string;
  confidence_score: number;
  retrieved_doc_ids: string[];
  retrieved_doc_titles: string[];
  ai_suggested_response: string;
  escalate: boolean;
  priority: 'critical' | 'high' | 'medium' | 'low';
  escalation_reason?: string | null;
  assigned_team: string;
  status: 'open' | 'escalated' | 'in_progress' | 'resolved' | 'resolved_by_ai';
  agent_notes?: string | null;
  assigned_agent?: string | null;
}

export interface TicketListResponse {
  total: number;
  tickets: Ticket[];
  limit: number;
  offset: number;
}

export interface AnalyticsSummary {
  total_tickets: number;
  escalated_unresolved: number;
  resolved_count: number;
  critical_count: number;
  priority_counts: { [key: string]: number };
  status_counts: { [key: string]: number };
  intent_counts: { [key: string]: number };
  team_counts: { [key: string]: number };
}

export interface TicketFilterParams {
  status?: string;
  priority?: string;
  assigned_team?: string;
  search?: string;
  sortBy?: string;
  sortOrder?: 'asc' | 'desc';
  limit?: number;
  offset?: number;
}

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...(options.headers || {})
  };

  if (inMemoryAuthToken) {
    (headers as any)['Authorization'] = `Bearer ${inMemoryAuthToken}`;
  }

  const urlsToTry = [
    `${activeBaseUrl}${endpoint}`,
    activeBaseUrl.includes('localhost')
      ? activeBaseUrl.replace('localhost', '127.0.0.1') + endpoint
      : activeBaseUrl.replace('127.0.0.1', 'localhost') + endpoint
  ];

  let lastError: Error | null = null;

  for (const url of urlsToTry) {
    try {
      const res = await fetch(url, {
        ...options,
        headers
      });

      if (res.status === 401) {
        inMemoryAuthToken = null;
        if (onUnauthorizedCallback) {
          onUnauthorizedCallback();
        }
        throw new Error('Unauthorized. Please log in.');
      }

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `Request failed with status ${res.status}`);
      }

      return await res.json();
    } catch (err: any) {
      lastError = err;
      if (err.message && err.message.includes('Unauthorized')) {
        throw err;
      }
    }
  }

  throw lastError || new Error('Failed to connect to backend server. Ensure backend is running on port 8000.');
}

export async function loginAgent(email: string, password: string): Promise<LoginResponse> {
  const urlsToTry = [
    `${activeBaseUrl}/api/auth/login`,
    activeBaseUrl.includes('localhost')
      ? activeBaseUrl.replace('localhost', '127.0.0.1') + '/api/auth/login'
      : activeBaseUrl.replace('127.0.0.1', 'localhost') + '/api/auth/login'
  ];

  let lastError: any = null;

  for (const url of urlsToTry) {
    try {
      const res = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: email.trim(), password: password.trim() })
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || 'Login failed. Please check your credentials.');
      }

      const data: LoginResponse = await res.json();
      setAuthToken(data.access_token);
      return data;
    } catch (err: any) {
      lastError = err;
    }
  }

  throw lastError || new Error('Cannot connect to backend on port 8000. Please ensure the backend server is running.');
}

export async function fetchTickets(params: TicketFilterParams = {}): Promise<TicketListResponse> {
  const queryParams = new URLSearchParams();
  if (params.status && params.status !== 'all') queryParams.append('status', params.status);
  if (params.priority && params.priority !== 'all') queryParams.append('priority', params.priority);
  if (params.assigned_team && params.assigned_team !== 'all') queryParams.append('assigned_team', params.assigned_team);
  if (params.search) queryParams.append('search', params.search);
  if (params.limit) queryParams.append('limit', params.limit.toString());
  if (params.offset !== undefined) queryParams.append('offset', params.offset.toString());

  const queryString = queryParams.toString();
  return request<TicketListResponse>(`/api/tickets${queryString ? `?${queryString}` : ''}`);
}

export async function fetchTicketById(ticketId: string): Promise<Ticket> {
  return request<Ticket>(`/api/tickets/${ticketId}`);
}

export async function updateTicket(
  ticketId: string, 
  updates: {
    status?: string;
    agent_notes?: string;
    assigned_agent?: string;
    priority?: string;
    assigned_team?: string;
  }
): Promise<Ticket> {
  return request<Ticket>(`/api/tickets/${ticketId}`, {
    method: 'PATCH',
    body: JSON.stringify(updates)
  });
}

export async function appendTicketNote(ticketId: string, note: string, agentName: string = 'Support Agent'): Promise<Ticket> {
  return request<Ticket>(`/api/tickets/${ticketId}/notes`, {
    method: 'POST',
    body: JSON.stringify({ note, agent_name: agentName })
  });
}

export async function fetchAnalytics(): Promise<AnalyticsSummary> {
  return request<AnalyticsSummary>('/api/analytics');
}
