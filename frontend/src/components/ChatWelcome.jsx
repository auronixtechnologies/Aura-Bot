import React, { useContext } from 'react';
import { TenantContext } from './TenantResolver';
import { 
  Sparkles, 
  GraduationCap, 
  BookOpen, 
  DollarSign, 
  Award, 
  Home, 
  Briefcase, 
  ArrowRight,
  Bot
} from 'lucide-react';

const ChatWelcome = ({ onStart, onSelectSuggestion }) => {
  const tenant = useContext(TenantContext);
  const tenantName = tenant?.name || 'Study World College of Engineering';
  const logoUrl = tenant?.logo_url;
  const primaryColor = tenant?.primary_color || '#E76F51';

  const capabilities = [
    { icon: GraduationCap, text: 'Admissions' },
    { icon: BookOpen, text: 'Courses' },
    { icon: DollarSign, text: 'Fees' },
    { icon: Award, text: 'Scholarships' },
    { icon: Home, text: 'Hostel' },
    { icon: Briefcase, text: 'Placements' },
  ];

  const suggestionChips = [
    '• Admission Process',
    '• Fee Structure',
    '• Hostel Facilities',
    '• Courses Offered',
    '• Scholarships'
  ];

  return (
    <div className="flex flex-col items-center justify-center min-h-[480px] p-6 text-center animate-in fade-in zoom-in-95 duration-500">
      {/* College Logo / Avatar Badge */}
      <div className="relative mb-6">
        {logoUrl ? (
          <img
            src={logoUrl}
            alt={tenantName}
            className="w-20 h-20 rounded-2xl object-contain bg-white p-2 shadow-lg ring-4 ring-indigo-50 border border-gray-100"
          />
        ) : (
          <div 
            className="w-20 h-20 rounded-2xl flex items-center justify-center shadow-lg ring-4 ring-indigo-50 text-white font-bold text-2xl"
            style={{ backgroundColor: primaryColor }}
          >
            <Bot className="w-10 h-10" />
          </div>
        )}
        <div className="absolute -bottom-1 -right-1 bg-emerald-500 w-5 h-5 rounded-full ring-2 ring-white flex items-center justify-center">
          <Sparkles className="w-3 h-3 text-white" />
        </div>
      </div>

      {/* Greeting Title & Subtitle */}
      <div className="max-w-md space-y-2 mb-6">
        <h2 className="text-2xl sm:text-3xl font-extrabold text-gray-900 tracking-tight flex items-center justify-center gap-2">
          <Sparkles className="w-6 h-6 text-indigo-600" />
          <span>Welcome to</span>
        </h2>
        <h3 className="text-xl sm:text-2xl font-black text-indigo-900">
          {tenantName}
        </h3>
        <p className="text-sm font-semibold text-indigo-600/90 pt-1 flex items-center justify-center gap-1.5">
          <Sparkles className="w-4 h-4 text-amber-500 animate-pulse" />
          I'm <strong>Aura</strong>, your AI Admission Assistant.
        </p>
      </div>

      {/* Capabilities List Grid */}
      <div className="bg-white/80 backdrop-blur-sm border border-indigo-100/80 rounded-2xl p-4 shadow-sm max-w-lg w-full mb-6 text-left">
        <p className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-3 px-1">
          I can help you with:
        </p>
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
          {capabilities.map((cap, idx) => {
            const Icon = cap.icon;
            return (
              <div 
                key={idx}
                className="flex items-center gap-2 p-2 rounded-xl bg-indigo-50/50 border border-indigo-50 text-gray-800 text-xs font-semibold hover:bg-indigo-50 transition-colors"
              >
                <Icon className="w-4 h-4 text-indigo-600 shrink-0" />
                <span>{cap.text}</span>
              </div>
            );
          })}
        </div>
      </div>

      {/* Suggestion Chips */}
      <div className="max-w-lg w-full mb-8">
        <p className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3 text-center">
          Quick Suggestions
        </p>
        <div className="flex flex-wrap items-center justify-center gap-2">
          {suggestionChips.map((chip, idx) => (
            <button
              key={idx}
              onClick={() => onSelectSuggestion(chip.replace(/^•\s*/, ''))}
              className="px-3.5 py-1.5 bg-white hover:bg-indigo-600 hover:text-white text-gray-700 text-xs font-medium rounded-full border border-gray-200 shadow-xs transition-all duration-200 active:scale-95 cursor-pointer hover:shadow-md hover:-translate-y-0.5 flex items-center gap-1.5"
            >
              <span>{chip}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Start Conversation Button */}
      <button
        onClick={onStart}
        className="px-6 py-3 text-white font-bold rounded-2xl text-sm shadow-md hover:shadow-lg transition-all duration-200 active:scale-95 cursor-pointer flex items-center gap-2 group hover:-translate-y-0.5"
        style={{ backgroundColor: primaryColor }}
      >
        <span>Start Conversation</span>
        <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
      </button>
    </div>
  );
};

export default ChatWelcome;
