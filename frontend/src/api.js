const API_BASE_URL = 'http://localhost:8000';

// Helper to make requests with authorization
async function apiRequest(endpoint, options = {}) {
  const token = localStorage.getItem('access_token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
    ...options.headers
  };

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers
  });

  if (!response.ok) {
    let errorDetail = 'API Request Failed';
    try {
      const errorJson = await response.json();
      errorDetail = errorJson.detail || errorDetail;
    } catch {
      // Use status text if json parsing fails
      errorDetail = response.statusText || errorDetail;
    }
    throw new Error(errorDetail);
  }

  return response.json();
}

export const api = {
  // Authentication
  async register(email, password) {
    const data = await apiRequest('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password })
    });
    if (data.access_token) {
      localStorage.setItem('access_token', data.access_token);
      localStorage.setItem('user_id', data.user_id);
    }
    return data;
  },

  async login(email, password) {
    const data = await apiRequest('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password })
    });
    if (data.access_token) {
      localStorage.setItem('access_token', data.access_token);
      localStorage.setItem('user_id', data.user_id);
    }
    return data;
  },

  logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_id');
  },

  async getCurrentUser() {
    return apiRequest('/api/auth/me');
  },

  // Profile Management
  async getProfile() {
    return apiRequest('/api/profile');
  },

  async updateProfile(profileData) {
    return apiRequest('/api/profile', {
      method: 'PUT',
      body: JSON.stringify(profileData)
    });
  },

  // Memories
  async getMemories() {
    return apiRequest('/api/profile/memories');
  },

  async deleteMemory(key) {
    return apiRequest(`/api/profile/memories/${encodeURIComponent(key)}`, {
      method: 'DELETE'
    });
  },

  // Scholarship Discovery
  async getScholarships() {
    return apiRequest('/api/profile/scholarships');
  },

  // Chat/Orchestrator
  async getSessions() {
    return apiRequest('/api/chat/sessions');
  },

  async getSessionHistory(sessionId) {
    return apiRequest(`/api/chat/history/${sessionId}`);
  },

  async sendChatMessage(message, sessionId = null, forceAgent = null) {
    return apiRequest('/api/chat', {
      method: 'POST',
      body: JSON.stringify({
        message,
        session_id: sessionId,
        force_agent: forceAgent
      })
    });
  }
};
