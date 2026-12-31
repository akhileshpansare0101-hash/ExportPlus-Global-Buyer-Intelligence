const API_BASE = '/api';

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  });
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      message = data.detail || data.message || message;
    } catch {
      // ignore non-json error body
    }
    throw new Error(message);
  }
  return res.json();
}

export function buildQuery(params = {}) {
  const qs = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== '' && v !== 'All') {
      qs.set(k, String(v));
    }
  });
  const str = qs.toString();
  return str ? `?${str}` : '';
}

export const api = {
  health: () => request('/health'),
  meta: () => request('/meta'),
  analytics: (filters = {}) => request(`/analytics/summary${buildQuery(filters)}`),

  listBuyers: (params = {}) => request(`/buyers${buildQuery(params)}`),
  createBuyer: (payload) => request('/buyers', { method: 'POST', body: JSON.stringify(payload) }),
  updateBuyer: (id, payload) => request(`/buyers/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  deleteBuyer: (id) => request(`/buyers/${id}`, { method: 'DELETE' }),

  listApiConnections: () => request('/discovery/api/connections'),
  updateApiConnection: (id, payload) => request(`/discovery/api/connections/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  searchApiBuyers: (payload) => request('/discovery/api/search', { method: 'POST', body: JSON.stringify(payload) }),
  importApiBuyers: (payload) => request('/discovery/api/import', { method: 'POST', body: JSON.stringify(payload) }),
  listApiImports: () => request('/discovery/api/imports'),

  gmailStatus: () => request('/email/gmail-status'),
  verifyEmails: (payload) => request('/email/verify', { method: 'POST', body: JSON.stringify(payload) }),
  listTemplates: () => request('/email/templates'),
  createTemplate: (payload) => request('/email/templates', { method: 'POST', body: JSON.stringify(payload) }),
  updateTemplate: (id, payload) => request(`/email/templates/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  deleteTemplate: (id) => request(`/email/templates/${id}`, { method: 'DELETE' }),
  renderEmails: (payload) => request('/email/render', { method: 'POST', body: JSON.stringify(payload) }),
  recordOutreach: (payload) => request('/email/outreach', { method: 'POST', body: JSON.stringify(payload) }),
  listOutreachLogs: (limit = 30) => request(`/email/outreach-logs?limit=${limit}`),
  listFollowUps: () => request('/email/follow-ups'),

  getReport: (reportType, filters = {}) => request(`/reports/${reportType}${buildQuery(filters)}`),
  exportUrl: (path, filters = {}) => `${API_BASE}${path}${buildQuery(filters)}`,

  downloadEmailDraftsCsv: async (payload) => {
    const res = await fetch(`${API_BASE}/export/email-drafts.csv`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error('Failed to export email drafts CSV');
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'exportplus_email_drafts.csv';
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  },
};
