import React, { useEffect } from 'react';
import { CheckCircle2, AlertTriangle, XCircle, Info, X } from 'lucide-react';

const ToastNotification = ({ toast, onClose }) => {
  if (!toast) return null;

  const { type = 'success', message, title, duration = 4000 } = toast;

  useEffect(() => {
    if (duration) {
      const timer = setTimeout(() => {
        onClose();
      }, duration);
      return () => clearTimeout(timer);
    }
  }, [toast, duration, onClose]);

  const variants = {
    success: {
      bg: 'bg-emerald-950/90 border-emerald-800 text-emerald-100',
      icon: CheckCircle2,
      iconColor: 'text-emerald-400',
    },
    error: {
      bg: 'bg-rose-950/90 border-rose-800 text-rose-100',
      icon: XCircle,
      iconColor: 'text-rose-400',
    },
    warning: {
      bg: 'bg-amber-950/90 border-amber-800 text-amber-100',
      icon: AlertTriangle,
      iconColor: 'text-amber-400',
    },
    info: {
      bg: 'bg-slate-900/90 border-slate-800 text-slate-100',
      icon: Info,
      iconColor: 'text-indigo-400',
    },
  };

  const style = variants[type] || variants.success;
  const Icon = style.icon;

  return (
    <div className="fixed bottom-6 right-6 z-50 animate-in slide-in-from-bottom-5 duration-300">
      <div className={`max-w-sm w-full p-4 rounded-2xl border shadow-xl backdrop-blur-md flex items-start gap-3 ${style.bg}`}>
        <Icon className={`w-5 h-5 shrink-0 mt-0.5 ${style.iconColor}`} />
        <div className="flex-1 min-w-0">
          {title && <h4 className="text-xs font-bold tracking-tight mb-0.5">{title}</h4>}
          <p className="text-xs font-medium text-white/90 leading-relaxed truncate-2-lines">{message}</p>
        </div>
        <button
          onClick={onClose}
          className="text-white/60 hover:text-white p-1 rounded-lg transition-colors cursor-pointer"
        >
          <X className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
};

export default ToastNotification;
