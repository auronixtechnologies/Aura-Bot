import { 
  LayoutDashboard, 
  Building2, 
  Users, 
  MessageSquare, 
  Database, 
  Settings, 
  LogOut, 
  ChevronRight,
  ShieldCheck,
  Ticket,
  BarChart3
} from 'lucide-react';

export default function AppSidebar({ isAdmin, onLogout, activeTab, setActiveTab }) {
  const menuItems = isAdmin ? [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'active', label: 'Active Colleges', icon: Building2 },
    { id: 'inactive', label: 'Deactivated', icon: Database },
    { id: 'users', label: 'Platform Users', icon: Users },
  ] : [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'leads', label: 'Lead Management', icon: Users },
    { id: 'tickets', label: 'Ticket Management', icon: Ticket },
    { id: 'analytics', label: 'Analytics', icon: BarChart3 },
    { id: 'chatbot', label: 'Chatbot Config', icon: MessageSquare },
    { id: 'kb', label: 'Knowledge Base', icon: Database },
    { id: 'settings', label: 'Settings', icon: Settings },
  ];

  return (
    <div className="fixed left-0 top-0 h-full w-64 bg-white border-r border-gray-200 shadow-sm flex flex-col z-40">
      {/* Header */}
      <div className="p-6 border-b border-gray-50">
        <div className="flex items-center gap-3">
          <div className={`p-2 rounded-xl text-white ${isAdmin ? 'bg-blue-600' : 'bg-indigo-600'}`}>
            {isAdmin ? <ShieldCheck className="h-6 w-6" /> : <Building2 className="h-6 w-6" />}
          </div>
          <div>
            <h1 className="font-bold text-gray-900 leading-tight">College AI</h1>
            <p className="text-xs text-gray-500 font-medium">{isAdmin ? 'Superadmin' : 'College Portal'}</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
        {menuItems.map((item) => (
          <button
            key={item.id}
            onClick={() => setActiveTab && setActiveTab(item.id)}
            className={`w-full flex items-center justify-between p-3 rounded-xl transition-all duration-200 group ${
              activeTab === item.id 
                ? (isAdmin ? 'bg-blue-50 text-blue-700 font-bold shadow-sm' : 'bg-indigo-50 text-indigo-700 font-bold shadow-sm')
                : 'text-gray-500 hover:bg-gray-50 hover:text-gray-900'
            }`}
          >
            <div className="flex items-center gap-3">
              <item.icon className={`h-5 w-5 ${activeTab === item.id ? (isAdmin ? 'text-blue-600' : 'text-indigo-600') : 'text-gray-400 group-hover:text-gray-600'}`} />
              <span>{item.label}</span>
            </div>
            {activeTab === item.id && <ChevronRight className="h-4 w-4" />}
          </button>
        ))}
      </nav>

      {/* Footer / Logout */}
      <div className="p-4 border-t border-gray-50">
        <button 
          onClick={onLogout}
          className="w-full flex items-center gap-3 p-3 rounded-xl text-red-500 hover:bg-red-50 transition-colors duration-200 font-medium"
        >
          <LogOut className="h-5 w-5" />
          <span>Sign Out</span>
        </button>
      </div>
    </div>
  );
}
