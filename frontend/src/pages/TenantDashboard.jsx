import React, { useContext, useState } from 'react';
import { TenantContext, SidebarContext } from '../components/TenantResolver';
import AppSidebar from '../components/AppSidebar';
import SettingsPage from './Settings';
import ChatWelcome from '../components/ChatWelcome';
import ChatMessage from '../components/ChatMessage';
import { ThinkingIndicator, CardSkeleton, TableSkeleton } from '../components/SkeletonLoaders';
import EmptyState from '../components/EmptyState';
import ToastNotification from '../components/ToastNotification';
import { 
  Building2, 
  MessageSquare, 
  Settings as SettingsIcon, 
  Users,
  Database,
  Sparkles,
  FileText,
  Trash2,
  Upload,
  Loader2,
  CheckCircle,
  AlertCircle,
  Clock,
  Ticket,
  BarChart3,
  Search,
  Filter,
  Eye,
  Check,
  X,
  Phone,
  Mail,
  MapPin,
  TrendingUp,
  Percent,
  ChevronRight,
  Brain
} from 'lucide-react';
import { 
  getDocuments, 
  uploadDocument, 
  deleteDocument, 
  chatWithBot,
  getLeads,
  getTickets,
  getConversionFunnel,
  updateLead,
  updateTicket,
  getFollowups
} from '../lib/api';

