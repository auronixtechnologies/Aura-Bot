import React, { useContext } from 'react';
import { 
  LayoutDashboard, 
  Building2, 
  Users, 
  MessageSquare, 
  Database, 
  Settings, 
  LogOut, 
  ChevronRight,
  ChevronLeft,
  ShieldCheck,
  Ticket,
  BarChart3
} from 'lucide-react';
import { SidebarContext } from './TenantResolver';

export default function AppSidebar({ isAdmin, onLogout, activeTab, setActiveTab }) {
  const { collapsed, toggleCollapsed } = useContext(SidebarContext);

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
    <div className={`fixed left-0 bg-white flex flex-col z-40 transition-all duration-300 ${
      collapsed 
        ? 'w-20 h-[calc(100vh-2rem)] top-4 ml-4 rounded-3xl border border-gray-200/60 shadow-md' 
        : 'w-64 h-full top-0 border-r border-gray-200 shadow-sm'
    }`}>
      
      {/* Collapse Toggle Button */}
      <button 
        onClick={toggleCollapsed} 
        className="absolute -right-3 top-6 w-6 h-6 rounded-full bg-white border border-gray-200 flex items-center justify-center shadow-sm text-gray-500 hover:text-gray-700 hover:shadow-md transition-all cursor-pointer z-50"
        title={collapsed ? "Expand Sidebar" : "Collapse Sidebar"}
      >
        {collapsed ? <ChevronRight className="h-3.5 w-3.5" /> : <ChevronLeft className="h-3.5 w-3.5" />}
      </button>

      {/* Header */}
      <div className="p-4 border-b border-gray-50 flex justify-center">
        <div className="flex items-center gap-3 w-full justify-start overflow-hidden">
          <div className={`p-2 rounded-xl text-white shrink-0 ${isAdmin ? 'bg-blue-600' : 'bg-indigo-600'}`}>
            {isAdmin ? <ShieldCheck className="h-6 w-6" /> : <Building2 className="h-6 w-6" />}
          </div>
          {!collapsed && (
            <div className="transition-all duration-300 opacity-100 whitespace-nowrap">
              <h1 className="font-bold text-gray-900 leading-tight">College AI</h1>
              <p className="text-xs text-gray-500 font-medium">{isAdmin ? 'Superadmin' : 'College Portal'}</p>
            </div>
          )}
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-3 space-y-2 overflow-y-auto">
        {menuItems.map((item) => {
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => setActiveTab && setActiveTab(item.id)}
              title={collapsed ? item.label : undefined}
              className={`w-full flex items-center p-3 rounded-xl transition-all duration-200 group ${
                collapsed ? 'justify-center' : 'justify-between'
              } ${
                isActive 
                  ? (isAdmin 
                      ? 'bg-blue-50 text-blue-700 font-bold shadow-sm border border-blue-100/55' 
                      : 'bg-indigo-50 text-indigo-700 font-bold shadow-sm border border-indigo-100/55')
                  : 'text-gray-500 hover:bg-gray-50 hover:text-gray-900 border border-transparent'
              }`}
            >
              <div className="flex items-center gap-3">
                <item.icon className={`h-5 w-5 shrink-0 ${isActive ? (isAdmin ? 'text-blue-600' : 'text-indigo-600') : 'text-gray-400 group-hover:text-gray-600'}`} />
                {!collapsed && <span className="whitespace-nowrap transition-all duration-300 opacity-100 text-sm font-semibold">{item.label}</span>}
              </div>
              {!collapsed && isActive && <ChevronRight className="h-4 w-4 shrink-0" />}
            </button>
          );
        })}
      </nav>

      {/* Footer / Logout */}
      <div className="p-3 border-t border-gray-50">
        <button 
          onClick={onLogout}
          title={collapsed ? "Sign Out" : undefined}
          className={`w-full flex items-center p-3 rounded-xl text-red-500 hover:bg-red-50 transition-colors duration-200 font-medium ${
            collapsed ? 'justify-center' : 'gap-3'
          }`}
        >
          <LogOut className="h-5 w-5 shrink-0" />
          {!collapsed && <span className="text-sm font-semibold whitespace-nowrap">Sign Out</span>}
        </button>
      </div>
    </div>
  );
}
