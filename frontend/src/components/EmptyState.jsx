import React from 'react';
import { 
  FileText, 
  Users, 
  Ticket, 
  BarChart3, 
  Plus, 
  Upload, 
  Sparkles,
  MessageSquare
} from 'lucide-react';

const emptyStateConfigs = {
  knowledge: {
    icon: FileText,
    title: 'No documents uploaded yet',
    description: 'Upload your institution prospectus, course catalogs, or fee charts to power AI responses.',
    actionLabel: 'Upload Document',
    actionIcon: Upload,
    color: 'emerald'
  },
  leads: {
    icon: Users,
    title: 'No student enquiries captured yet',
    description: 'Captured prospective student leads from AI chatbot conversations will appear here automatically.',
    actionLabel: null,
    color: 'amber'
  },
  tickets: {
    icon: Ticket,
    title: 'No support requests yet',
    description: 'Escalated student support inquiries and manual callback requests will be queued here.',
    actionLabel: null,
    color: 'indigo'
  },
  analytics: {
    icon: BarChart3,
    title: 'No analytics data available yet',
    description: 'Start interacting with the AI chatbot to generate visitor trends and topic insights.',
    actionLabel: null,
    color: 'sky'
  },
  chat: {
    icon: MessageSquare,
    title: 'No active chat selected',
    description: 'Select a conversation from the sidebar or start a new inquiry.',
    actionLabel: null,
    color: 'violet'
  }
};

const EmptyState = ({ type = 'knowledge', onAction }) => {
  const config = emptyStateConfigs[type] || emptyStateConfigs.knowledge;
  const Icon = config.icon;
  const ActionIcon = config.actionIcon;

  return (
    <div className="flex flex-col items-center justify-center p-12 text-center bg-white rounded-2xl border border-dashed border-gray-200 shadow-xs max-w-md mx-auto my-6 animate-in fade-in zoom-in-95 duration-300">
      <div className="w-16 h-16 rounded-2xl bg-indigo-50 text-indigo-600 flex items-center justify-center mb-4 shadow-inner ring-4 ring-indigo-50/50">
        <Icon className="w-8 h-8" />
      </div>

      <h3 className="text-lg font-bold text-gray-900 tracking-tight mb-1">
        {config.title}
      </h3>
      <p className="text-xs text-gray-500 font-medium leading-relaxed mb-6 max-w-xs">
        {config.description}
      </p>

      {config.actionLabel && onAction && (
        <button
          onClick={onAction}
          className="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold shadow-sm active:scale-95 transition-all duration-200 cursor-pointer flex items-center gap-2"
        >
          {ActionIcon && <ActionIcon className="w-4 h-4" />}
          <span>{config.actionLabel}</span>
        </button>
      )}
    </div>
  );
};

export default EmptyState;
