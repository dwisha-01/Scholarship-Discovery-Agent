import React, { useState, useEffect, useRef } from 'react';
import { 
  LogOut, 
  Plus, 
  Send, 
  BrainCircuit, 
  GraduationCap, 
  X, 
  AlertTriangle,
  User,
  Trash2
} from 'lucide-react';
import { api } from './api';

// Markdown helper to format agent responses
const formatMessage = (text) => {
  if (!text) return '';
  let formatted = text;
  
  // Headers (### Header)
  formatted = formatted.replace(/^### (.*$)/gim, '<h3>$1</h3>');
  formatted = formatted.replace(/^#### (.*$)/gim, '<h4>$1</h4>');
  formatted = formatted.replace(/^## (.*$)/gim, '<h2>$1</h2>');
  formatted = formatted.replace(/^# (.*$)/gim, '<h1>$1</h1>');
  
  // Bold (**bold**)
  formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
  
  // Bullet lists
  const lines = formatted.split('\n');
  let inList = false;
  const processedLines = lines.map(line => {
    const trimmed = line.trim();
    if (trimmed.startsWith('* ') || trimmed.startsWith('- ')) {
      const content = trimmed.substring(2);
      const prefix = inList ? '' : '<ul>';
      inList = true;
      return `${prefix}<li>${content}</li>`;
    } else {
      const suffix = inList ? '</ul>' : '';
      inList = false;
      return `${suffix}${line}`;
    }
  });
  if (inList) processedLines.push('</ul>');
  
  return processedLines.join('\n').replace(/\n/g, '<br/>');
};

export default function App() {
  // Auth state
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState(null);
  const [authMode, setAuthMode] = useState('login'); // 'login' or 'register'
  const [authEmail, setAuthEmail] = useState('');
  const [authPassword, setAuthPassword] = useState('');
  const [authError, setAuthError] = useState('');

  // Dashboard state
  const [sessions, setSessions] = useState([]);
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [profile, setProfile] = useState({
    full_name: null,
    gpa: null,
    family_income: null,
    major: null,
    state: null,
    category: null,
    extracurriculars: null,
    interests: null,
    documents_available: null,
    college_name: null,
    college_fees: null,
    profile_complete_pct: 0
  });
  const [memories, setMemories] = useState([]);
  const [scholarships, setScholarships] = useState([]);
  const [activeAgent, setActiveAgent] = useState('profile_collector');
  
  // UI Interactive state
  const [inputText, setInputText] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [selectedScholarship, setSelectedScholarship] = useState(null);
  const [error, setError] = useState('');

  // Profile Form state
  const [showProfileModal, setShowProfileModal] = useState(false);
  const [formName, setFormName] = useState('');
  const [formGpa, setFormGpa] = useState('');
  const [formIncome, setFormIncome] = useState('');
  const [formMajor, setFormMajor] = useState('');
  const [formState, setFormState] = useState('');
  const [formCategory, setFormCategory] = useState('General');
  const [formDocs, setFormDocs] = useState({
    'Resume': false,
    'Statement of Purpose': false,
    'Letter of Recommendation': false,
    'Income Certificate': false,
    'Caste Certificate': false,
    'Marksheet': false,
    'State Domicile Certificate': false,
    'Income Tax Returns': false,
    'College Admission Letter': false,
    'Minority Community Certificate': false,
    'Affidavit of Family Income': false,
    'College Fee Receipt': false
  });
  const [formCollegeName, setFormCollegeName] = useState('');
  const [formCollegeFees, setFormCollegeFees] = useState('');

  const messagesEndRef = useRef(null);

  // Check auth status on load
  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (token) {
      checkAuth();
    }
  }, []);

  // Fetch dashboard data when authenticated
  useEffect(() => {
    if (isAuthenticated) {
      fetchSessions();
      fetchProfile();
      fetchMemories();
      fetchScholarships();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isAuthenticated]);

  // Load chat history when currentSessionId changes
  useEffect(() => {
    if (currentSessionId) {
      fetchChatHistory(currentSessionId);
    } else {
      setMessages([]);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentSessionId]);

  // Scroll to bottom of chat
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  // Populate form when profile changes
  useEffect(() => {
    if (profile) {
      setFormName(profile.full_name || '');
      setFormGpa(profile.gpa !== null && profile.gpa !== undefined ? profile.gpa.toString() : '');
      setFormIncome(profile.family_income !== null && profile.family_income !== undefined ? profile.family_income.toString() : '');
      setFormMajor(profile.major || '');
      setFormState(profile.state || '');
      setFormCategory(profile.category || 'General');
      setFormCollegeName(profile.college_name || '');
      setFormCollegeFees(profile.college_fees !== null && profile.college_fees !== undefined ? profile.college_fees.toString() : '');
      
      const docsObj = {
        'Resume': false,
        'Statement of Purpose': false,
        'Letter of Recommendation': false,
        'Income Certificate': false,
        'Caste Certificate': false,
        'Marksheet': false,
        'State Domicile Certificate': false,
        'Income Tax Returns': false,
        'College Admission Letter': false,
        'Minority Community Certificate': false,
        'Affidavit of Family Income': false,
        'College Fee Receipt': false
      };
      
      if (profile.documents_available) {
        profile.documents_available.split(',').forEach(d => {
          const docTrim = d.trim();
          const matchingKey = Object.keys(docsObj).find(k => k.toLowerCase() === docTrim.toLowerCase());
          if (matchingKey) {
            docsObj[matchingKey] = true;
          }
        });
      }
      setFormDocs(docsObj);
    }
  }, [profile]);

  // Show profile form automatically if profile is incomplete
  useEffect(() => {
    if (isAuthenticated && profile && profile.profile_complete_pct < 100) {
      setShowProfileModal(true);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isAuthenticated, profile?.profile_complete_pct]);

  const checkAuth = async () => {
    try {
      const userData = await api.getCurrentUser();
      setUser(userData);
      setIsAuthenticated(true);
    } catch {
      api.logout();
      setIsAuthenticated(false);
    }
  };

  const handleAuthSubmit = async (e) => {
    e.preventDefault();
    setAuthError('');
    if (!authEmail || !authPassword) {
      setAuthError('Please fill in all fields.');
      return;
    }
    try {
      if (authMode === 'login') {
        await api.login(authEmail, authPassword);
      } else {
        await api.register(authEmail, authPassword);
      }
      setAuthEmail('');
      setAuthPassword('');
      await checkAuth();
    } catch (err) {
      setAuthError(err.message || 'Authentication failed');
    }
  };

  const handleLogout = () => {
    api.logout();
    setIsAuthenticated(false);
    setUser(null);
    setSessions([]);
    setCurrentSessionId(null);
    setMessages([]);
    setProfile({
      full_name: null,
      gpa: null,
      family_income: null,
      major: null,
      state: null,
      category: null,
      extracurriculars: null,
      interests: null,
      documents_available: null,
      college_name: null,
      college_fees: null,
      profile_complete_pct: 0
    });
    setFormName('');
    setFormGpa('');
    setFormIncome('');
    setFormMajor('');
    setFormState('');
    setFormCategory('General');
    setFormCollegeName('');
    setFormCollegeFees('');
    setMemories([]);
    setScholarships([]);
  };

  // API Call wraps
  const fetchSessions = async () => {
    try {
      const data = await api.getSessions();
      setSessions(data);
      if (data.length > 0 && !currentSessionId) {
        setCurrentSessionId(data[0].id);
        setActiveAgent(data[0].active_agent);
      }
    } catch {
      setError('Failed to fetch chat sessions');
    }
  };

  const fetchChatHistory = async (sessionId) => {
    try {
      const history = await api.getSessionHistory(sessionId);
      setMessages(history);
    } catch {
      setError('Failed to fetch chat history');
    }
  };

  const fetchProfile = async () => {
    try {
      const data = await api.getProfile();
      setProfile(data);
    } catch {
      setError('Failed to fetch profile details');
    }
  };

  const fetchMemories = async () => {
    try {
      const data = await api.getMemories();
      setMemories(data);
    } catch {
      setError('Failed to fetch long-term facts');
    }
  };

  const fetchScholarships = async () => {
    try {
      const data = await api.getScholarships();
      setScholarships(data);
    } catch {
      setError('Failed to fetch matching scholarships');
    }
  };

  const startNewChat = () => {
    setCurrentSessionId(null);
    setMessages([]);
    setActiveAgent('profile_collector');
  };

  const handleSendMessage = async (e, forcedAgent = null) => {
    if (e) e.preventDefault();
    const textToSend = inputText.trim();
    if (!textToSend && !forcedAgent) return;

    setError('');
    
    // Optimistic UI updates
    let updatedHistory = [...messages];
    if (textToSend) {
      updatedHistory.push({
        sender: 'user',
        message: textToSend,
        created_at: new Date().toISOString()
      });
      setMessages(updatedHistory);
      setInputText('');
    }

    setIsTyping(true);
    try {
      const payloadMessage = textToSend || `[Forced transition to ${forcedAgent}]`;
      const response = await api.sendChatMessage(
        payloadMessage,
        currentSessionId,
        forcedAgent
      );

      // Save new session id if started from a fresh state
      if (!currentSessionId) {
        setCurrentSessionId(response.session_id);
        fetchSessions();
      }

      // Add response message to local thread
      setMessages(prev => [
        ...prev,
        {
          sender: response.sender || response.active_agent,
          message: response.response,
          created_at: new Date().toISOString()
        }
      ]);

      setActiveAgent(response.active_agent);
      
      // Refresh user criteria / facts
      await fetchProfile();
      await fetchMemories();
      await fetchScholarships();

    } catch (err) {
      setError(err.message || 'Failed to send message');
    } finally {
      setIsTyping(false);
    }
  };

  const handleFormSubmit = async (e) => {
    e.preventDefault();
    try {
      const selectedDocs = Object.keys(formDocs).filter(k => formDocs[k]).join(', ');
      await api.updateProfile({
        full_name: formName || null,
        gpa: formGpa !== '' ? parseFloat(formGpa) : null,
        family_income: formIncome !== '' ? parseFloat(formIncome) : null,
        major: formMajor || null,
        state: formState || null,
        category: formCategory || 'General',
        documents_available: selectedDocs || null,
        college_name: formCollegeName || null,
        college_fees: formCollegeFees !== '' ? parseFloat(formCollegeFees) : null
      });

      // Refresh states
      await fetchProfile();
      await fetchMemories();
      const updatedScholarships = await api.getScholarships();
      setScholarships(updatedScholarships);
      setShowProfileModal(false);

      // Transition active agent to advisor and request matches
      const triggerMsg = "I have filled in my eligibility details. Please review my eligible schemes and tell me about the required documents.";
      setIsTyping(true);
      const response = await api.sendChatMessage(
        triggerMsg,
        currentSessionId,
        'advisor'
      );

      if (!currentSessionId) {
        setCurrentSessionId(response.session_id);
        fetchSessions();
      }

      setMessages(prev => [
        ...prev,
        {
          sender: 'user',
          message: triggerMsg,
          created_at: new Date().toISOString()
        },
        {
          sender: response.active_agent,
          message: response.response,
          created_at: new Date().toISOString()
        }
      ]);
      setActiveAgent(response.active_agent);

    } catch (err) {
      setError(err.message || 'Failed to update profile');
    } finally {
      setIsTyping(false);
    }
  };

  const handleDeleteMemory = async (key) => {
    try {
      await api.deleteMemory(key);
      await fetchMemories();
      // Optionally trigger agent alert in chat
      if (currentSessionId) {
        await handleSendMessage(null, activeAgent); // trigger reload context
      }
    } catch {
      setError(`Failed to delete memory key '${key}'`);
    }
  };

  const getAgentLabel = (agentKey) => {
    switch (agentKey) {
      case 'profile_collector': return 'Profile Collector Agent';
      case 'scholarship_finder': return 'Scholarship Finder Agent';
      case 'advisor': return 'Academic Advisor Agent';
      default: return 'College Assistant';
    }
  };

  const getAgentAvatarText = (agentKey) => {
    switch (agentKey) {
      case 'profile_collector': return 'PC';
      case 'scholarship_finder': return 'SF';
      case 'advisor': return 'AD';
      default: return 'AI';
    }
  };

  const getAgentStatusText = (agentKey) => {
    switch (agentKey) {
      case 'profile_collector': return 'Mapping eligibility details...';
      case 'scholarship_finder': return 'Searching live matches...';
      case 'advisor': return 'Reviewing documentation requirements...';
      default: return 'Online';
    }
  };

  const getAgentStyleClass = (agentKey) => {
    switch (agentKey) {
      case 'profile_collector': return 'state-collector';
      case 'scholarship_finder': return 'state-finder';
      case 'advisor': return 'state-advisor';
      default: return '';
    }
  };

  const formatCurrency = (val) => {
    if (val === null || val === undefined) return '';
    return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(val);
  };

  const isDocumentReady = (docName) => {
    if (!profile.documents_available) return false;
    const readyDocs = profile.documents_available.split(',').map(d => d.trim().toLowerCase());
    return readyDocs.includes(docName.toLowerCase());
  };

  // Rendering Authentication Screens
  if (!isAuthenticated) {
    return (
      <div className="auth-wrapper">
        <div className="auth-card">
          <div className="auth-logo">
            <GraduationCap size={32} />
            <span>DiscoverScholar</span>
          </div>
          <p className="auth-subtitle">
            AI-Driven College Fee & Scholarship Agent Dashboard
          </p>

          {authError && <div className="auth-error">{authError}</div>}

          <form onSubmit={handleAuthSubmit}>
            <div className="auth-form-group">
              <label>Email Address</label>
              <div className="auth-input-wrapper">
                <User className="auth-input-icon" size={18} />
                <input 
                  type="email" 
                  className="auth-input" 
                  placeholder="name@university.edu"
                  value={authEmail}
                  onChange={(e) => setAuthEmail(e.target.value)}
                  required
                />
              </div>
            </div>

            <div className="auth-form-group">
              <label>Password</label>
              <div className="auth-input-wrapper">
                <BrainCircuit className="auth-input-icon" size={18} />
                <input 
                  type="password" 
                  className="auth-input" 
                  placeholder="••••••••"
                  value={authPassword}
                  onChange={(e) => setAuthPassword(e.target.value)}
                  required
                />
              </div>
            </div>

            <button type="submit" className="auth-btn">
              {authMode === 'login' ? 'Login Dashboard' : 'Register Account'}
            </button>
          </form>

          <div className="auth-switch">
            {authMode === 'login' ? (
              <>
                New student?{' '}
                <span className="auth-switch-link" onClick={() => setAuthMode('register')}>
                  Create an account
                </span>
              </>
            ) : (
              <>
                Already registered?{' '}
                <span className="auth-switch-link" onClick={() => setAuthMode('login')}>
                  Sign in here
                </span>
              </>
            )}
          </div>
        </div>
      </div>
    );
  }

  // Dashboard Application Panel
  return (
    <div className="dashboard-shell">
      
      {/* COLUMN 1: Profile & Memories Sidebar */}
      <aside className="dashboard-sidebar">
        
        {/* Header */}
        <div className="sidebar-header">
          <div className="sidebar-logo">
            <GraduationCap size={22} />
            <span>DiscoverScholar</span>
          </div>
          <button className="logout-btn" onClick={handleLogout} title="Log Out">
            <LogOut size={18} />
          </button>
        </div>

        {user && (
          <div className="user-email-display" title={`Logged in as ${user.email}`}>
            <User size={12} />
            <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{user.email}</span>
          </div>
        )}

        {/* Sessions Horizontal Bar */}
        <div className="sessions-section">
          <div className="sessions-header">
            <span className="section-title" style={{ marginBottom: 0 }}>Chats</span>
            <button className="new-chat-btn" onClick={startNewChat}>
              <Plus size={14} />
              <span>New</span>
            </button>
          </div>
          <div className="session-pills">
            {sessions.map((s) => (
              <div 
                key={s.id} 
                className={`session-pill ${currentSessionId === s.id ? 'active' : ''}`}
                onClick={() => {
                  setCurrentSessionId(s.id);
                  setActiveAgent(s.active_agent);
                }}
              >
                Chat ID: {s.id.substring(0, 6)}...
              </div>
            ))}
            {sessions.length === 0 && (
              <div className="empty-state-text" style={{ fontSize: '0.7rem', marginTop: 0 }}>No active chats</div>
            )}
          </div>
        </div>

        {/* Profile Card */}
        <div className="profile-section">
          <div className="section-header-row">
            <span className="section-title">Eligibility Criteria</span>
            <button className="edit-profile-btn" onClick={() => setShowProfileModal(true)} title="Edit profile">
              Edit
            </button>
          </div>
          
          <div className="profile-progress-wrapper">
            <div className="progress-bar-label">
              <span>Completeness</span>
              <span>{profile.profile_complete_pct}%</span>
            </div>
            <div className="progress-bar-bg">
              <div className="progress-bar-fill" style={{ width: `${profile.profile_complete_pct}%` }}></div>
            </div>
          </div>

          <div className="profile-grid">
            <div className="profile-pill">
              <span className="pill-label">Full Name</span>
              <span className={`pill-value ${!profile.full_name ? 'empty' : ''}`}>
                {profile.full_name || 'Not set'}
              </span>
            </div>

            <div className="profile-pill">
              <span className="pill-label">CGPA (out of 10.0)</span>
              <span className={`pill-value ${profile.gpa === null ? 'empty' : ''}`}>
                {profile.gpa !== null ? profile.gpa.toFixed(2) : 'Not set'}
              </span>
            </div>

            <div className="profile-pill">
              <span className="pill-label">Income</span>
              <span className={`pill-value ${profile.family_income === null ? 'empty' : ''}`}>
                {profile.family_income !== null ? formatCurrency(profile.family_income) : 'Not set'}
              </span>
            </div>

            <div className="profile-pill">
              <span className="pill-label">Major</span>
              <span className={`pill-value ${!profile.major ? 'empty' : ''}`}>
                {profile.major || 'Not set'}
              </span>
            </div>

            <div className="profile-pill">
              <span className="pill-label">State Domicile</span>
              <span className={`pill-value ${!profile.state ? 'empty' : ''}`}>
                {profile.state || 'Not set'}
              </span>
            </div>

            <div className="profile-pill">
              <span className="pill-label">Category</span>
              <span className={`pill-value ${!profile.category ? 'empty' : ''}`}>
                {profile.category || 'General'}
              </span>
            </div>

            <div className="profile-pill">
              <span className="pill-label">College Name</span>
              <span className={`pill-value ${!profile.college_name ? 'empty' : ''}`}>
                {profile.college_name || 'Not set'}
              </span>
            </div>

            <div className="profile-pill">
              <span className="pill-label">College Fees</span>
              <span className={`pill-value ${profile.college_fees === null ? 'empty' : ''}`}>
                {profile.college_fees !== null ? formatCurrency(profile.college_fees) : 'Not set'}
              </span>
            </div>
          </div>
        </div>

        {/* Memories (Facts list) */}
        <div className="memories-section">
          <span className="section-title">Long-Term Memory Facts</span>
          <ul className="memories-list">
            {memories.map((m) => (
              <li key={m.key} className="memory-item">
                <div className="memory-content">
                  <div className="memory-key">{m.key.replace(/_/g, ' ')}</div>
                  <div className="memory-val">{m.value}</div>
                </div>
                <button className="memory-delete" onClick={() => handleDeleteMemory(m.key)} title="Forget fact">
                  <Trash2 size={13} />
                </button>
              </li>
            ))}
            {memories.length === 0 && (
              <div className="empty-state-text">No facts stored in long term memory yet. Chat with the agent to capture details.</div>
            )}
          </ul>
        </div>
      </aside>

      {/* COLUMN 2: Chat Orchestrator Interface */}
      <section className="dashboard-chat-area">
        
        {/* Agent Header */}
        <div className="chat-agent-header">
          <div className="agent-profile">
            <div className={`agent-avatar ${getAgentStyleClass(activeAgent)}`}>
              {getAgentAvatarText(activeAgent)}
            </div>
            <div className="agent-info">
              <span className="agent-name">{getAgentLabel(activeAgent)}</span>
              <span className="agent-status">
                <div className={`status-dot ${getAgentStyleClass(activeAgent)}`}></div>
                {getAgentStatusText(activeAgent)}
              </span>
            </div>
          </div>

          {/* Quick Agent Overrides */}
          <div className="agent-override-switches">
            <button 
              className={`override-btn ${activeAgent === 'profile_collector' ? `active state-collector` : ''}`}
              onClick={() => handleSendMessage(null, 'profile_collector')}
            >
              Collector
            </button>
            <button 
              className={`override-btn ${activeAgent === 'scholarship_finder' ? `active state-finder` : ''}`}
              onClick={() => handleSendMessage(null, 'scholarship_finder')}
            >
              Finder
            </button>
            <button 
              className={`override-btn ${activeAgent === 'advisor' ? `active state-advisor` : ''}`}
              onClick={() => handleSendMessage(null, 'advisor')}
            >
              Advisor
            </button>
          </div>
        </div>

        {/* Message Thread */}
        <div className="chat-messages-container">
          {error && <div className="auth-error" style={{ margin: '0 0 10px 0' }}>{error}</div>}
          
          {messages.length === 0 && profile.profile_complete_pct < 100 && (
            <div className="profile-completion-prompt">
              <div className="completion-icon-wrapper">
                <BrainCircuit size={36} />
              </div>
              <h3>Configure Eligibility Profile</h3>
              <p>Fill out your details like CGPA (on a 10.0 scale) and family income to instantly view matching scholarship schemes and speak to the Advisor.</p>
              <button className="primary-form-btn" onClick={() => setShowProfileModal(true)}>
                Fill Eligibility Form
              </button>
            </div>
          )}

          {messages.map((msg, index) => {
            const isUser = msg.sender === 'user';
            const agentClass = isUser ? '' : getAgentStyleClass(msg.sender);
            return (
              <div 
                key={index} 
                className={`message-bubble ${isUser ? 'user' : `agent ${agentClass}`}`}
              >
                {!isUser && (
                  <div className="pill-label" style={{ marginBottom: '4px', fontSize: '0.65rem', fontWeight: 600, color: 'var(--agent-color)' }}>
                    {getAgentLabel(msg.sender)}
                  </div>
                )}
                <div dangerouslySetInnerHTML={{ __html: formatMessage(msg.message) }} />
                <div className="message-meta">
                  {new Date(msg.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </div>
              </div>
            );
          })}

          {isTyping && (
            <div className="typing-indicator">
              <div className="typing-dot"></div>
              <div className="typing-dot"></div>
              <div className="typing-dot"></div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Message Input Box */}
        <div className="chat-input-area">
          <form className="chat-form" onSubmit={(e) => handleSendMessage(e)}>
            <input 
              type="text" 
              className="chat-input-field"
              placeholder="Tell me about your GPA, major, or ask scholarship questions..."
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              disabled={isTyping}
            />
            <button type="submit" className="send-btn" disabled={isTyping || !inputText.trim()}>
              <Send size={18} />
            </button>
          </form>
        </div>
      </section>

      {/* COLUMN 3: Scholarships List */}
      <section className="dashboard-scholarships-panel">
        
        {/* Header */}
        <div className="panel-header">
          <GraduationCap size={20} className="sidebar-logo" style={{ background: 'none', WebkitTextFillColor: 'initial' }} />
          <span className="panel-title">Matched Options ({scholarships.length})</span>
        </div>

        {/* Scholarships Cards list */}
        <div className="scholarships-list">
          {scholarships.map((s) => (
            <div 
              key={s.id} 
              className="scholarship-card"
              onClick={() => setSelectedScholarship(s)}
            >
              {s.match_score !== undefined && (
                <div className="match-score-badge">{s.match_score}</div>
              )}
              <div className="card-top">
                <div className="scholarship-name">{s.name}</div>
                <div className={`eligibility-tag ${s.is_eligible ? 'eligible' : 'ineligible'}`}>
                  {s.is_eligible ? 'Eligible' : 'Ineligible'}
                </div>
              </div>
              <div className="scholarship-provider">{s.provider}</div>
              
              <div className="card-middle">
                <span className="sch-amount">{s.amount}</span>
                <span className="sch-deadline">Due: {s.deadline}</span>
              </div>
            </div>
          ))}

          {scholarships.length === 0 && (
            <div className="empty-state-text" style={{ padding: '20px' }}>
              No scholarships matched yet. Provide your Name, GPA, State Domicile, and Family Income in the eligibility form to begin.
            </div>
          )}
        </div>
      </section>

      {/* SCHOLARSHIP DETAILS POPUP MODAL */}
      {selectedScholarship && (
        <div className="modal-backdrop" onClick={() => setSelectedScholarship(null)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <button className="modal-close" onClick={() => setSelectedScholarship(null)}>
              <X size={20} />
            </button>

            <h2 className="modal-name">{selectedScholarship.name}</h2>
            <p className="scholarship-provider" style={{ marginBottom: '16px' }}>
              Sponsored by {selectedScholarship.provider}
            </p>

            <div className="modal-meta-grid">
              <div className="modal-meta-pill">
                <div className="modal-meta-label">Grant Value</div>
                <div className="modal-meta-val" style={{ color: '#a855f7' }}>{selectedScholarship.amount}</div>
              </div>
              <div className="modal-meta-pill">
                <div className="modal-meta-label">Deadline</div>
                <div className="modal-meta-val">{selectedScholarship.deadline}</div>
              </div>
            </div>

            <div className="modal-section-title">Program Description</div>
            <p className="modal-desc">{selectedScholarship.description}</p>

            {/* Ineligibility alerts */}
            {!selectedScholarship.is_eligible && selectedScholarship.reasons_ineligible?.length > 0 && (
              <div className="modal-ineligibility-alert">
                <div className="modal-ineligibility-title">
                  <AlertTriangle size={14} style={{ display: 'inline', marginRight: '4px', verticalAlign: 'text-bottom' }} />
                  Eligibility Restrictions
                </div>
                {selectedScholarship.reasons_ineligible.map((reason, idx) => (
                  <div key={idx} className="modal-ineligibility-item">• {reason}</div>
                ))}
              </div>
            )}

            {/* Required Documents Checklist */}
            <div className="modal-section-title">Required Documents Checklist</div>
            <ul className="doc-checklist">
              {selectedScholarship.required_documents?.map((doc, idx) => {
                const ready = isDocumentReady(doc);
                const instruction = selectedScholarship.document_instructions?.[doc] || 'Provide a copy of the document.';
                return (
                  <li key={idx} className="doc-checklist-item">
                    <div className="doc-header-row">
                      <span className="doc-name">{doc}</span>
                      <span className={`doc-status-badge ${ready ? 'ready' : 'missing'}`}>
                        {ready ? 'Ready' : 'Missing'}
                      </span>
                    </div>
                    <div className="doc-instruction">{instruction}</div>
                  </li>
                );
              })}
              {(!selectedScholarship.required_documents || selectedScholarship.required_documents.length === 0) && (
                <div className="empty-state-text" style={{ textAlign: 'left' }}>No specific documentation required.</div>
              )}
            </ul>
          </div>
        </div>
      )}

      {/* PROFILE CONFIGURATION MODAL */}
      {showProfileModal && (
        <div className="modal-backdrop">
          <div className="modal-content" style={{ maxWidth: '600px' }}>
            {profile.profile_complete_pct >= 100 && (
              <button className="modal-close" onClick={() => setShowProfileModal(false)}>
                <X size={20} />
              </button>
            )}

            <h2 className="modal-name" style={{ textAlign: 'left' }}>
              {profile.profile_complete_pct < 100 ? 'Configure Your Eligibility Profile' : 'Edit Eligibility Profile'}
            </h2>
            <p className="scholarship-provider" style={{ marginBottom: '16px', textAlign: 'left' }}>
              Provide your academic and financial criteria to match with private and government schemes.
            </p>

            <form onSubmit={handleFormSubmit}>
              <div className="profile-form-grid">
                <div className="profile-form-group">
                  <label className="profile-form-label">Full Name</label>
                  <input 
                    type="text" 
                    className="profile-form-input" 
                    placeholder="John Doe"
                    value={formName}
                    onChange={(e) => setFormName(e.target.value)}
                    required
                  />
                </div>

                <div className="profile-form-group">
                  <label className="profile-form-label">Cumulative CGPA (on a 10.0 scale)</label>
                  <input 
                    type="number" 
                    step="0.01"
                    min="0.0"
                    max="10.0"
                    className="profile-form-input" 
                    placeholder="8.5"
                    value={formGpa}
                    onChange={(e) => setFormGpa(e.target.value)}
                    required
                  />
                </div>

                <div className="profile-form-group">
                  <label className="profile-form-label">Annual Family Income (INR - ₹)</label>
                  <input 
                    type="number" 
                    min="0"
                    className="profile-form-input" 
                    placeholder="600000"
                    value={formIncome}
                    onChange={(e) => setFormIncome(e.target.value)}
                    required
                  />
                </div>

                <div className="profile-form-group">
                  <label className="profile-form-label">Academic Major</label>
                  <input 
                    type="text" 
                    className="profile-form-input" 
                    placeholder="Computer Science"
                    value={formMajor}
                    onChange={(e) => setFormMajor(e.target.value)}
                    required
                  />
                </div>

                <div className="profile-form-group">
                  <label className="profile-form-label">State of Domicile</label>
                  <input 
                    type="text" 
                    className="profile-form-input" 
                    placeholder="Maharashtra"
                    value={formState}
                    onChange={(e) => setFormState(e.target.value)}
                    required
                  />
                </div>

                <div className="profile-form-group">
                  <label className="profile-form-label">College Name</label>
                  <input 
                    type="text" 
                    className="profile-form-input" 
                    placeholder="Mumbai University"
                    value={formCollegeName}
                    onChange={(e) => setFormCollegeName(e.target.value)}
                    required
                  />
                </div>

                <div className="profile-form-group">
                  <label className="profile-form-label">Annual College Fees (INR - ₹)</label>
                  <input 
                    type="number" 
                    min="0"
                    className="profile-form-input" 
                    placeholder="120000"
                    value={formCollegeFees}
                    onChange={(e) => setFormCollegeFees(e.target.value)}
                    required
                  />
                </div>

                <div className="profile-form-group">
                  <label className="profile-form-label">Social Category</label>
                  <select 
                    className="profile-form-select"
                    value={formCategory}
                    onChange={(e) => setFormCategory(e.target.value)}
                  >
                    <option value="General">General</option>
                    <option value="OBC">OBC (Other Backward Classes)</option>
                    <option value="SC">SC (Scheduled Caste)</option>
                    <option value="ST">ST (Scheduled Tribe)</option>
                    <option value="Minority">Minority</option>
                  </select>
                </div>

                <div className="profile-form-group full-width">
                  <label className="profile-form-label">Available Documents Checklist</label>
                  <div className="profile-docs-checklist-container">
                    {Object.keys(formDocs).map((docName) => (
                      <label key={docName} className="profile-doc-checkbox-label">
                        <input 
                          type="checkbox"
                          checked={formDocs[docName]}
                          onChange={(e) => setFormDocs(prev => ({ ...prev, [docName]: e.target.checked }))}
                        />
                        <span>{docName}</span>
                      </label>
                    ))}
                  </div>
                </div>
              </div>

              <div className="profile-form-actions">
                {profile.profile_complete_pct >= 100 && (
                  <button 
                    type="button" 
                    className="profile-cancel-btn" 
                    onClick={() => setShowProfileModal(false)}
                  >
                    Cancel
                  </button>
                )}
                <button type="submit" className="profile-save-btn">
                  Save & Find Schemes
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  );
}
