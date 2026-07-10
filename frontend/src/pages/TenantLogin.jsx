import React, { useState, useEffect, useContext, useRef } from 'react';
import { TenantContext } from '../components/TenantResolver';
import { 
  Building2, Lock, User, MessageSquare, Plus, FolderHeart, 
  ChevronRight, ChevronLeft, LogIn, Loader2, Sparkles, MessageCircle, AlertCircle, FileText
} from 'lucide-react';
import { 
  login, registerVisitor, getVisitorConversations, 
  createVisitorConversation, chatWithBot, getChatHistory 
} from '../lib/api';

export default function TenantLogin({ setToken }) {
  const tenant = useContext(TenantContext);
  
  // View states: 'chat' or 'login'
  const [viewMode, setViewMode] = useState('chat');
  
  // Auth Form states
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loginError, setLoginError] = useState('');
  const [loginLoading, setLoginLoading] = useState(false);

  // Visitor & Chat states
  const [visitorId, setVisitorId] = useState(localStorage.getItem('visitor_id'));
  const [conversations, setConversations] = useState([]);
  const [activeSessionId, setActiveSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  
  // Resume conversation prompt
  const [resumePrompt, setResumePrompt] = useState(null);

  const chatContainerRef = useRef(null);

  // 1. Initialize Visitor Identity
  useEffect(() => {
    const initVisitor = async () => {
      try {
        const data = await registerVisitor(visitorId);
        if (data.visitor_id) {
          localStorage.setItem('visitor_id', data.visitor_id);
          setVisitorId(data.visitor_id);
          // Fetch past conversations
          fetchConversations(data.visitor_id);
        }
      } catch (err) {
        console.error('Failed to register visitor:', err);
      }
    };
    initVisitor();
  }, []);

  // 2. Fetch Conversations List
  const fetchConversations = async (vid) => {
    try {
      const data = await getVisitorConversations(vid);
      setConversations(data);
      
      // Check for active resume candidate
      if (data.length > 0) {
        const latest = data[0];
        const lastAct = new Date(latest.last_activity_at).getTime();
        const now = new Date().getTime();
        const diffDays = (now - lastAct) / (1000 * 60 * 60 * 24);
        
        // If updated within 7 days and is ACTIVE
        if (latest.status === 'ACTIVE' && diffDays <= 7) {
          setResumePrompt(latest);
        }
      }
    } catch (err) {
      console.error('Failed to fetch conversations:', err);
    }
  };

  // 3. Scroll to Bottom on message updates
  useEffect(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTo({
        top: chatContainerRef.current.scrollHeight,
        behavior: 'smooth'
      });
    }
  }, [messages, sending]);

  // 4. Start New Chat Session
  const handleNewChat = async () => {
    if (!visitorId) return;
    setResumePrompt(null);
    setLoadingHistory(true);
    try {
      const newSession = await createVisitorConversation(visitorId);
      setActiveSessionId(newSession.id);
      setMessages([
        {
          role: 'model',
          message: `Welcome! I am the AI Student Assistant for ${tenant.name}. How can I help you today?`,
          created_at: new Date()
        }
      ]);
      await fetchConversations(visitorId);
    } catch (err) {
      console.error('Failed to create new conversation:', err);
    } finally {
      setLoadingHistory(false);
    }
  };

  // 5. Select & Load a past session
  const selectConversation = async (sessionId) => {
    setResumePrompt(null);
    setActiveSessionId(sessionId);
    setLoadingHistory(true);
    try {
      const history = await getChatHistory(sessionId, visitorId);
      if (history && history.length > 0) {
        setMessages(history);
      } else {
        setMessages([
          {
            role: 'model',
            message: `Hi there! Resume your discussion with the ${tenant.name} AI Assistant here.`,
            created_at: new Date()
          }
        ]);
      }
    } catch (err) {
      console.error('Failed to load session history:', err);
    } finally {
      setLoadingHistory(false);
    }
  };

  // 6. Send message
  const handleSend = async (messageText) => {
    if (!messageText.trim() || sending) return;

    let currentSessionId = activeSessionId;
    setSending(true);
    setResumePrompt(null);

    // Append user message
    const userMsg = { role: 'user', message: messageText, created_at: new Date() };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');

    try {
      // If no active session, create one first
      if (!currentSessionId) {
        const newSession = await createVisitorConversation(visitorId);
        currentSessionId = newSession.id;
        setActiveSessionId(currentSessionId);
      }

      const response = await chatWithBot(messageText, currentSessionId, visitorId);
      const botMsg = {
        role: 'model',
        message: response.answer,
        sources: response.sources,
        created_at: new Date()
      };
      setMessages((prev) => [...prev, botMsg]);
      
      // Refresh list to pull updated titles / last activities
      fetchConversations(visitorId);
    } catch (err) {
      const errMsg = {
        role: 'model',
        message: "I encountered a connection error. Please try sending your query again.",
        created_at: new Date()
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setSending(false);
    }
  };

  // 7. Handle Admin Login submit
  const handleLoginSubmit = async (e) => {
    e.preventDefault();
    setLoginLoading(true);
    setLoginError('');
    try {
      const data = await login(username, password);
      localStorage.setItem('token', data.access_token);
      setToken(data.access_token);
    } catch (err) {
      setLoginError('Invalid college credentials');
    } finally {
      setLoginLoading(false);
    }
  };

  // Text Formatter for bullets and bold text
  const renderMessageContent = (text, isUser = false) => {
    if (!text) return null;
    const lines = text.split('\n');
    return lines.map((line, idx) => {
      let cleanLine = line.trim();
      if (!cleanLine) return <div key={idx} className="h-2" />;

      const isBullet = cleanLine.startsWith('*') || cleanLine.startsWith('-');
      if (isBullet) cleanLine = cleanLine.replace(/^[\*\-]\s+/, '');

      const parts = cleanLine.split('**');
      const processed = parts.map((part, pIdx) => {
        if (pIdx % 2 !== 0) {
          return (
            <strong key={pIdx} className={`font-bold ${isUser ? 'text-white underline decoration-white/30' : 'text-slate-900 font-extrabold'}`}>
              {part}
            </strong>
          );
        }
        return part;
      });

      if (isBullet) {
        return (
          <div key={idx} className="flex items-start gap-2 ml-4 my-1.5 animate-in fade-in duration-200">
            <span className={`w-1.5 h-1.5 rounded-full shrink-0 mt-1.5 ${isUser ? 'bg-white/75' : 'bg-indigo-500'}`}></span>
            <span className={`${isUser ? 'text-white/95' : 'text-slate-700'} text-sm leading-relaxed`}>{processed}</span>
          </div>
        );
      }

      return (
        <p key={idx} className={`text-sm leading-relaxed mb-2 last:mb-0 ${isUser ? 'text-white' : 'text-slate-700'}`}>
          {processed}
        </p>
      );
    });
  };

  // Specialized Interactive Bubbles
  const renderMessageBubbleContent = (msg) => {
    const text = msg.message;
    
    if (msg.role === 'user') {
      return renderMessageContent(text, true);
    }
    
    // Interactive Form collections
    if (text.includes("Would you like our admissions team to contact you?")) {
      return (
        <div className="space-y-3">
          {renderMessageContent(text, false)}
          <div className="flex flex-wrap gap-2 pt-1">
            <button
              onClick={() => handleSend("Yes, please")}
              disabled={sending}
              className="px-4 py-2 bg-[#E76F51] text-white rounded-xl text-xs font-bold hover:bg-[#E76F51]/90 hover:-translate-y-0.5 active:scale-95 transition-all cursor-pointer"
            >
              Yes, please
            </button>
            <button
              onClick={() => handleSend("No, thanks")}
              disabled={sending}
              className="px-4 py-2 bg-gray-100 text-gray-700 rounded-xl text-xs font-bold hover:bg-gray-200 hover:-translate-y-0.5 active:scale-95 transition-all cursor-pointer"
            >
              No, thanks
            </button>
          </div>
        </div>
      );
    }
    
    const inputPrompts = [
      { trigger: "Please enter your full name:", placeholder: "e.g. John Doe", name: "nameVal", type: "text" },
      { trigger: "Please enter your email address:", placeholder: "e.g. john@example.com", name: "emailVal", type: "email" },
      { trigger: "Please enter your mobile/phone number:", placeholder: "e.g. 9876543210", name: "phoneVal", type: "tel" },
      { trigger: "What course or program are you interested in?", placeholder: "e.g. B.E. Computer Science", name: "courseVal", type: "text" }
    ];

    for (const prompt of inputPrompts) {
      if (text.includes(prompt.trigger)) {
        return (
          <div className="space-y-3">
            {renderMessageContent(text, false)}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const val = e.target.elements[prompt.name].value.trim();
                if (val) {
                  handleSend(val);
                  e.target.reset();
                }
              }}
              className="flex gap-2 pt-1"
            >
              <input
                name={prompt.name}
                type={prompt.type}
                required
                placeholder={prompt.placeholder}
                className="bg-[#FAF7F2] border border-[#F2E4C5] rounded-xl px-3 py-2 text-xs focus:border-[#E76F51] focus:outline-none transition-all flex-1 text-gray-900 font-semibold"
              />
              <button
                type="submit"
                disabled={sending}
                className="px-3.5 py-2 bg-[#E76F51] text-white rounded-xl text-xs font-bold hover:bg-[#E76F51]/95 transition-all cursor-pointer active:scale-95"
              >
                Submit
              </button>
            </form>
          </div>
        );
      }
    }
    
    return renderMessageContent(text, false);
  };

  return (
    <div className="h-screen bg-slate-50 flex overflow-hidden">
      {/* 1. Chat History Sidebar */}
      <div className={`bg-white flex flex-col shrink-0 transition-all duration-300 relative ${
        sidebarCollapsed 
          ? 'w-20 h-[calc(100vh-2rem)] my-4 mx-4 rounded-3xl border border-gray-200/60 shadow-md' 
          : 'w-80 h-full border-r border-gray-200 shadow-sm'
      }`}>
        
        {/* Toggle Button */}
        <button 
          onClick={() => setSidebarCollapsed(!sidebarCollapsed)} 
          className="absolute -right-3 top-6 w-6 h-6 rounded-full bg-white border border-gray-200 flex items-center justify-center shadow-sm text-gray-500 hover:text-gray-700 hover:shadow-md transition-all cursor-pointer z-50"
          title={sidebarCollapsed ? "Expand Sidebar" : "Collapse Sidebar"}
        >
          {sidebarCollapsed ? <ChevronRight className="h-3.5 w-3.5" /> : <ChevronLeft className="h-3.5 w-3.5" />}
        </button>

        {/* Header */}
        <div className="p-4 border-b border-gray-100 flex justify-center">
          <div className="flex items-center gap-2.5 w-full justify-start overflow-hidden">
            <div className="p-2 rounded-xl bg-indigo-500 text-white shadow-sm shrink-0">
              <Building2 className="h-5 w-5" />
            </div>
            {!sidebarCollapsed && (
              <div className="transition-all duration-300 opacity-100 whitespace-nowrap">
                <h2 className="font-extrabold text-gray-900 leading-tight text-sm truncate max-w-[120px]">{tenant.name}</h2>
                <span className="text-[10px] text-gray-400 font-bold uppercase tracking-wider">AI Assistant</span>
              </div>
            )}
          </div>
        </div>

        {/* New Conversation Button */}
        <div className="p-3 border-b border-gray-50 bg-gray-50/50">
          <button
            onClick={handleNewChat}
            title={sidebarCollapsed ? "New Conversation" : undefined}
            className={`w-full bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl py-3 font-bold text-xs flex items-center justify-center shadow-sm transition-all hover:-translate-y-0.5 active:scale-95 cursor-pointer ${
              sidebarCollapsed ? 'px-0' : 'px-4 gap-2'
            }`}
          >
            <Plus className="h-4 w-4 shrink-0" />
            {!sidebarCollapsed && "New Conversation"}
          </button>
        </div>

        {/* Conversations Feed */}
        <div className="flex-1 overflow-y-auto p-2.5 space-y-1">
          {!sidebarCollapsed && <span className="px-3 text-[10px] font-extrabold text-gray-400 uppercase tracking-wider block mb-2">History</span>}
          
          {conversations.length === 0 ? (
            !sidebarCollapsed && (
              <div className="p-8 text-center text-gray-400 text-xs">
                No previous chats found. Get started above!
              </div>
            )
          ) : (
            conversations.map((c) => (
              <button
                key={c.id}
                onClick={() => selectConversation(c.id)}
                title={sidebarCollapsed ? (c.title || 'Untitled Conversation') : undefined}
                className={`w-full p-3 rounded-xl transition-all duration-200 flex items-center border ${
                  sidebarCollapsed ? 'justify-center' : 'text-left gap-3'
                } ${
                  activeSessionId === c.id 
                    ? 'bg-indigo-50/70 border-indigo-100 text-indigo-900 font-bold' 
                    : 'bg-transparent border-transparent text-gray-500 hover:bg-gray-50 hover:text-gray-900'
                }`}
              >
                <MessageSquare className={`h-4 w-4 shrink-0 ${activeSessionId === c.id ? 'text-indigo-600' : 'text-gray-400'}`} />
                {!sidebarCollapsed && (
                  <>
                    <div className="flex-1 min-w-0">
                      <div className="text-xs truncate font-semibold">
                        {c.title || 'Untitled Conversation'}
                      </div>
                      <span className="text-[9px] text-gray-400 block mt-0.5 font-medium">
                        {new Date(c.last_activity_at).toLocaleDateString()}
                      </span>
                    </div>
                    <ChevronRight className="h-3 w-3 shrink-0 text-gray-300" />
                  </>
                )}
              </button>
            ))
          )}
        </div>

        {/* Sidebar Footer / Toggle Admin */}
        <div className="p-3 border-t border-gray-100 bg-gray-50/30">
          <button
            onClick={() => setViewMode(viewMode === 'chat' ? 'login' : 'chat')}
            title={sidebarCollapsed ? (viewMode === 'chat' ? 'Staff Portal Login' : 'Return to Chatbot') : undefined}
            className={`w-full flex items-center justify-center p-2.5 rounded-xl border border-gray-200 bg-white hover:bg-gray-50 transition-all font-semibold text-xs text-gray-600 shadow-sm ${
              sidebarCollapsed ? 'px-0' : 'gap-2'
            }`}
          >
            {viewMode === 'chat' ? (
              <>
                <LogIn className="h-4 w-4 text-indigo-500 shrink-0" />
                {!sidebarCollapsed && "Staff Portal Login"}
              </>
            ) : (
              <>
                <MessageCircle className="h-4 w-4 text-indigo-500 shrink-0" />
                {!sidebarCollapsed && "Return to Chatbot"}
              </>
            )}
          </button>
        </div>
      </div>

      {/* 2. Main Area (either Chat or Login form) */}
      <div className="flex-1 flex flex-col h-full overflow-hidden">
        {viewMode === 'chat' ? (
          /* PUBLIC CHAT INTERFACE */
          <div className="flex-1 flex flex-col h-full bg-[#FAF7F2]/10">
            {/* Header */}
            <div className="bg-white border-b border-gray-200 px-8 py-4 flex items-center justify-between shrink-0">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-indigo-500/10 text-indigo-600 rounded-xl flex items-center justify-center border border-indigo-500/20 shadow-sm">
                  <Sparkles className="h-5 w-5" />
                </div>
                <div>
                  <h4 className="font-extrabold text-gray-900 text-sm">Admissions AI Assistant</h4>
                  <div className="flex items-center gap-1.5 mt-0.5">
                    <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                    <span className="text-[9px] font-bold text-emerald-600 uppercase tracking-wider">Online</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Resume Banner Prompt */}
            {resumePrompt && (
              <div className="mx-6 mt-4 p-4 bg-indigo-50 border border-indigo-100 rounded-2xl flex items-center justify-between gap-4 animate-in fade-in slide-in-from-top-4 duration-300">
                <div className="flex items-center gap-3">
                  <div className="p-2 rounded-lg bg-indigo-100 text-indigo-600">
                    <MessageSquare className="h-4 w-4" />
                  </div>
                  <div>
                    <h5 className="font-bold text-indigo-900 text-xs">Welcome back!</h5>
                    <p className="text-[10px] text-indigo-600 font-medium mt-0.5">
                      Would you like to resume your previous conversation "{resumePrompt.title || 'Untitled Conversation'}"?
                    </p>
                  </div>
                </div>
                <div className="flex gap-2">
                  <button
                    onClick={() => selectConversation(resumePrompt.id)}
                    className="px-3.5 py-1.5 bg-indigo-600 text-white font-bold rounded-lg text-xs hover:bg-indigo-700 active:scale-95 transition-all cursor-pointer"
                  >
                    Resume
                  </button>
                  <button
                    onClick={handleNewChat}
                    className="px-3.5 py-1.5 bg-white border border-gray-200 text-gray-600 font-bold rounded-lg text-xs hover:bg-gray-50 active:scale-95 transition-all cursor-pointer"
                  >
                    Start New
                  </button>
                </div>
              </div>
            )}

            {/* Feed area */}
            <div ref={chatContainerRef} className="flex-1 overflow-y-auto p-6 space-y-4 flex flex-col bg-slate-50/40">
              {loadingHistory ? (
                <div className="flex-1 flex flex-col items-center justify-center text-center p-8 gap-2">
                  <Loader2 className="w-8 h-8 text-indigo-600 animate-spin" />
                  <span className="text-xs font-semibold text-gray-500">Loading conversation history...</span>
                </div>
              ) : messages.length === 0 ? (
                /* Empty state */
                <div className="flex-1 flex flex-col items-center justify-center text-center p-8 max-w-lg mx-auto space-y-6 my-auto">
                  <div className="w-14 h-14 bg-indigo-500/10 text-indigo-600 rounded-2xl flex items-center justify-center border border-indigo-500/20 shadow-sm text-2xl">
                    🤖
                  </div>
                  <div className="space-y-1.5">
                    <h3 className="font-extrabold text-xl text-gray-900 tracking-tight">How can I assist you with admissions?</h3>
                    <p className="text-[11px] text-gray-400 font-semibold leading-relaxed">
                      I can help with course details, merits, hostel costs, placement figures, and key deadlines. Click a prompt or ask your own question below:
                    </p>
                  </div>
                  <div className="grid grid-cols-2 gap-2.5 w-full pt-2">
                    {[
                      { label: '🎓 Course Details', q: 'What B.E. courses are offered and eligibility criteria?' },
                      { label: '💰 Scholarship Merits', q: 'Are there merit scholarships?' },
                      { label: '🏠 Hostels', q: 'Tell me about hostel rooms and mess details.' },
                      { label: '📈 Placement Record', q: 'What is the placement percentage and recruiters?' }
                    ].map((item, idx) => (
                      <button
                        key={idx}
                        onClick={() => handleSend(item.q)}
                        disabled={sending}
                        className="p-3.5 text-left bg-white border border-gray-200/80 hover:border-indigo-500 hover:bg-indigo-50/10 rounded-xl text-xs font-bold text-gray-700 transition-all cursor-pointer shadow-sm active:scale-95 disabled:opacity-50"
                      >
                        {item.label}
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                /* Messages list */
                messages.map((msg, idx) => (
                  <div
                    key={idx}
                    className={`flex gap-3 max-w-[85%] ${
                      msg.role === 'user' ? 'ml-auto flex-row-reverse' : 'mr-auto'
                    }`}
                  >
                    {msg.role !== 'user' && (
                      <div className="w-8 h-8 rounded-lg bg-indigo-500/10 text-indigo-600 border border-indigo-500/20 flex items-center justify-center shrink-0 text-xs font-bold shadow-sm">
                        🤖
                      </div>
                    )}
                    <div className="space-y-2">
                      <div
                        className={`p-4 rounded-2xl text-sm leading-relaxed ${
                          msg.role === 'user'
                            ? 'bg-indigo-600 text-white rounded-tr-none shadow-sm'
                            : 'bg-white text-[#2D3436] border border-gray-100 rounded-tl-none shadow-sm'
                        }`}
                      >
                        {renderMessageBubbleContent(msg)}
                      </div>

                      {/* Source Citations */}
                      {msg.sources && msg.sources.length > 0 && (
                        <div className="space-y-1.5 mt-1 px-1">
                          <span className="text-[9px] font-extrabold text-gray-400 uppercase tracking-wider block">Sources Cited:</span>
                          <div className="flex flex-wrap gap-1.5">
                            {msg.sources.map((src, sIdx) => (
                              <div
                                key={sIdx}
                                className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-xl bg-white border border-gray-200 text-[10px] font-semibold text-gray-700 hover:bg-slate-50 transition-all shadow-sm"
                                title={`Derived from ${src.document}`}
                              >
                                <FileText className="w-3 h-3 text-indigo-500" />
                                <span className="truncate max-w-[120px]">{src.document}</span>
                                {src.page && (
                                  <span className="bg-slate-100 text-gray-500 border border-gray-200/50 px-1 rounded text-[8px] font-bold">
                                    Pg. {src.page}
                                  </span>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                ))
              )}

              {sending && (
                <div className="flex gap-3 mr-auto max-w-[80%] items-center">
                  <div className="w-8 h-8 rounded-lg bg-indigo-500/10 text-indigo-600 border border-indigo-500/20 flex items-center justify-center shrink-0 text-xs font-bold">
                    🤖
                  </div>
                  <div className="p-4 rounded-2xl bg-white border border-gray-100 rounded-tl-none shadow-sm flex items-center gap-1.5">
                    <span className="w-2 h-2 bg-indigo-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></span>
                    <span className="w-2 h-2 bg-indigo-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></span>
                    <span className="w-2 h-2 bg-indigo-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></span>
                  </div>
                </div>
              )}
            </div>

            {/* Input field */}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleSend(input);
              }}
              className="p-4 border-t border-gray-200 bg-white flex gap-3 shrink-0"
            >
              <input
                type="text"
                placeholder="Type your admissions question here..."
                value={input}
                onChange={(e) => setInput(e.target.value)}
                disabled={sending}
                className="flex-1 rounded-xl border border-gray-200 px-4 py-3 text-sm focus:border-indigo-500 focus:outline-none transition-all disabled:opacity-50 text-gray-900 font-semibold"
              />
              <button
                type="submit"
                disabled={!input.trim() || sending}
                className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold px-6 py-3 rounded-xl text-sm transition-all shadow-sm active:scale-95 disabled:opacity-50 flex items-center gap-1 cursor-pointer"
              >
                Send
              </button>
            </form>
          </div>
        ) : (
          /* COLLEGE ADMIN PORTAL LOGIN FORM */
          <div className="flex-1 flex items-center justify-center px-4 bg-slate-50/50">
            <div className="w-full max-w-md">
              <div className="text-center mb-10">
                <div className="bg-white p-3 rounded-2xl shadow-sm border border-gray-100 inline-block mb-4">
                  <Building2 className="h-10 w-10 text-indigo-600" />
                </div>
                <h2 className="text-3xl font-extrabold text-gray-900">{tenant.name}</h2>
                <p className="text-gray-500 mt-2 font-medium">College Administrator Portal</p>
              </div>

              <div className="bg-white rounded-3xl shadow-xl shadow-slate-200/50 p-8 border border-gray-100">
                {loginError && (
                  <div className="mb-6 p-4 bg-red-50 text-red-600 text-sm rounded-xl border border-red-100 flex items-center gap-3">
                    <div className="bg-red-100 p-1 rounded-full">
                      <AlertCircle className="h-3.5 w-3.5" />
                    </div>
                    {loginError}
                  </div>
                )}

                <form onSubmit={handleLoginSubmit} className="space-y-5">
                  <div>
                    <label className="block text-sm font-bold text-gray-700 mb-2 ml-1">Username</label>
                    <div className="relative">
                      <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-gray-400">
                        <User className="h-5 w-5" />
                      </div>
                      <input
                        type="text"
                        required
                        placeholder="admin@college.edu"
                        className="w-full bg-gray-50 border border-gray-200 rounded-2xl pl-12 pr-4 py-3.5 text-gray-900 focus:bg-white focus:border-indigo-600 focus:outline-none focus:ring-4 focus:ring-indigo-100 transition-all"
                        value={username}
                        onChange={(e) => setUsername(e.target.value)}
                      />
                    </div>
                  </div>

                  <div>
                    <label className="block text-sm font-bold text-gray-700 mb-2 ml-1">Password</label>
                    <div className="relative">
                      <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-gray-400">
                        <Lock className="h-5 w-5" />
                      </div>
                      <input
                        type="password"
                        required
                        placeholder="••••••••"
                        className="w-full bg-gray-50 border border-gray-200 rounded-2xl pl-12 pr-4 py-3.5 text-gray-900 focus:bg-white focus:border-indigo-600 focus:outline-none focus:ring-4 focus:ring-indigo-100 transition-all"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                      />
                    </div>
                  </div>

                  <button
                    type="submit"
                    disabled={loginLoading}
                    className="w-full bg-indigo-600 text-white rounded-2xl py-4 font-bold text-lg hover:bg-indigo-700 focus:ring-4 focus:ring-indigo-200 transition-all transform active:scale-[0.98] disabled:opacity-70 shadow-lg shadow-indigo-200"
                  >
                    {loginLoading ? (
                      <div className="flex items-center justify-center gap-2">
                        <div className="w-5 h-5 border-t-2 border-white rounded-full animate-spin"></div>
                        Verifying...
                      </div>
                    ) : 'Sign In'}
                  </button>
                </form>
              </div>

              <p className="text-center mt-8 text-sm text-gray-400">
                Powered by <span className="font-bold text-gray-600">College AI</span>
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
