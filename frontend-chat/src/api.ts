/**
 * API client for NovaCart Customer Chat Widget (Phase 4).
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface TicketSummary {
  ticket_id: string;
  session_id: string;
  created_at: string;
  primary_intent: string;
  sentiment: string;
  urgency: string;
  escalate: boolean;
  priority: string;
  assigned_team: string;
}

export interface QueryResult {
  ticket: TicketSummary;
  response_text: string;
  escalate: boolean;
  session_id: string;
  is_safe_notice: boolean;
  notice_text?: string;
}

export async function registerCustomer(email: string, name: string, password: string) {
  const res = await fetch(`${API_BASE_URL}/api/auth/customer/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, name, password })
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to register customer account.');
  }
  return await res.json();
}

export async function loginCustomer(email: string, password: string) {
  const res = await fetch(`${API_BASE_URL}/api/auth/customer/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password })
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to sign in with email and password.');
  }
  return await res.json();
}

export async function sendCustomerQuery(message: string, sessionId: string): Promise<QueryResult> {
  const res = await fetch(`${API_BASE_URL}/api/query`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      message: message.trim(),
      session_id: sessionId
    })
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || `Server returned error (${res.status})`);
  }

  const data = await res.json();
  const aiText = data.ai_response || data.response_text || '';
  const isEscalate = Boolean(data.ticket?.escalate || data.escalate);

  return {
    ticket: data.ticket,
    response_text: aiText,
    escalate: isEscalate,
    session_id: data.ticket?.session_id || sessionId,
    is_safe_notice: isEscalate,
    notice_text: isEscalate ? "This has been flagged for a specialist — someone will follow up shortly" : undefined
  };
}