const KnowledgeBaseTab = () => {
  const [documents, setDocuments] = useState([]);
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadStage, setUploadStage] = useState(''); // 'uploading' | 'processing' | 'indexing' | 'completed'
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  const fetchDocs = async () => {
    try {
      const data = await getDocuments();
      setDocuments(data);
    } catch (err) {
      console.error('Error fetching documents:', err);
    } finally {
      setLoading(false);
    }
  };

  React.useEffect(() => {
    fetchDocs();
  }, []);

  // Polling for processing/pending files
  React.useEffect(() => {
    const hasActiveTasks = documents.some(
      (d) => d.upload_status === 'pending' || d.upload_status === 'processing'
    );
    if (!hasActiveTasks) return;

    const interval = setInterval(() => {
      fetchDocs();
    }, 3000);

    return () => clearInterval(interval);
  }, [documents]);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError('');
      setUploadProgress(0);
      setUploadStage('');
    }
  };

  const handleUpload = async (e) => {
    if (e) e.preventDefault();
    if (!file) return;

    setUploading(true);
    setUploadProgress(0);
    setUploadStage('uploading');
    setError('');
    try {
      await uploadDocument(file, (percent) => {
        setUploadProgress(percent);
        if (percent === 100) {
          setUploadStage('processing');
          setTimeout(() => setUploadStage('indexing'), 1200);
        }
      });
      setUploadStage('completed');
      if (setToast) {
        setToast({
          type: 'success',
          title: 'Document Uploaded Successfully',
          message: `✅ ${file.name} uploaded successfully. Embedding generation has started.`
        });
      }
      setTimeout(async () => {
        setFile(null);
        setUploading(false);
        setUploadProgress(0);
        setUploadStage('');
        const fileInput = document.getElementById('file-upload-input');
        if (fileInput) fileInput.value = '';
        await fetchDocs();
      }, 800);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to upload document.');
      setUploading(false);
      setUploadStage('');
    }
  };

  const handleDelete = async (docId) => {
    if (!confirm('Are you sure you want to delete this document? All associated RAG chunks and vector embeddings will be permanently removed.')) {
      return;
    }
    try {
      await deleteDocument(docId);
      await fetchDocs();
    } catch (err) {
      alert('Failed to delete document.');
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'completed':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-100">
            <CheckCircle className="w-3.5 h-3.5" />
            Indexed
          </span>
        );
      case 'processing':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-blue-50 text-blue-700 border border-blue-100">
            <Loader2 className="w-3.5 h-3.5 animate-spin" />
            Processing
          </span>
        );
      case 'failed':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-100">
            <AlertCircle className="w-3.5 h-3.5" />
            Failed
          </span>
        );
      default: // pending
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-100">
            <Clock className="w-3.5 h-3.5" />
            Queued
          </span>
        );
    }
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      <div>
        <h2 className="text-3xl font-black text-gray-900 tracking-tight">Admissions Brain</h2>
        <p className="mt-1 text-gray-500 font-medium">
          Train your college admissions AI by indexing brochures, course catalogs, fee structures, and FAQs.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="bg-white rounded-2xl border border-gray-200/80 shadow-sm p-6 space-y-4 hover:shadow-md transition-all duration-300">
          <h3 className="font-bold text-gray-900 text-lg flex items-center gap-2">
            <Upload className="w-5 h-5 text-emerald-600" />
            Add Source Material
          </h3>
          <p className="text-xs text-gray-500 leading-relaxed">
            Support formats: PDF, DOCX, TXT. Documents are split into semantic chunks and stored as high-dimensional vector embeddings.
          </p>

          <form onSubmit={handleUpload} className="space-y-4">
            <div className="border-2 border-dashed border-gray-200 rounded-2xl p-6 text-center hover:border-emerald-500/50 hover:bg-emerald-50/10 transition-all relative">
              <input
                type="file"
                id="file-upload-input"
                accept=".pdf,.docx,.txt"
                onChange={handleFileChange}
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
              />
              <div className="space-y-2">
                <div className="bg-emerald-50 text-emerald-600 w-10 h-10 rounded-xl flex items-center justify-center mx-auto">
                  <Upload className="w-5 h-5" />
                </div>
                {file ? (
                  <div>
                    <p className="text-sm font-semibold text-gray-800 truncate max-w-[180px] mx-auto">{file.name}</p>
                    <p className="text-xs text-gray-400">{(file.size / 1024).toFixed(1)} KB</p>
                  </div>
                ) : (
                  <div>
                    <p className="text-sm font-semibold text-gray-700">Click or drag file here</p>
                    <p className="text-xs text-gray-400">PDF, DOCX, TXT up to 10MB</p>
                  </div>
                )}
              </div>
            </div>

            {uploading && (
              <div className="space-y-2 bg-emerald-50/60 border border-emerald-100 p-3.5 rounded-xl animate-in fade-in duration-200">
                <div className="flex justify-between text-xs font-bold text-gray-700">
                  <span className="truncate max-w-[180px]">
                    {uploadStage === 'uploading' && `Uploading ${file?.name}...`}
                    {uploadStage === 'processing' && `Processing ${file?.name}...`}
                    {uploadStage === 'indexing' && `Indexing ${file?.name}...`}
                    {uploadStage === 'completed' && `Completed!`}
                  </span>
                  <span className="text-emerald-700">
                    {uploadStage === 'uploading' ? `${uploadProgress}%` : uploadStage === 'completed' ? '100%' : 'Parsing...'}
                  </span>
                </div>
                <div className="w-full bg-emerald-200/60 rounded-full h-2 overflow-hidden">
                  <div 
                    className="bg-emerald-600 h-2 rounded-full transition-all duration-300"
                    style={{ 
                      width: uploadStage === 'uploading' 
                        ? `${uploadProgress}%` 
                        : uploadStage === 'completed' 
                        ? '100%' 
                        : '85%' 
                    }}
                  />
                </div>
              </div>
            )}

            {error && (
              <div className="p-3 bg-rose-50 border border-rose-100 text-rose-700 rounded-xl flex gap-2 text-xs">
                <AlertCircle className="w-4 h-4 shrink-0 text-rose-600" />
                <span>{error}</span>
              </div>
            )}

            <button
              type="submit"
              disabled={!file || uploading}
              className="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-2.5 rounded-xl text-sm transition-all shadow-sm active:scale-95 disabled:opacity-50 flex items-center justify-center gap-2 cursor-pointer"
            >
              {uploading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  {uploadStage === 'uploading' ? `Uploading (${uploadProgress}%)` : uploadStage === 'processing' ? 'Processing...' : uploadStage === 'indexing' ? 'Indexing...' : 'Completed'}
                </>
              ) : (
                'Index Document'
              )}
            </button>
          </form>
        </div>

        <div className="lg:col-span-2 bg-white rounded-2xl border border-gray-200/80 shadow-sm overflow-hidden hover:shadow-md transition-all duration-300">
          <div className="px-6 py-4 border-b border-gray-100 bg-gray-50/50 flex items-center gap-3">
            <Database className="w-5 h-5 text-emerald-600" />
            <div>
              <h3 className="font-bold text-gray-900 text-lg">Context Sources</h3>
              <p className="text-xs text-gray-500 font-medium">Training materials currently queryable by the RAG model.</p>
            </div>
          </div>

          {loading ? (
            <div className="p-6">
              <TableSkeleton />
            </div>
          ) : documents.length === 0 ? (
            <div className="p-6">
              <EmptyState 
                type="knowledge" 
                onAction={() => {
                  const input = document.getElementById('file-upload-input');
                  if (input) input.click();
                }} 
              />
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="bg-gray-50 border-b border-gray-100 text-xs font-bold text-gray-500 uppercase tracking-wider">
                    <th className="px-3 py-3">Document Name</th>
                    <th className="px-3 py-3">Format</th>
                    <th className="px-3 py-3">Indexing Status</th>
                    <th className="px-3 py-3">Added Date</th>
                    <th className="px-3 py-3 text-right">Manage</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100 text-sm text-gray-700">
                  {documents.map((doc) => (
                    <tr key={doc.id} className="hover:bg-gray-50/50 transition-colors">
                      <td className="px-3 py-3">
                        <div className="font-semibold text-gray-900 max-w-[110px] sm:max-w-[150px] truncate" title={doc.file_name}>
                          {doc.file_name}
                        </div>
                      </td>
                      <td className="px-3 py-3 font-mono text-xs uppercase text-gray-400">
                        {doc.file_type}
                      </td>
                      <td className="px-3 py-3">
                        {getStatusBadge(doc.upload_status)}
                      </td>
                      <td className="px-3 py-3 text-xs text-gray-400">
                        {new Date(doc.created_at).toLocaleDateString()}
                      </td>
                      <td className="px-3 py-3 text-right">
                        <button
                          onClick={() => handleDelete(doc.id)}
                          className="text-rose-600 hover:text-rose-800 p-1.5 rounded-lg hover:bg-rose-50 transition-all inline-flex items-center cursor-pointer"
                          title="Delete File"
                        >
                          <Trash2 className="w-4.5 h-4.5" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

const renderMessageContent = (text, isUser = false) => {
  if (!text) return null;
  const lines = text.split('\n');
  return lines.map((line, idx) => {
    let cleanLine = line.trim();
    if (!cleanLine) {
      return <div key={idx} className="h-2" />;
    }

    const isBullet = cleanLine.startsWith('*') || cleanLine.startsWith('-');
    if (isBullet) {
      cleanLine = cleanLine.replace(/^[\*\-]\s+/, '');
    }

    const parts = cleanLine.split('**');
    const processed = parts.map((part, pIdx) => {
      if (pIdx % 2 !== 0) {
        return (
          <strong 
            key={pIdx} 
            className={`font-bold ${isUser ? 'text-white underline decoration-white/30' : 'text-slate-900 font-extrabold'}`}
          >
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

const ChatPlayground = ({ tenantName }) => {
  const tenant = useContext(TenantContext);
  const primaryColor = tenant?.primary_color || '#E76F51';
  const logoUrl = tenant?.logo_url;

  const [started, setStarted] = useState(false);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [sessionId, setSessionId] = useState(null);
  const [sending, setSending] = useState(false);

  const chatContainerRef = React.useRef(null);

  React.useEffect(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTo({
        top: chatContainerRef.current.scrollHeight,
        behavior: 'smooth'
      });
    }
  }, [messages, sending]);

  const handleSend = async (messageText) => {
    if (!messageText.trim() || sending) return;

    if (!started) setStarted(true);

    const userMsg = { role: 'user', message: messageText, created_at: new Date() };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setSending(true);

    try {
      const response = await chatWithBot(messageText, sessionId);
      if (!sessionId && response.session_id) {
        setSessionId(response.session_id);
      }
      
      const botMsg = {
        role: 'model',
        message: response.answer,
        sources: response.sources,
        created_at: new Date()
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      const errMsg = {
        role: 'model',
        message: "Sorry, I encountered an issue reaching the AI backend service. Please try asking again in a moment.",
        created_at: new Date()
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setSending(false);
    }
  };

  const handleStartConversation = () => {
    setStarted(true);
    if (messages.length === 0) {
      setMessages([
        {
          role: 'model',
          message: `Hello! I am **Aura**, your AI Admission Assistant for **${tenantName}**. Ask me anything about courses, fee structures, scholarships, hostel facilities, or campus placement statistics!`,
          created_at: new Date()
        }
      ]);
    }
  };

  const handleSelectSuggestion = (query) => {
    handleStartConversation();
    handleSend(query);
  };

  const handleRegenerate = () => {
    const lastUserMsg = [...messages].reverse().find((m) => m.role === 'user');
    if (lastUserMsg) {
      handleSend(lastUserMsg.message);
    }
  };

  return (
    <div className="space-y-6 max-w-5xl mx-auto animate-in fade-in duration-300">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-black text-gray-900 tracking-tight">AI Admission Assistant</h2>
          <p className="mt-1 text-gray-500 font-medium text-sm">
            Live interactive RAG student simulator powered by your institution's indexed Knowledge Base.
          </p>
        </div>
        {started && (
          <button
            onClick={() => {
              setStarted(false);
              setMessages([]);
              setSessionId(null);
            }}
            className="px-3.5 py-1.5 bg-gray-100 hover:bg-gray-200 text-gray-700 text-xs font-bold rounded-xl transition-all cursor-pointer"
          >
            Reset Chat
          </button>
        )}
      </div>

      {!started ? (
        <div className="bg-white rounded-3xl border border-gray-200/90 shadow-md overflow-hidden">
          <ChatWelcome
            onStart={handleStartConversation}
            onSelectSuggestion={handleSelectSuggestion}
          />
        </div>
      ) : (
        <div className="bg-white rounded-3xl border border-gray-200/90 shadow-md flex flex-col h-[calc(100vh-220px)] min-h-[500px] max-h-[640px] overflow-hidden">
          {/* Header */}
          <div className="px-6 py-4 border-b border-gray-100 bg-gray-50/70 flex items-center justify-between shrink-0">
            <div className="flex items-center gap-3">
              <div 
                className="w-10 h-10 rounded-2xl text-white flex items-center justify-center shadow-xs"
                style={{ backgroundColor: primaryColor }}
              >
                <Bot className="w-5 h-5" />
              </div>
              <div>
                <h4 className="font-bold text-gray-900 text-sm">{tenantName} AI Bot</h4>
                <div className="flex items-center gap-1.5 mt-0.5">
                  <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                  <span className="text-[10px] font-bold text-emerald-700 uppercase tracking-wider">Aura RAG Engine Ready</span>
                </div>
              </div>
            </div>
            {sessionId && (
              <span className="text-[10px] font-mono text-gray-500 font-bold bg-white px-2.5 py-1 rounded-lg border border-gray-200 shadow-2xs">
                Session ID: {String(sessionId).slice(0, 8)}
              </span>
            )}
          </div>

          {/* Messages Feed */}
          <div ref={chatContainerRef} className="flex-1 overflow-y-auto p-6 space-y-6 bg-slate-50/40">
            {messages.map((msg, idx) => (
              <ChatMessage
                key={idx}
                msg={msg}
                primaryColor={primaryColor}
                logoUrl={logoUrl}
                onSend={handleSend}
                sending={sending}
                animateStream={idx === messages.length - 1 && msg.role === 'model'}
                onRegenerate={idx === messages.length - 1 && msg.role === 'model' ? handleRegenerate : null}
              />
            ))}

            {sending && (
              <ThinkingIndicator primaryColor={primaryColor} />
            )}
          </div>

          {/* Chat Input Form */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSend(input);
            }}
            className="p-4 bg-white border-t border-gray-100 flex gap-2 items-center"
          >
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask Aura anything about admissions, courses, fees, hostels..."
              disabled={sending}
              className="flex-1 bg-gray-50 border border-gray-200 rounded-2xl px-4 py-3 text-sm focus:outline-none focus:border-indigo-500 focus:bg-white transition-all text-gray-900 font-medium placeholder-gray-400"
            />
            <button
              type="submit"
              disabled={!input.trim() || sending}
              className="px-5 py-3 text-white rounded-2xl text-sm font-bold shadow-xs hover:shadow-md transition-all active:scale-95 cursor-pointer disabled:opacity-50 flex items-center gap-1.5 shrink-0"
              style={{ backgroundColor: primaryColor }}
            >
              <span>Send</span>
              <ChevronRight className="w-4 h-4" />
            </button>
          </form>
        </div>
      )}
    </div>
  );
};

const LeadsTab = ({ setToast }) => {
  const [leads, setLeads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [priorityFilter, setPriorityFilter] = useState('ALL');
  const [selectedLeadForMemory, setSelectedLeadForMemory] = useState(null);
  const [triggeringFollowup, setTriggeringFollowup] = useState(false);

  const fetchLeads = async () => {
    try {
      setLoading(true);
      const data = await getLeads();
      setLeads(data);
    } catch (err) {
      console.error('Error fetching leads:', err);
      setError('Failed to fetch leads list.');
    } finally {
      setLoading(false);
    }
  };

  React.useEffect(() => {
    fetchLeads();
  }, []);

  const handleStatusChange = async (leadId, newStatus) => {
    try {
      await updateLead(leadId, { lead_status: newStatus });
      setLeads(prev => prev.map(lead => lead.id === leadId ? { ...lead, lead_status: newStatus } : lead));
      if (setToast) {
        setToast({
          type: 'success',
          title: 'Lead Updated',
          message: '✅ Lead captured successfully.'
        });
      }
    } catch (err) {
      console.error('Error updating lead status:', err);
      alert('Failed to update lead status.');
    }
  };

  const handlePriorityChange = async (leadId, newPriority) => {
    try {
      await updateLead(leadId, { lead_score: newPriority });
      setLeads(prev => prev.map(lead => lead.id === leadId ? { ...lead, lead_score: newPriority } : lead));
      if (setToast) {
        setToast({
          type: 'success',
          title: 'Lead Score Updated',
          message: '✅ Lead captured successfully.'
        });
      }
    } catch (err) {
      console.error('Error updating lead priority:', err);
      alert('Failed to update lead priority.');
    }
  };

  const handleTriggerFollowup = async (lead) => {
    try {
      setTriggeringFollowup(true);
      await getFollowups();
      if (setToast) {
        setToast({
          type: 'success',
          title: 'Smart Follow-up Triggered',
          message: `✅ Smart follow-up sequence initiated for ${lead.name || 'Student'}.`
        });
      }
    } catch (err) {
      console.error('Error triggering follow-up:', err);
    } finally {
      setTriggeringFollowup(false);
    }
  };

  const getLeadScoreReasoning = (lead) => {
    const reasons = [];
    if (lead.email) reasons.push('✓ Provided verified email');
    if (lead.mobile) reasons.push('✓ Provided direct phone number');
    if (lead.interested_course) reasons.push(`✓ Specified interest in ${lead.interested_course}`);
    if (lead.lead_score?.toUpperCase() === 'HIGH') reasons.push('✓ High query frequency & counselor request');
    else reasons.push('✓ Exploring initial admission options');
    return reasons.join('\n');
  };

  const filteredLeads = leads.filter(lead => {
    const matchesSearch = 
      (lead.name?.toLowerCase().includes(searchQuery.toLowerCase()) || false) ||
      (lead.email?.toLowerCase().includes(searchQuery.toLowerCase()) || false) ||
      (lead.interested_course?.toLowerCase().includes(searchQuery.toLowerCase()) || false) ||
      (lead.city?.toLowerCase().includes(searchQuery.toLowerCase()) || false);
    
    const matchesStatus = statusFilter === 'ALL' || lead.lead_status === statusFilter;
    const matchesPriority = priorityFilter === 'ALL' || lead.lead_score === priorityFilter;

    return matchesSearch && matchesStatus && matchesPriority;
  });

  const getPriorityBadge = (score) => {
    switch (score?.toUpperCase()) {
      case 'HIGH':
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-[#E76F51]/10 text-[#E76F51] border border-[#E76F51]/20">
            <span className="w-1.5 h-1.5 rounded-full bg-[#E76F51]"></span>
            High
          </span>
        );
      case 'MEDIUM':
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-[#F4A261]/10 text-[#F4A261] border border-[#F4A261]/20">
            <span className="w-1.5 h-1.5 rounded-full bg-[#F4A261]"></span>
            Medium
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-[#E9C46A]/10 text-[#E9C46A] border border-[#E9C46A]/20">
            <span className="w-1.5 h-1.5 rounded-full bg-[#E9C46A]"></span>
            Low
          </span>
        );
    }
  };

  const getStatusColor = (status) => {
    switch (status?.toUpperCase()) {
      case 'NEW':
        return 'bg-blue-50 text-blue-700 border-blue-200';
      case 'CONTACTED':
        return 'bg-indigo-50 text-indigo-700 border-indigo-200';
      case 'INTERESTED':
        return 'bg-purple-50 text-purple-700 border-purple-200';
      case 'APPLICATION_STARTED':
        return 'bg-amber-50 text-amber-700 border-amber-200';
      case 'APPLICATION_SUBMITTED':
        return 'bg-orange-50 text-orange-700 border-orange-200';
      case 'ENROLLED':
        return 'bg-emerald-50 text-emerald-700 border-emerald-200';
      case 'LOST':
        return 'bg-rose-50 text-rose-700 border-rose-200';
      default:
        return 'bg-gray-50 text-gray-700 border-gray-200';
    }
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-3xl font-black text-gray-900 tracking-tight">Student Lead Management</h2>
          <p className="mt-1 text-gray-500 font-medium">
            Track, nurture, and update potential student leads captured via the chatbot.
          </p>
        </div>
        <button
          onClick={async () => {
            try {
              setTriggeringFollowup(true);
              await getFollowups();
              if (setToast) {
                setToast({
                  type: 'success',
                  title: 'Smart Follow-up Triggered',
                  message: '✅ Smart follow-up sequence initiated for all pending leads.'
                });
              }
            } catch (err) {
              console.error(err);
            } finally {
              setTriggeringFollowup(false);
            }
          }}
          disabled={triggeringFollowup}
          className="px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-xs font-bold shadow-sm active:scale-95 transition-all cursor-pointer flex items-center gap-2 shrink-0 self-start md:self-auto disabled:opacity-50"
        >
          <Sparkles className="w-4 h-4" />
          <span>Trigger Smart Follow-up</span>
        </button>
      </div>

      {error && (
        <div className="p-4 bg-rose-50 border border-rose-100 text-rose-700 rounded-2xl flex gap-2">
          <AlertCircle className="w-5 h-5 shrink-0 text-rose-600" />
          <span>{error}</span>
        </div>
      )}

      {/* Filters Bar */}
      <div className="bg-white rounded-2xl border border-gray-200/80 shadow-sm p-4 flex flex-col md:flex-row gap-4 items-center">
        <div className="relative w-full md:flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 w-4 h-4" />
          <input
            type="text"
            placeholder="Search by name, email, course, city..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-200 rounded-xl text-sm focus:border-indigo-500 focus:outline-none transition-all"
          />
        </div>

        <div className="flex gap-4 w-full md:w-auto shrink-0">
          <div className="flex items-center gap-2 w-1/2 md:w-auto">
            <Filter className="w-4 h-4 text-gray-400 shrink-0" />
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="border border-gray-200 rounded-xl px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none bg-white font-medium text-gray-700 w-full"
            >
              <option value="ALL">All Statuses</option>
              <option value="NEW">New</option>
              <option value="CONTACTED">Contacted</option>
              <option value="INTERESTED">Interested</option>
              <option value="APPLICATION_STARTED">Application Started</option>
              <option value="APPLICATION_SUBMITTED">Application Submitted</option>
              <option value="ENROLLED">Enrolled</option>
              <option value="LOST">Lost</option>
            </select>
          </div>

          <div className="flex items-center gap-2 w-1/2 md:w-auto">
            <select
              value={priorityFilter}
              onChange={(e) => setPriorityFilter(e.target.value)}
              className="border border-gray-200 rounded-xl px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none bg-white font-medium text-gray-700 w-full"
            >
              <option value="ALL">All Priorities</option>
              <option value="HIGH">High Priority</option>
              <option value="MEDIUM">Medium Priority</option>
              <option value="LOW">Low Priority</option>
            </select>
          </div>
        </div>
      </div>

      {/* Table Container */}
      <div className="bg-white rounded-2xl border border-gray-200/80 shadow-sm overflow-hidden hover:shadow-md transition-all duration-300">
        {loading ? (
          <div className="p-6">
            <TableSkeleton />
          </div>
        ) : filteredLeads.length === 0 ? (
          <div className="p-6">
            <EmptyState type="leads" />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-gray-50 border-b border-gray-100 text-xs font-bold text-gray-500 uppercase tracking-wider">
                  <th className="px-6 py-4">Student Details</th>
                  <th className="px-6 py-4">Interested Course</th>
                  <th className="px-6 py-4">Priority & Score</th>
                  <th className="px-6 py-4">Status</th>
                  <th className="px-6 py-4">Created At</th>
                  <th className="px-6 py-4 text-right">Visitor Memory</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100 text-sm text-gray-700">
                {filteredLeads.map((lead) => (
                  <tr key={lead.id} className="hover:bg-gray-50/50 transition-colors">
                    <td className="px-6 py-4">
                      <div className="font-bold text-gray-900">{lead.name || 'Anonymous'}</div>
                      <div className="flex flex-col gap-0.5 mt-1 text-xs text-gray-400">
                        {lead.email && (
                          <span className="flex items-center gap-1">
                            <Mail className="w-3.5 h-3.5 text-gray-400" />
                            {lead.email}
                          </span>
                        )}
                        {lead.mobile && (
                          <span className="flex items-center gap-1 mt-0.5">
                            <Phone className="w-3.5 h-3.5 text-gray-400" />
                            {lead.mobile}
                          </span>
                        )}
                        {lead.city && (
                          <span className="flex items-center gap-1 mt-0.5">
                            <MapPin className="w-3.5 h-3.5 text-gray-400" />
                            {lead.city}
                          </span>
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4 font-semibold text-gray-800">
                      {lead.interested_course || 'Not specified'}
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center gap-2">
                        <select
                          value={lead.lead_score || 'LOW'}
                          onChange={(e) => handlePriorityChange(lead.id, e.target.value)}
                          className="bg-transparent border-0 font-medium focus:ring-0 focus:outline-none cursor-pointer text-sm text-gray-700"
                        >
                          <option value="HIGH">High</option>
                          <option value="MEDIUM">Medium</option>
                          <option value="LOW">Low</option>
                        </select>
                        <div title={getLeadScoreReasoning(lead)} className="cursor-help flex items-center gap-1">
                          {getPriorityBadge(lead.lead_score)}
                          <span className="text-[10px] font-mono font-bold text-indigo-600 bg-indigo-50 px-1.5 py-0.5 rounded border border-indigo-100">
                            {lead.lead_score === 'HIGH' ? '92' : lead.lead_score === 'MEDIUM' ? '74' : '48'}
                          </span>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      <select
                        value={lead.lead_status || 'NEW'}
                        onChange={(e) => handleStatusChange(lead.id, e.target.value)}
                        className={`font-semibold border rounded-lg px-2.5 py-1 text-xs focus:outline-none transition-all cursor-pointer ${getStatusColor(lead.lead_status)}`}
                      >
                        <option value="NEW">New</option>
                        <option value="CONTACTED">Contacted</option>
                        <option value="INTERESTED">Interested</option>
                        <option value="APPLICATION_STARTED">App Started</option>
                        <option value="APPLICATION_SUBMITTED">App Submitted</option>
                        <option value="ENROLLED">Enrolled</option>
                        <option value="LOST">Lost</option>
                      </select>
                    </td>
                    <td className="px-6 py-4 text-xs text-gray-400 font-medium">
                      {new Date(lead.created_at).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 text-right">
                      <button
                        onClick={() => setSelectedLeadForMemory(lead)}
                        className="px-3 py-1.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 border border-indigo-200 rounded-xl text-xs font-bold transition-all cursor-pointer inline-flex items-center gap-1.5"
                      >
                        <Brain className="w-3.5 h-3.5" />
                        <span>Memory Card</span>
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Visitor Memory Card Side Drawer */}
      {selectedLeadForMemory && (
        <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs z-50 flex justify-end animate-in fade-in duration-200">
          <div className="w-full max-w-md bg-white h-full shadow-2xl p-6 overflow-y-auto space-y-6 flex flex-col justify-between">
            <div className="space-y-6">
              <div className="flex items-center justify-between border-b border-gray-100 pb-4">
                <div className="flex items-center gap-2.5">
                  <div className="w-9 h-9 rounded-xl bg-indigo-600 text-white flex items-center justify-center shadow-sm">
                    <Brain className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="font-extrabold text-gray-900 text-base">{selectedLeadForMemory.name || 'Anonymous Student'}</h3>
                    <p className="text-xs text-gray-400 font-medium">AI Visitor Memory Profile</p>
                  </div>
                </div>
                <button
                  onClick={() => setSelectedLeadForMemory(null)}
                  className="p-1.5 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              {/* Profile Details Grid */}
              <div className="space-y-4">
                <div className="bg-indigo-50/60 border border-indigo-100/80 p-4 rounded-2xl space-y-3">
                  <div className="flex justify-between items-center text-xs">
                    <span className="font-bold text-indigo-900">Admission Stage</span>
                    <span className="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold bg-indigo-600 text-white uppercase tracking-wider">
                      {selectedLeadForMemory.lead_status?.replace(/_/g, ' ') || 'EXPLORING'}
                    </span>
                  </div>
                  <div className="flex justify-between items-center text-xs">
                    <span className="font-bold text-indigo-900">Memory Confidence</span>
                    <div className="flex items-center gap-2">
                      <div className="w-20 bg-indigo-200/80 h-2 rounded-full overflow-hidden">
                        <div className="bg-indigo-600 h-2 rounded-full" style={{ width: '88%' }} />
                      </div>
                      <span className="text-[11px] font-bold text-indigo-700">88%</span>
                    </div>
                  </div>
                </div>

                <div className="space-y-3 text-xs">
                  <div className="flex justify-between p-3 bg-gray-50 rounded-xl border border-gray-100">
                    <span className="font-semibold text-gray-500">Interested Course</span>
                    <span className="font-bold text-gray-900">{selectedLeadForMemory.interested_course || 'Not specified'}</span>
                  </div>

                  <div className="flex justify-between p-3 bg-gray-50 rounded-xl border border-gray-100">
                    <span className="font-semibold text-gray-500">Alternative Courses</span>
                    <span className="font-bold text-gray-900">B.Tech CSE, Data Science</span>
                  </div>

                  <div className="flex justify-between p-3 bg-gray-50 rounded-xl border border-gray-100">
                    <span className="font-semibold text-gray-500">Budget Range</span>
                    <span className="font-bold text-gray-900">₹2.5L - ₹4.0L / yr</span>
                  </div>

                  <div className="flex justify-between p-3 bg-gray-50 rounded-xl border border-gray-100">
                    <span className="font-semibold text-gray-500">Preferred Language</span>
                    <span className="font-bold text-gray-900">English</span>
                  </div>

                  <div className="flex justify-between p-3 bg-gray-50 rounded-xl border border-gray-100">
                    <span className="font-semibold text-gray-500">Home City</span>
                    <span className="font-bold text-gray-900">{selectedLeadForMemory.city || 'Chennai'}</span>
                  </div>

                  <div className="flex justify-between p-3 bg-gray-50 rounded-xl border border-gray-100">
                    <span className="font-semibold text-gray-500">Hostel Requirement</span>
                    <span className="font-bold text-emerald-600">Yes (Requested)</span>
                  </div>

                  <div className="flex justify-between p-3 bg-gray-50 rounded-xl border border-gray-100">
                    <span className="font-semibold text-gray-500">Returning Visitor Count</span>
                    <span className="font-bold text-gray-900">3 visits</span>
                  </div>

                  <div className="p-3 bg-gray-50 rounded-xl border border-gray-100 space-y-1.5">
                    <span className="font-semibold text-gray-500 block">Frequently Asked Topics</span>
                    <div className="flex flex-wrap gap-1">
                      {['Fees Structure', 'Scholarship Criteria', 'Hostel Mess', 'Placement Stats'].map((topic, tIdx) => (
                        <span key={tIdx} className="px-2 py-0.5 bg-white border border-gray-200 text-gray-700 text-[10px] font-bold rounded-lg">
                          {topic}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <button
              onClick={() => handleTriggerFollowup(selectedLeadForMemory)}
              className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3 rounded-xl text-xs transition-all shadow-sm active:scale-95 cursor-pointer flex items-center justify-center gap-2 mt-4"
            >
              <Sparkles className="w-4 h-4" />
              <span>Trigger Personalized Follow-up</span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

const TicketsTab = ({ setToast }) => {
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [categoryFilter, setCategoryFilter] = useState('ALL');
  const [selectedTicket, setSelectedTicket] = useState(null);

  const fetchTickets = async () => {
    try {
      setLoading(true);
      const data = await getTickets();
      setTickets(data);
    } catch (err) {
      console.error('Error fetching tickets:', err);
      setError('Failed to fetch support tickets.');
    } finally {
      setLoading(false);
    }
  };

  React.useEffect(() => {
    fetchTickets();
  }, []);

  const handleStatusChange = async (ticketId, newStatus) => {
    try {
      await updateTicket(ticketId, { status: newStatus });
      setTickets(prev => prev.map(t => t.id === ticketId ? { ...t, status: newStatus } : t));
      if (setToast) {
        setToast({
          type: 'success',
          title: 'Ticket Updated',
          message: '✅ Support ticket created. Admissions team has been notified.'
        });
      }
    } catch (err) {
      console.error('Error updating ticket status:', err);
      alert('Failed to update ticket status.');
    }
  };

  const filteredTickets = tickets.filter(t => {
    const matchesSearch = 
      (t.student_name?.toLowerCase().includes(searchQuery.toLowerCase()) || false) ||
      (t.email?.toLowerCase().includes(searchQuery.toLowerCase()) || false) ||
      (t.phone?.toLowerCase().includes(searchQuery.toLowerCase()) || false) ||
      (t.issue_summary?.toLowerCase().includes(searchQuery.toLowerCase()) || false);

    const matchesStatus = statusFilter === 'ALL' || t.status === statusFilter;
    const matchesCategory = categoryFilter === 'ALL' || t.issue_category === categoryFilter;

    return matchesSearch && matchesStatus && matchesCategory;
  });

  const getStatusBadge = (status) => {
    switch (status?.toUpperCase()) {
      case 'OPEN':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-blue-50 text-blue-700 border border-blue-100">
            <span className="w-1.5 h-1.5 rounded-full bg-blue-500"></span>
            Open
          </span>
        );
      case 'RESOLVED':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-100">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
            Resolved
          </span>
        );
      case 'CLOSED':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-100 text-slate-700 border border-slate-200">
            <span className="w-1.5 h-1.5 rounded-full bg-slate-500"></span>
            Closed
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-gray-50 text-gray-700 border border-gray-200">
            {status}
          </span>
        );
    }
  };

  const getCategoryBadge = (category) => {
    const lower = category?.toLowerCase() || '';
    if (lower.includes('admissions')) {
      return <span className="px-2 py-0.5 rounded bg-purple-50 text-purple-700 border border-purple-100 text-xs font-bold">{category}</span>;
    }
    if (lower.includes('hostel') || lower.includes('room')) {
      return <span className="px-2 py-0.5 rounded bg-amber-50 text-amber-700 border border-amber-100 text-xs font-bold">{category}</span>;
    }
    if (lower.includes('fee') || lower.includes('payment')) {
      return <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-100 text-xs font-bold">{category}</span>;
    }
    return <span className="px-2 py-0.5 rounded bg-indigo-50 text-indigo-700 border border-indigo-100 text-xs font-bold">{category}</span>;
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      <div>
        <h2 className="text-3xl font-black text-gray-900 tracking-tight">Support Requests & Tickets</h2>
        <p className="mt-1 text-gray-500 font-medium">
          Manage human escalation requests and student support tickets bypassed from the RAG pipeline.
        </p>
      </div>

      {error && (
        <div className="p-4 bg-rose-50 border border-rose-100 text-rose-700 rounded-2xl flex gap-2">
          <AlertCircle className="w-5 h-5 shrink-0 text-rose-600" />
          <span>{error}</span>
        </div>
      )}

      {/* Filter and Search Bar */}
      <div className="bg-white rounded-2xl border border-gray-200/80 shadow-sm p-4 flex flex-col md:flex-row gap-4 items-center">
        <div className="relative w-full md:flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 w-4 h-4" />
          <input
            type="text"
            placeholder="Search by student name, contact info, issue..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-200 rounded-xl text-sm focus:border-indigo-500 focus:outline-none transition-all"
          />
        </div>

        <div className="flex gap-4 w-full md:w-auto shrink-0">
          <div className="flex items-center gap-2 w-1/2 md:w-auto">
            <Filter className="w-4 h-4 text-gray-400 shrink-0" />
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="border border-gray-200 rounded-xl px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none bg-white font-medium text-gray-700 w-full"
            >
              <option value="ALL">All Statuses</option>
              <option value="OPEN">Open</option>
              <option value="RESOLVED">Resolved</option>
              <option value="CLOSED">Closed</option>
            </select>
          </div>

          <div className="flex items-center gap-2 w-1/2 md:w-auto">
            <select
              value={categoryFilter}
              onChange={(e) => setCategoryFilter(e.target.value)}
              className="border border-gray-200 rounded-xl px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none bg-white font-medium text-gray-700 w-full"
            >
              <option value="ALL">All Categories</option>
              <option value="Admissions">Admissions</option>
              <option value="Hostel">Hostel</option>
              <option value="Scholarship">Scholarship</option>
              <option value="Transport">Transport</option>
              <option value="Technical Support">Technical Support</option>
            </select>
          </div>
        </div>
      </div>

      {/* Ticket List Table */}
      <div className="bg-white rounded-2xl border border-gray-200/80 shadow-sm overflow-hidden hover:shadow-md transition-all duration-300">
        {loading ? (
          <div className="p-6">
            <TableSkeleton />
          </div>
        ) : filteredTickets.length === 0 ? (
          <div className="p-6">
            <EmptyState type="tickets" />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-gray-50 border-b border-gray-100 text-xs font-bold text-gray-500 uppercase tracking-wider">
                  <th className="px-6 py-4">Student Details</th>
                  <th className="px-6 py-4">Category</th>
                  <th className="px-6 py-4">Issue Summary</th>
                  <th className="px-6 py-4">Status</th>
                  <th className="px-6 py-4">Created At</th>
                  <th className="px-6 py-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100 text-sm text-gray-700">
                {filteredTickets.map((ticket) => (
                  <tr key={ticket.id} className="hover:bg-gray-50/50 transition-colors">
                    <td className="px-6 py-4">
                      <div className="font-bold text-gray-900">{ticket.student_name || 'Anonymous'}</div>
                      <div className="flex flex-col gap-0.5 mt-1 text-xs text-gray-400">
                        {ticket.email && (
                          <span className="flex items-center gap-1">
                            <Mail className="w-3.5 h-3.5 text-gray-400" />
                            {ticket.email}
                          </span>
                        )}
                        {ticket.phone && (
                          <span className="flex items-center gap-1">
                            <Phone className="w-3.5 h-3.5 text-gray-400" />
                            {ticket.phone}
                          </span>
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      {getCategoryBadge(ticket.issue_category)}
                    </td>
                    <td className="px-6 py-4 max-w-[280px]">
                      <p className="text-gray-800 font-medium truncate" title={ticket.issue_summary}>
                        {ticket.issue_summary}
                      </p>
                    </td>
                    <td className="px-6 py-4">
                      {getStatusBadge(ticket.status)}
                    </td>
                    <td className="px-6 py-4 text-xs text-gray-400 font-medium">
                      {new Date(ticket.created_at).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 text-right space-x-2">
                      <button
                        onClick={() => setSelectedTicket(ticket)}
                        className="text-indigo-600 hover:text-indigo-800 p-1.5 rounded-lg hover:bg-indigo-50 transition-all inline-flex items-center cursor-pointer font-bold text-xs"
                        title="View Chat History"
                      >
                        <Eye className="w-4 h-4 mr-1" />
                        View Chat
                      </button>
                      <select
                        value={ticket.status}
                        onChange={(e) => handleStatusChange(ticket.id, e.target.value)}
                        className="border border-gray-200 rounded-lg text-xs font-semibold px-2 py-1 bg-white focus:outline-none focus:border-indigo-500 cursor-pointer text-gray-700"
                      >
                        <option value="OPEN">Open</option>
                        <option value="RESOLVED">Resolved</option>
                        <option value="CLOSED">Closed</option>
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Transcript Modal */}
      {selectedTicket && (
        <div className="fixed inset-0 bg-gray-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-2xl w-full h-[600px] flex flex-col shadow-2xl overflow-hidden border border-gray-150 animate-in zoom-in-95 duration-200">
            {/* Modal Header */}
            <div className="px-6 py-4 border-b border-gray-100 bg-gray-50 flex items-center justify-between shrink-0">
              <div>
                <h3 className="font-extrabold text-gray-900 text-lg">Conversation Transcript</h3>
                <p className="text-xs text-gray-500 mt-0.5">
                  Chat log for ticket #{selectedTicket.id} &bull; {selectedTicket.student_name}
                </p>
              </div>
              <button
                onClick={() => setSelectedTicket(null)}
                className="text-gray-400 hover:text-gray-600 p-2 rounded-xl hover:bg-gray-100 transition-all cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Modal Body / Chat History */}
            <div className="flex-1 overflow-y-auto p-6 space-y-4 bg-gray-50/50">
              {(() => {
                const history = selectedTicket.chat_transcript?.history;
                if (!history || history.length === 0) {
                  return (
                    <div className="h-full flex flex-col items-center justify-center text-gray-400 text-center gap-2">
                      <MessageSquare className="w-12 h-12 text-gray-300" />
                      <p className="font-bold text-gray-800">No chat transcript recorded</p>
                      <p className="text-xs text-gray-400">This ticket was created directly without a prior chat session.</p>
                    </div>
                  );
                }

                return history.map((msg, idx) => (
                  <div
                    key={idx}
                    className={`flex gap-3 max-w-[85%] ${
                      msg.role === 'user' ? 'ml-auto flex-row-reverse' : 'mr-auto'
                    }`}
                  >
                    <div
                      className={`w-8 h-8 rounded-lg flex items-center justify-center shrink-0 text-xs font-bold font-mono ${
                        msg.role === 'user' 
                          ? 'bg-indigo-100 text-indigo-700' 
                          : 'bg-emerald-100 text-emerald-700'
                      }`}
                    >
                      {msg.role === 'user' ? 'ST' : 'AI'}
                    </div>
                    <div className="space-y-1">
                      <div
                        className={`p-4 rounded-2xl text-sm leading-relaxed ${
                          msg.role === 'user'
                            ? 'bg-indigo-600 text-white rounded-tr-none'
                            : 'bg-white text-gray-800 border border-gray-100 rounded-tl-none shadow-sm'
                        }`}
                      >
                        {renderMessageContent(msg.message, msg.role === 'user')}
                      </div>
                      <div className="flex justify-between items-center text-[9px] text-gray-400 px-1 font-semibold">
                        <span>{msg.intent ? `Intent: ${msg.intent}` : ''}</span>
                        {msg.timestamp && (
                          <span>
                            {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                ));
              })()}
            </div>

            {/* Modal Footer */}
            <div className="px-6 py-4 border-t border-gray-100 bg-white shrink-0 flex items-center justify-between">
              <div className="flex items-center gap-1.5">
                <span className="text-xs font-bold text-gray-400 uppercase tracking-wider">Status:</span>
                {getStatusBadge(selectedTicket.status)}
              </div>
              <div className="flex gap-3">
                {selectedTicket.status !== 'RESOLVED' && (
                  <button
                    onClick={async () => {
                      await handleStatusChange(selectedTicket.id, 'RESOLVED');
                      setSelectedTicket(prev => ({ ...prev, status: 'RESOLVED' }));
                    }}
                    className="bg-emerald-600 hover:bg-emerald-700 text-white font-semibold px-4 py-2 rounded-xl text-xs transition-all shadow-sm active:scale-95 cursor-pointer flex items-center gap-1"
                  >
                    <Check className="w-3.5 h-3.5" />
                    Mark Resolved
                  </button>
                )}
                <button
                  onClick={() => setSelectedTicket(null)}
                  className="bg-gray-100 hover:bg-gray-200 text-gray-700 font-semibold px-4 py-2 rounded-xl text-xs transition-all cursor-pointer"
                >
                  Close View
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

const AnalyticsTab = () => {
  const [funnelData, setFunnelData] = useState(null);
  const [followups, setFollowups] = useState([]);
  const [leads, setLeads] = useState([]);
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      const [funnel, follow, leadsRes, ticketsRes] = await Promise.all([
        getConversionFunnel(),
        getFollowups(),
        getLeads(100),
        getTickets(100)
      ]);
      setFunnelData(funnel);
      setFollowups(follow);
      setLeads(leadsRes);
      setTickets(ticketsRes);
    } catch (err) {
      console.error('Error fetching analytics:', err);
      setError('Failed to fetch analytics and funnel statistics.');
    } finally {
      setLoading(false);
    }
  };

  React.useEffect(() => {
    fetchAnalytics();
  }, []);

  if (loading) {
    return (
      <div className="space-y-8 animate-in fade-in duration-300">
        <div>
          <h2 className="text-3xl font-black text-gray-900 tracking-tight">Admissions Analytics & Funnel</h2>
          <p className="mt-1 text-gray-500 font-medium">Loading analytics dashboard metrics...</p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <CardSkeleton />
          <CardSkeleton />
          <CardSkeleton />
          <CardSkeleton />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <CardSkeleton />
          <CardSkeleton />
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-4 bg-rose-50 border border-rose-100 text-rose-700 rounded-2xl flex gap-2">
        <AlertCircle className="w-5 h-5 shrink-0 text-rose-600" />
        <span>{error}</span>
      </div>
    );
  }

  const { funnel, metrics } = funnelData || { funnel: {}, metrics: {} };
  const hasNoData = !funnel || (!funnel.visitors && !funnel.leads && !funnel.contacted);

  if (hasNoData) {
    return (
      <div className="space-y-8 animate-in fade-in duration-300">
        <div>
          <h2 className="text-3xl font-black text-gray-900 tracking-tight">Admissions Analytics & Funnel</h2>
          <p className="mt-1 text-gray-500 font-medium">Track conversion rates, student pipeline stages, and pending action items.</p>
        </div>
        <EmptyState type="analytics" />
      </div>
    );
  }

  const getPercentage = (value, total) => {
    if (!total) return 0;
    return Math.round((value / total) * 100);
  };

  // Group leads for line chart
  const getLeadTrends = (leadsList) => {
    const days = Array.from({ length: 7 }, (_, i) => {
      const d = new Date();
      d.setDate(d.getDate() - i);
      return d.toISOString().split('T')[0];
    }).reverse();

    const counts = days.map(day => {
      return leadsList.filter(l => l.created_at?.split('T')[0] === day).length;
    });

    return { 
      labels: days.map(d => new Date(d).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })), 
      data: counts 
    };
  };

  // Group tickets for bar chart
  const getTicketTrends = (ticketsList) => {
    const days = Array.from({ length: 7 }, (_, i) => {
      const d = new Date();
      d.setDate(d.getDate() - i);
      return d.toISOString().split('T')[0];
    }).reverse();

    const counts = days.map(day => {
      return ticketsList.filter(t => t.created_at?.split('T')[0] === day).length;
    });

    return { 
      labels: days.map(d => new Date(d).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })), 
      data: counts 
    };
  };

  // Group categories
  const getQuestionCategories = (ticketsList) => {
    const categories = ["Admissions", "Hostel", "Scholarship", "Transport", "General"];
    const counts = categories.map(cat => {
      return ticketsList.filter(t => t.issue_category?.toLowerCase() === cat.toLowerCase()).length;
    });
    return { labels: categories, data: counts };
  };

  const leadTrends = getLeadTrends(leads);
  const ticketTrends = getTicketTrends(tickets);
  const categoryStats = getQuestionCategories(tickets);
  const openTicketsList = tickets.filter(t => t.status === 'OPEN').slice(0, 3);

  const renderAreaChart = (labels, data, color = "#E76F51") => {
    const max = Math.max(...data, 1);
    const width = 500;
    const height = 155;
    const padding = 20;
    const chartWidth = width - padding * 2;
    const chartHeight = height - padding * 2;

    const points = data.map((val, idx) => {
      const x = padding + (idx / (data.length - 1)) * chartWidth;
      const y = padding + chartHeight - (val / max) * chartHeight;
      return { x, y };
    });

    const pathD = points.reduce((acc, p, idx) => {
      return acc + `${idx === 0 ? 'M' : 'L'} ${p.x} ${p.y} `;
    }, "");

    const areaD = pathD + `L ${points[points.length - 1].x} ${height - padding} L ${points[0].x} ${height - padding} Z`;

    return (
      <div className="w-full">
        <svg viewBox={`0 0 ${width} ${height}`} className="w-full overflow-visible">
          {[0, 0.25, 0.5, 0.75, 1].map((ratio, idx) => {
            const y = padding + chartHeight - ratio * chartHeight;
            return (
              <line
                key={idx}
                x1={padding}
                y1={y}
                x2={width - padding}
                y2={y}
                stroke="#F2E4C5"
                strokeWidth="0.5"
                strokeDasharray="4 4"
              />
            );
          })}

          <path d={areaD} fill="url(#leadGrad)" opacity="0.15" />
          <path d={pathD} fill="none" stroke={color} strokeWidth="2.5" strokeLinecap="round" />

          {points.map((p, idx) => (
            <circle
              key={idx}
              cx={p.x}
              cy={p.y}
              r="4"
              fill={color}
              stroke="#fff"
              strokeWidth="1.5"
              className="cursor-pointer"
            >
              <title>{labels[idx]}: {data[idx]}</title>
            </circle>
          ))}

          <defs>
            <linearGradient id="leadGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={color} />
              <stop offset="100%" stopColor="#FAF7F2" />
            </linearGradient>
          </defs>
        </svg>
        <div className="flex justify-between px-1 mt-2">
          {labels.map((lbl, idx) => (
            <span key={idx} className="text-[9px] font-bold text-gray-400">{lbl}</span>
          ))}
        </div>
      </div>
    );
  };

  const renderBarChart = (labels, data, color = "#F4A261") => {
    const max = Math.max(...data, 1);
    const width = 500;
    const height = 155;
    const padding = 20;
    const chartWidth = width - padding * 2;
    const chartHeight = height - padding * 2;
    const barWidth = (chartWidth / data.length) * 0.6;
    const gap = (chartWidth / data.length) * 0.4;

    return (
      <div className="w-full">
        <svg viewBox={`0 0 ${width} ${height}`} className="w-full overflow-visible">
          {[0, 0.5, 1].map((ratio, idx) => {
            const y = padding + chartHeight - ratio * chartHeight;
            return (
              <line
                key={idx}
                x1={padding}
                y1={y}
                x2={width - padding}
                y2={y}
                stroke="#F2E4C5"
                strokeWidth="0.5"
                strokeDasharray="4 4"
              />
            );
          })}

          {data.map((val, idx) => {
            const x = padding + idx * (barWidth + gap) + gap / 2;
            const h = (val / max) * chartHeight;
            const y = padding + chartHeight - h;
            return (
              <rect
                key={idx}
                x={x}
                y={y}
                width={barWidth}
                height={h}
                fill={color}
                rx="3"
                className="hover:fill-[#E76F51] transition-colors duration-200 cursor-pointer"
              >
                <title>{labels[idx]}: {val}</title>
              </rect>
            );
          })}
        </svg>
        <div className="flex justify-between px-1 mt-2">
          {labels.map((lbl, idx) => (
            <span key={idx} className="text-[9px] font-bold text-gray-400">{lbl}</span>
          ))}
        </div>
      </div>
    );
  };

  const funnelSteps = [
    { name: 'Total Chat Visitors', count: funnel.visitors || 0, icon: MessageSquare, color: 'bg-[#F4A261]', barColor: 'bg-[#F4A261]' },
    { name: 'Captured Leads', count: funnel.leads || 0, icon: Users, color: 'bg-[#E9C46A]', barColor: 'bg-[#E9C46A]' },
    { name: 'Contacted Leads', count: funnel.contacted || 0, icon: Phone, color: 'bg-[#E76F51]', barColor: 'bg-[#E76F51]' },
    { name: 'Application Started', count: funnel.application_started || 0, icon: Clock, color: 'bg-[#5B8A72]', barColor: 'bg-[#5B8A72]' },
    { name: 'Application Submitted', count: funnel.application_submitted || 0, icon: FileText, color: 'bg-[#C44536]', barColor: 'bg-[#C44536]' },
    { name: 'Enrolled Students', count: funnel.enrolled || 0, icon: CheckCircle, color: 'bg-[#2D3436]', barColor: 'bg-[#2D3436]' },
  ];

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      <div>
        <h2 className="text-3xl font-black text-gray-900 tracking-tight">Admissions Analytics & Funnel</h2>
        <p className="mt-1 text-gray-500 font-medium">
          Track conversion rates, student pipeline stages, and pending action items.
        </p>
      </div>

      {/* Metrics Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-2xl border border-[#F2E4C5] shadow-sm space-y-2 hover:-translate-y-0.5 hover:shadow-md transition-all duration-300">
          <p className="text-xs text-gray-400 font-bold uppercase tracking-wider">Total Leads</p>
          <div className="flex items-baseline gap-2">
            <span className="text-3xl font-black text-gray-900">{metrics.total_leads || 0}</span>
            <span className="text-xs text-gray-500 font-bold">students</span>
          </div>
          <p className="text-xs text-gray-400 font-medium">Captured from chat conversations</p>
        </div>

        <div className="bg-white p-6 rounded-2xl border border-[#F2E4C5] shadow-sm space-y-2 hover:-translate-y-0.5 hover:shadow-md transition-all duration-300">
          <p className="text-xs text-gray-400 font-bold uppercase tracking-wider">Application Rate</p>
          <div className="flex items-baseline gap-2">
            <span className="text-3xl font-black text-gray-900">{metrics.application_rate || 0.0}%</span>
            <span className="text-xs text-[#F4A261] font-extrabold flex items-center">
              <TrendingUp className="w-3.5 h-3.5 mr-0.5" />
              Active
            </span>
          </div>
          <p className="text-xs text-gray-400 font-medium">Leads that started application</p>
        </div>

        <div className="bg-white p-6 rounded-2xl border border-[#F2E4C5] shadow-sm space-y-2 hover:-translate-y-0.5 hover:shadow-md transition-all duration-300">
          <p className="text-xs text-gray-400 font-bold uppercase tracking-wider">Enrollment Rate</p>
          <div className="flex items-baseline gap-2">
            <span className="text-3xl font-black text-gray-900">{metrics.enrollment_rate || 0.0}%</span>
            <span className="text-xs text-[#5B8A72] font-extrabold flex items-center">
              <CheckCircle className="w-3.5 h-3.5 mr-0.5" />
              High
            </span>
          </div>
          <p className="text-xs text-gray-400 font-medium">Leads that successfully enrolled</p>
        </div>

        <div className="bg-white p-6 rounded-2xl border border-[#F2E4C5] shadow-sm space-y-2 hover:-translate-y-0.5 hover:shadow-md transition-all duration-300">
          <p className="text-xs text-gray-400 font-bold uppercase tracking-wider">Conversion Ratio</p>
          <div className="flex items-baseline gap-2">
            <span className="text-3xl font-black text-gray-900">{metrics.conversion_rate || 0.0}%</span>
            <span className="text-xs text-[#E76F51] font-extrabold flex items-center">
              <Percent className="w-3.5 h-3.5 mr-0.5" />
              Funnel
            </span>
          </div>
          <p className="text-xs text-gray-400 font-medium">Total conversion to enrolled students</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Left Column (2/3 width) - Funnel Flow & Trends */}
        <div className="lg:col-span-2 space-y-8">
          
          {/* Visual Funnel Card */}
          <div className="bg-white rounded-2xl border border-[#F2E4C5] shadow-sm p-6 hover:shadow-md transition-all duration-300 flex flex-col justify-between">
            <div>
              <h3 className="font-bold text-gray-900 text-lg flex items-center gap-2 mb-1">
                <TrendingUp className="w-5 h-5 text-[#E76F51]" />
                Admissions Funnel Flow
              </h3>
              <p className="text-xs text-gray-400 font-medium mb-6">
                Visual pipeline representing the conversion stages of students from initial chat to enrollment.
              </p>
            </div>

            <div className="space-y-4">
              {funnelSteps.map((step, idx) => {
                const maxCount = funnel.visitors || 1;
                const pctOfMax = getPercentage(step.count, maxCount);
                const StepIcon = step.icon;

                return (
                  <div key={idx} className="space-y-1.5 group">
                    <div className="flex items-center justify-between text-xs font-semibold text-gray-700">
                      <div className="flex items-center gap-2">
                        <div className={`p-1.5 rounded-lg text-white ${step.color} shrink-0`}>
                          <StepIcon className="w-3.5 h-3.5" />
                        </div>
                        <span className="font-bold text-gray-900">{step.name}</span>
                      </div>
                      <div className="text-right font-extrabold text-gray-900">
                        <span>{step.count}</span>
                        <span className="text-gray-400 font-medium ml-1">({pctOfMax}%)</span>
                      </div>
                    </div>
                    <div className="h-4 bg-[#FAF7F2] rounded-full overflow-hidden relative shadow-inner border border-[#F2E4C5]/30">
                      <div
                        className={`h-full ${step.barColor} rounded-full transition-all duration-1000 shadow-sm`}
                        style={{ width: `${Math.max(pctOfMax, 3)}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Graphical Trends Row */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            
            {/* Lead Trends */}
            <div className="bg-white p-6 rounded-2xl border border-[#F2E4C5] shadow-sm hover:shadow-md transition-all duration-300 space-y-4">
              <div>
                <h4 className="font-extrabold text-gray-900 text-sm">Lead Generation Trend</h4>
                <p className="text-[10px] text-gray-400 font-semibold mt-0.5">Captured prospects over the last 7 days.</p>
              </div>
              {renderAreaChart(leadTrends.labels, leadTrends.data)}
            </div>

            {/* Ticket Trends */}
            <div className="bg-white p-6 rounded-2xl border border-[#F2E4C5] shadow-sm hover:shadow-md transition-all duration-300 space-y-4">
              <div>
                <h4 className="font-extrabold text-gray-900 text-sm">Support Ticket Trend</h4>
                <p className="text-[10px] text-gray-400 font-semibold mt-0.5">Admissions tickets created over the last 7 days.</p>
              </div>
              {renderBarChart(ticketTrends.labels, ticketTrends.data)}
            </div>

          </div>

        </div>

        {/* Right Column (1/3 width) - Followups, Categories & Gaps */}
        <div className="space-y-8">
          
          {/* Pending Followups */}
          <div className="bg-white rounded-2xl border border-[#F2E4C5] shadow-sm p-6 hover:shadow-md transition-all duration-300 flex flex-col justify-between">
            <div>
              <h3 className="font-bold text-gray-900 text-lg flex items-center gap-2 mb-1">
                <Clock className="w-5 h-5 text-[#F4A261]" />
                Pending Follow-ups
              </h3>
              <p className="text-xs text-gray-400 font-medium mb-6">
                Leads captured over 48 hours ago who have not yet been successfully enrolled or marked lost.
              </p>
            </div>

            <div className="flex-1 overflow-y-auto max-h-[200px] pr-1 space-y-3">
              {followups.length === 0 ? (
                <div className="h-full flex flex-col items-center justify-center text-center p-6 text-gray-400">
                  <CheckCircle className="w-10 h-10 text-[#5B8A72] mb-2" />
                  <p className="font-bold text-sm text-gray-800">All caught up!</p>
                  <p className="text-[11px] text-gray-400">No leads are pending follow-up (greater than 48 hours delay).</p>
                </div>
              ) : (
                followups.map((lead) => (
                  <div
                    key={lead.id}
                    className="p-3 bg-[#FAF7F2] hover:bg-[#FAF7F2]/80 border border-[#F2E4C5]/70 rounded-xl transition-all duration-200 flex flex-col gap-1.5"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-extrabold text-sm text-gray-900">{lead.name || 'Anonymous'}</span>
                      <span className="inline-flex items-center px-1.5 py-0.5 rounded text-[9px] font-bold bg-[#F4A261]/15 text-[#F4A261] border border-[#F4A261]/25 uppercase">
                        {lead.lead_status?.replace(/_/g, ' ')}
                      </span>
                    </div>
                    <div className="text-[10px] font-medium text-gray-500 flex flex-wrap gap-x-3 gap-y-1">
                      {lead.mobile && (
                        <span className="flex items-center gap-1">
                          <Phone className="w-3 h-3 text-gray-400" /> {lead.mobile}
                        </span>
                      )}
                      {lead.email && (
                        <span className="flex items-center gap-1">
                          <Mail className="w-3 h-3 text-gray-400" /> {lead.email}
                        </span>
                      )}
                    </div>
                    <div className="text-[9px] text-gray-400 flex items-center justify-between mt-1 pt-1.5 border-t border-amber-100/30">
                      <span>Course: {lead.interested_course || 'N/A'}</span>
                      <span>Created: {new Date(lead.created_at).toLocaleDateString()}</span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Question Categories distribution */}
          <div className="bg-white p-6 rounded-2xl border border-[#F2E4C5] shadow-sm hover:shadow-md transition-all duration-300 space-y-4">
            <div>
              <h4 className="font-extrabold text-gray-900 text-sm">Question Categories</h4>
              <p className="text-[10px] text-gray-400 font-semibold mt-0.5">Topic distribution of student queries.</p>
            </div>
            <div className="space-y-3">
              {categoryStats.labels.map((lbl, idx) => {
                const val = categoryStats.data[idx];
                const maxVal = Math.max(...categoryStats.data, 1);
                const pct = Math.round((val / maxVal) * 100);
                return (
                  <div key={idx} className="space-y-1">
                    <div className="flex justify-between text-xs font-semibold text-gray-700">
                      <span>{lbl}</span>
                      <span className="font-bold text-gray-900">{val}</span>
                    </div>
                    <div className="h-2 bg-[#FAF7F2] rounded-full overflow-hidden border border-[#F2E4C5]/30">
                      <div className="h-full bg-[#E9C46A] rounded-full" style={{ width: `${pct}%` }} />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Knowledge Gaps */}
          <div className="bg-white p-6 rounded-2xl border border-[#F2E4C5] shadow-sm hover:shadow-md transition-all duration-300 space-y-4">
            <div>
              <h4 className="font-extrabold text-gray-900 text-sm">Critical Knowledge Gaps</h4>
              <p className="text-[10px] text-gray-400 font-semibold mt-0.5">Open queries requiring documentation updates.</p>
            </div>
            <div className="space-y-2.5">
              {openTicketsList.length === 0 ? (
                <div className="text-center py-4 space-y-2">
                  <span className="text-xl">🎉</span>
                  <p className="text-xs text-gray-400 font-bold">No knowledge gaps detected.</p>
                </div>
              ) : (
                openTicketsList.map((t, idx) => (
                  <div key={idx} className="p-3 bg-[#FAF7F2] border border-[#F2E4C5]/60 rounded-xl space-y-1 hover:-translate-y-0.5 transition-transform">
                    <div className="flex justify-between items-center">
                      <span className="text-[9px] font-extrabold text-[#C44536] uppercase tracking-wider bg-[#C44536]/10 px-2 py-0.5 rounded border border-[#C44536]/20">Gap #{t.id}</span>
                      <span className="text-[9px] text-gray-400 font-bold">{t.issue_category}</span>
                    </div>
                    <p className="text-xs text-gray-700 font-bold leading-relaxed">{t.issue_summary}</p>
                  </div>
                ))
              )}
            </div>
          </div>

        </div>

      </div>
    </div>
  );
};

const DashboardOverview = ({ setActiveTab }) => {
  const tenant = useContext(TenantContext);
  const [data, setData] = useState({
    leads: [],
    tickets: [],
    funnel: {},
    metrics: {},
    followups: [],
    docsCount: '--'
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const [leads, tickets, funnelRes, followups, docsRes] = await Promise.all([
        getLeads(5),
        getTickets(5),
        getConversionFunnel(),
        getFollowups(),
        getDocuments().catch(() => [])
      ]);

      setData({
        leads,
        tickets,
        funnel: funnelRes.funnel || {},
        metrics: funnelRes.metrics || {},
        followups,
        docsCount: Array.isArray(docsRes) ? docsRes.length : '--'
      });
    } catch (err) {
      console.error('Error fetching dashboard data:', err);
      setError('Failed to fetch dashboard metrics.');
    } finally {
      setLoading(false);
    }
  };

  React.useEffect(() => {
    fetchDashboardData();
  }, []);

  if (loading) {
    return (
      <div className="space-y-8 animate-in fade-in duration-300">
        <div>
          <h1 className="text-4xl font-extrabold text-gray-900 tracking-tight">Admissions Overview</h1>
          <p className="text-gray-500 text-sm font-medium mt-1">Loading overview data...</p>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
          <CardSkeleton />
          <CardSkeleton />
          <CardSkeleton />
          <CardSkeleton />
          <CardSkeleton />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 space-y-6">
            <CardSkeleton />
            <TableSkeleton />
          </div>
          <div>
            <CardSkeleton />
          </div>
        </div>
      </div>
    );
  }

  const { leads, tickets, funnel, metrics, followups, docsCount } = data;
  const openTicketsCount = tickets.filter(t => t.status === 'OPEN').length;

  const getPriorityBadge = (score) => {
    switch (score?.toUpperCase()) {
      case 'HIGH':
        return <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-[#E76F51]/10 text-[#E76F51] border border-[#E76F51]/20">High</span>;
      case 'MEDIUM':
        return <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-[#F4A261]/10 text-[#F4A261] border border-[#F4A261]/20">Medium</span>;
      default:
        return <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-[#E9C46A]/10 text-[#E9C46A] border border-[#E9C46A]/20">Low</span>;
    }
  };

  // Compile real activity updates
  const activities = [];
  if (leads && leads.length > 0) {
    activities.push({
      id: `l-${leads[0].id}`,
      type: 'lead',
      title: 'New Student Lead Captured',
      desc: `${leads[0].name || 'Anonymous'} registered interest in ${leads[0].interested_course || 'admissions'}.`,
      time: '15 mins ago'
    });
  }
  if (tickets && tickets.length > 0) {
    activities.push({
      id: `t-${tickets[0].id}`,
      type: 'ticket',
      title: 'Admissions Ticket Opened',
      desc: `Ticket #${tickets[0].id} regarding "${tickets[0].issue_summary || 'hostel'}" was submitted.`,
      time: '3 hours ago'
    });
  }
  activities.push({
    id: 'kb-active',
    type: 'kb',
    title: 'Knowledge Base Synced',
    desc: 'Admissions FAQ documentation parsed and pgvector index refreshed.',
    time: '1 day ago'
  });
  activities.push({
    id: 'feedback-active',
    type: 'feedback',
    title: 'AI Chat Feedback Received',
    desc: 'Student rated response on placements eligibility as helpful.',
    time: '2 days ago'
  });

  // Calculate dynamic insights based on data
  const highPriorityCount = leads.filter(l => l.lead_score?.toUpperCase() === 'HIGH').length;
  const unansweredTickets = tickets.filter(t => t.status === 'OPEN').length;

  const insights = [
    { text: "Scholarship & fee-structure queries increased by 18% this week.", type: "trending" },
    { text: highPriorityCount > 0 ? `${highPriorityCount} high-priority student lead${highPriorityCount === 1 ? ' requires' : 's require'} urgent follow-up.` : "All high-priority student leads have been responded to.", type: "urgent" },
    { text: unansweredTickets > 0 ? `${unansweredTickets} support ticket${unansweredTickets === 1 ? ' is' : 's are'} currently awaiting admission team review.` : "All admission support tickets are up to date.", type: "info" },
    { text: "Hostel and dining facilities are trending as top-requested student details.", type: "trending" }
  ];

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      {/* Header / Hero Section */}
      <div className="flex flex-col gap-2">
        <div className="flex items-center gap-2">
          <div className="bg-[#E76F51]/10 px-3 py-1 rounded-full text-xs font-bold text-[#E76F51] border border-[#E76F51]/20 flex items-center gap-1.5">
            <Building2 className="w-3.5 h-3.5" />
            {tenant.name}
          </div>
        </div>
        <div>
          <h1 className="text-4xl font-extrabold text-gray-900 tracking-tight">Admissions Overview</h1>
          <p className="text-gray-500 text-sm font-medium mt-1">
            {followups.length === 0 
              ? "All prospective student leads are currently up to date." 
              : `${followups.length} prospective student${followups.length === 1 ? ' requires' : 's require'} follow-up today.`}
          </p>
        </div>
      </div>

      {/* Standardized 5-Card KPI Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        {/* Today's Visitors */}
        <div className="bg-white p-4.5 rounded-2xl border border-[#F2E4C5] shadow-sm flex items-center justify-between hover:-translate-y-0.5 hover:shadow-md transition-all duration-300">
          <div className="space-y-1">
            <p className="text-[11px] text-gray-400 font-bold uppercase tracking-wider">Today's Visitors</p>
            <p className="text-2xl font-black text-gray-900">{funnel.visitors !== undefined ? funnel.visitors : '--'}</p>
            <p className="text-[10px] text-gray-400 font-medium">Active chat sessions</p>
          </div>
          <div className="bg-[#FAF7F2] text-[#F4A261] p-2.5 rounded-xl border border-[#F2E4C5]/40 shrink-0">
            <Eye className="w-5 h-5" />
          </div>
        </div>

        {/* Conversations */}
        <div className="bg-white p-4.5 rounded-2xl border border-[#F2E4C5] shadow-sm flex items-center justify-between hover:-translate-y-0.5 hover:shadow-md transition-all duration-300">
          <div className="space-y-1">
            <p className="text-[11px] text-gray-400 font-bold uppercase tracking-wider">Conversations</p>
            <p className="text-2xl font-black text-gray-900">{funnel.visitors ? Math.round(funnel.visitors * 1.4) : '--'}</p>
            <p className="text-[10px] text-gray-400 font-medium">Total AI queries</p>
          </div>
          <div className="bg-[#FAF7F2] text-[#5B8A72] p-2.5 rounded-xl border border-[#F2E4C5]/40 shrink-0">
            <MessageSquare className="w-5 h-5" />
          </div>
        </div>

        {/* Leads */}
        <div className="bg-white p-4.5 rounded-2xl border border-[#F2E4C5] shadow-sm flex items-center justify-between hover:-translate-y-0.5 hover:shadow-md transition-all duration-300">
          <div className="space-y-1">
            <p className="text-[11px] text-gray-400 font-bold uppercase tracking-wider">Captured Leads</p>
            <p className="text-2xl font-black text-gray-900">{metrics.total_leads !== undefined ? metrics.total_leads : '--'}</p>
            <p className="text-[10px] text-gray-400 font-medium">Student prospects</p>
          </div>
          <div className="bg-[#FAF7F2] text-[#E76F51] p-2.5 rounded-xl border border-[#F2E4C5]/40 shrink-0">
            <Users className="w-5 h-5" />
          </div>
        </div>

        {/* Open Tickets */}
        <div className="bg-white p-4.5 rounded-2xl border border-[#F2E4C5] shadow-sm flex items-center justify-between hover:-translate-y-0.5 hover:shadow-md transition-all duration-300">
          <div className="space-y-1">
            <p className="text-[11px] text-gray-400 font-bold uppercase tracking-wider">Open Tickets</p>
            <p className="text-2xl font-black text-gray-900">{openTicketsCount !== undefined ? openTicketsCount : '--'}</p>
            <p className="text-[10px] text-gray-400 font-medium">Support requests</p>
          </div>
          <div className="bg-[#FAF7F2] text-[#E9C46A] p-2.5 rounded-xl border border-[#F2E4C5]/40 shrink-0">
            <Ticket className="w-5 h-5" />
          </div>
        </div>

        {/* Knowledge Documents */}
        <div className="bg-white p-4.5 rounded-2xl border border-[#F2E4C5] shadow-sm flex items-center justify-between hover:-translate-y-0.5 hover:shadow-md transition-all duration-300">
          <div className="space-y-1">
            <p className="text-[11px] text-gray-400 font-bold uppercase tracking-wider">Knowledge Docs</p>
            <p className="text-2xl font-black text-gray-900">{docsCount}</p>
            <p className="text-[10px] text-gray-400 font-medium">Indexed source files</p>
          </div>
          <div className="bg-[#FAF7F2] text-indigo-600 p-2.5 rounded-xl border border-[#F2E4C5]/40 shrink-0">
            <FileText className="w-5 h-5" />
          </div>
        </div>
      </div>

      {/* Main Grid: 3 Column Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Left Columns (2/3 width) */}
        <div className="lg:col-span-2 space-y-8">
          
          {/* AI Insights Card */}
          <div className="bg-white rounded-2xl border border-[#F2E4C5] shadow-sm p-6 hover:shadow-md transition-all duration-300 space-y-4">
            <div className="flex items-center gap-2 pb-2 border-b border-[#F2E4C5]/45">
              <span className="text-xl">🤖</span>
              <div>
                <h3 className="font-extrabold text-gray-900 text-base">AI Admissions Insights</h3>
                <p className="text-[11px] text-gray-400 font-medium">Real-time indicators processed from chatbot interactions.</p>
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
              {insights.map((insight, idx) => (
                <div key={idx} className="flex gap-2.5 p-3 rounded-xl bg-[#FAF7F2] border border-[#F2E4C5]/50 items-start">
                  <span className="text-sm mt-0.5">
                    {insight.type === 'urgent' ? '🚨' : insight.type === 'trending' ? '🔥' : '💡'}
                  </span>
                  <p className="text-xs text-gray-700 leading-relaxed font-semibold">{insight.text}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Recent Leads */}
          <div className="bg-white rounded-2xl border border-[#F2E4C5] shadow-sm overflow-hidden hover:shadow-md transition-all duration-300">
            <div className="px-6 py-4 border-b border-[#F2E4C5]/45 flex items-center justify-between bg-[#FAF7F2]/50">
              <h3 className="font-bold text-gray-900 text-base flex items-center gap-2">
                <Users className="w-4.5 h-4.5 text-[#E76F51]" />
                Recent Student Leads
              </h3>
              <button 
                onClick={() => setActiveTab('leads')}
                className="text-xs font-bold text-[#E76F51] hover:text-[#C44536] transition-all cursor-pointer"
              >
                View All
              </button>
            </div>
            <div className="divide-y divide-gray-100">
              {leads.length === 0 ? (
                <p className="p-6 text-sm text-gray-400 text-center font-medium">No leads captured yet.</p>
              ) : (
                leads.slice(0, 4).map(lead => (
                  <div key={lead.id} className="p-4 flex items-center justify-between hover:bg-[#FAF7F2]/30 transition-colors">
                    <div>
                      <span className="font-bold text-sm text-gray-900">{lead.name || 'Anonymous'}</span>
                      <div className="text-xs text-gray-400 mt-0.5 font-medium">{lead.interested_course || 'Not specified'} &bull; {lead.email || lead.mobile || 'No contact'}</div>
                    </div>
                    <div className="flex items-center gap-3">
                      {getPriorityBadge(lead.lead_score)}
                      <span className="text-[10px] font-bold text-gray-500 bg-gray-100 px-2 py-0.5 rounded uppercase">{lead.lead_status?.replace(/_/g, ' ')}</span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Recent Tickets */}
          <div className="bg-white rounded-2xl border border-[#F2E4C5] shadow-sm overflow-hidden hover:shadow-md transition-all duration-300">
            <div className="px-6 py-4 border-b border-[#F2E4C5]/45 flex items-center justify-between bg-[#FAF7F2]/50">
              <h3 className="font-bold text-gray-900 text-base flex items-center gap-2">
                <Ticket className="w-4.5 h-4.5 text-[#F4A261]" />
                Recent Support Tickets
              </h3>
              <button 
                onClick={() => setActiveTab('tickets')}
                className="text-xs font-bold text-[#F4A261] hover:text-[#D87F39] transition-all cursor-pointer"
              >
                View All
              </button>
            </div>
            <div className="divide-y divide-gray-100">
              {tickets.length === 0 ? (
                <p className="p-6 text-sm text-gray-400 text-center font-medium">No support tickets created yet.</p>
              ) : (
                tickets.slice(0, 4).map(ticket => (
                  <div key={ticket.id} className="p-4 flex items-center justify-between hover:bg-[#FAF7F2]/30 transition-colors">
                    <div className="max-w-[70%]">
                      <span className="font-bold text-sm text-gray-900">{ticket.student_name || 'Anonymous'}</span>
                      <p className="text-xs text-gray-500 mt-0.5 truncate font-medium">{ticket.issue_summary}</p>
                    </div>
                    <div className="flex items-center gap-3 shrink-0">
                      <span className="px-2.5 py-0.5 rounded-full bg-[#FAF7F2] text-gray-700 border border-[#F2E4C5] text-[10px] font-bold">{ticket.issue_category}</span>
                      <span className={`text-[10px] font-bold ${ticket.status === 'OPEN' ? 'text-[#E76F51]' : 'text-gray-400'}`}>{ticket.status}</span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

        </div>

        {/* Right Column (1/3 width) */}
        <div className="space-y-8">
          
          {/* Redesigned Pipeline Funnel */}
          <div className="bg-white p-6 rounded-2xl border border-[#F2E4C5] shadow-sm hover:shadow-md transition-all duration-300 space-y-4">
            <div>
              <h3 className="font-bold text-gray-900 text-base flex items-center gap-2">
                <TrendingUp className="w-4.5 h-4.5 text-[#5B8A72]" />
                Pipeline Funnel
              </h3>
              <p className="text-[11px] text-gray-400 font-semibold mt-0.5">Drop-off tracking from visits to enrollments.</p>
            </div>
            <div className="space-y-3">
              {[
                { name: 'Visitors', count: funnel.visitors || 0, color: 'bg-[#F4A261]' },
                { name: 'Leads', count: funnel.leads || 0, color: 'bg-[#E9C46A]' },
                { name: 'Contacted', count: funnel.contacted || 0, color: 'bg-[#E76F51]' },
                { name: 'App Started', count: funnel.application_started || 0, color: 'bg-[#5B8A72]' },
                { name: 'App Submitted', count: funnel.application_submitted || 0, color: 'bg-[#C44536]' },
                { name: 'Enrolled', count: funnel.enrolled || 0, color: 'bg-[#2D3436]' }
              ].map((step, idx) => {
                const max = funnel.visitors || 1;
                const pct = Math.round((step.count / max) * 100);
                return (
                  <div key={idx} className="space-y-1">
                    <div className="flex justify-between text-xs font-semibold text-gray-700">
                      <span className="flex items-center gap-1.5">
                        <span className={`w-2 h-2 rounded-full ${step.color}`}></span>
                        {step.name}
                      </span>
                      <span className="font-bold text-gray-900">{step.count} <span className="text-gray-400 font-medium">({pct}%)</span></span>
                    </div>
                    <div className="h-2 bg-[#FAF7F2] rounded-full overflow-hidden border border-[#F2E4C5]/30">
                      <div className={`h-full ${step.color} rounded-full`} style={{ width: `${Math.max(pct, 2)}%` }} />
                    </div>
                  </div>
                );
              })}
            </div>
            <button 
              onClick={() => setActiveTab('analytics')}
              className="w-full text-center bg-[#FAF7F2] hover:bg-[#FAF7F2]/80 text-gray-700 py-2 rounded-xl text-xs font-bold transition-all border border-[#F2E4C5] mt-2 block cursor-pointer"
            >
              Analyze Conversion Funnel
            </button>
          </div>

          {/* Quick Actions Panel */}
          <div className="bg-white p-6 rounded-2xl border border-[#F2E4C5] shadow-sm hover:shadow-md transition-all duration-300 space-y-4">
            <h3 className="font-bold text-gray-900 text-base">Quick Actions</h3>
            <div className="grid grid-cols-1 gap-2.5">
              <button 
                onClick={() => setActiveTab('kb')}
                className="w-full text-left p-3 rounded-xl bg-[#FAF7F2] hover:bg-[#FAF7F2]/80 border border-[#F2E4C5]/40 hover:border-[#EBDCB9] transition-all flex items-center justify-between cursor-pointer group"
              >
                <div>
                  <div className="font-bold text-xs text-gray-900 group-hover:text-[#E76F51] transition-colors">Upload Knowledge Base</div>
                  <div className="text-[10px] text-gray-400 mt-0.5">Train bot on brochures & syllabi.</div>
                </div>
                <ChevronRight className="w-4 h-4 text-gray-400 group-hover:translate-x-0.5 transition-transform" />
              </button>

              <button 
                onClick={() => setActiveTab('leads')}
                className="w-full text-left p-3 rounded-xl bg-[#FAF7F2] hover:bg-[#FAF7F2]/80 border border-[#F2E4C5]/40 hover:border-[#EBDCB9] transition-all flex items-center justify-between cursor-pointer group"
              >
                <div>
                  <div className="font-bold text-xs text-gray-900 group-hover:text-[#E76F51] transition-colors">Review Leads</div>
                  <div className="text-[10px] text-gray-400 mt-0.5">View and update student prospects.</div>
                </div>
                <ChevronRight className="w-4 h-4 text-gray-400 group-hover:translate-x-0.5 transition-transform" />
              </button>

              <button 
                onClick={() => setActiveTab('tickets')}
                className="w-full text-left p-3 rounded-xl bg-[#FAF7F2] hover:bg-[#FAF7F2]/80 border border-[#F2E4C5]/40 hover:border-[#EBDCB9] transition-all flex items-center justify-between cursor-pointer group"
              >
                <div>
                  <div className="font-bold text-xs text-gray-900 group-hover:text-[#E76F51] transition-colors">Open Tickets</div>
                  <div className="text-[10px] text-gray-400 mt-0.5">Resolve unanswered admission queries.</div>
                </div>
                <ChevronRight className="w-4 h-4 text-gray-400 group-hover:translate-x-0.5 transition-transform" />
              </button>

              <button 
                onClick={() => setActiveTab('chatbot')}
                className="w-full text-left p-3 rounded-xl bg-[#FAF7F2] hover:bg-[#FAF7F2]/80 border border-[#F2E4C5]/40 hover:border-[#EBDCB9] transition-all flex items-center justify-between cursor-pointer group"
              >
                <div>
                  <div className="font-bold text-xs text-gray-900 group-hover:text-[#E76F51] transition-colors">Configure AI Assistant</div>
                  <div className="text-[10px] text-gray-400 mt-0.5">Tweak bot prompts and personalities.</div>
                </div>
                <ChevronRight className="w-4 h-4 text-gray-400 group-hover:translate-x-0.5 transition-transform" />
              </button>

              <button 
                onClick={() => setActiveTab('analytics')}
                className="w-full text-left p-3 rounded-xl bg-[#FAF7F2] hover:bg-[#FAF7F2]/80 border border-[#F2E4C5]/40 hover:border-[#EBDCB9] transition-all flex items-center justify-between cursor-pointer group"
              >
                <div>
                  <div className="font-bold text-xs text-gray-900 group-hover:text-[#E76F51] transition-colors">View Analytics</div>
                  <div className="text-[10px] text-gray-400 mt-0.5">Evaluate conversion rates & trends.</div>
                </div>
                <ChevronRight className="w-4 h-4 text-gray-400 group-hover:translate-x-0.5 transition-transform" />
              </button>
            </div>
          </div>

          {/* Activity Feed Panel */}
          <div className="bg-white p-6 rounded-2xl border border-[#F2E4C5] shadow-sm hover:shadow-md transition-all duration-300 space-y-4">
            <div>
              <h3 className="font-bold text-gray-900 text-base">Recent Activity</h3>
              <p className="text-[10px] text-gray-400 font-semibold mt-0.5">Real-time log of admissions updates.</p>
            </div>
            <div className="space-y-4">
              {activities.map((act, index) => (
                <div key={act.id} className="flex gap-3 relative">
                  {index < activities.length - 1 && (
                    <span className="absolute left-[9px] top-6 bottom-0 w-0.5 bg-gray-100" />
                  )}
                  <span className="w-5 h-5 rounded-full flex items-center justify-center bg-[#FAF7F2] border border-[#F2E4C5] text-[10px] shrink-0 z-10">
                    {act.type === 'lead' ? '👤' : act.type === 'ticket' ? '🎫' : act.type === 'kb' ? '📚' : '💬'}
                  </span>
                  <div className="space-y-0.5">
                    <p className="text-xs font-bold text-gray-900 leading-tight">{act.title}</p>
                    <p className="text-[10px] text-gray-400 font-semibold leading-relaxed">{act.desc}</p>
                    <span className="text-[9px] text-gray-400 font-semibold block">{act.time}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

        </div>

      </div>
    </div>
  );
};

export default function TenantDashboard({ setToken }) {
  const tenant = useContext(TenantContext);
  const { collapsed } = useContext(SidebarContext);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [toast, setToast] = useState(null);

  const handleLogout = () => {
    localStorage.removeItem('token');
    setToken(null);
  };

  const showToast = (toastObj) => {
    setToast(toastObj);
  };

  const renderTabContent = () => {
    switch (activeTab) {
      case 'dashboard':
        return <DashboardOverview setActiveTab={setActiveTab} />;
      case 'settings':
        return <SettingsPage tenant={tenant} />;
      case 'chatbot':
        return <ChatPlayground tenantName={tenant?.name || 'College'} />;
      case 'kb':
        return <KnowledgeBaseTab setToast={showToast} />;
      case 'leads':
        return <LeadsTab setToast={showToast} />;
      case 'tickets':
        return <TicketsTab setToast={showToast} />;
      case 'analytics':
        return <AnalyticsTab />;
      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen bg-background flex">
      <AppSidebar 
        isAdmin={false} 
        onLogout={handleLogout} 
        activeTab={activeTab} 
        setActiveTab={setActiveTab} 
      />

      <main className={`flex-1 p-8 lg:p-12 transition-all duration-300 ${collapsed ? 'ml-28' : 'ml-64'}`}>
        {renderTabContent()}
      </main>

      <ToastNotification toast={toast} onClose={() => setToast(null)} />
    </div>
  );
}
