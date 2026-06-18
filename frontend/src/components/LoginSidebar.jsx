import React from 'react';
import { Building2, ShieldCheck, Home, ArrowRightLeft } from 'lucide-react';

export default function LoginSidebar({ currentPortal }) {
  const isAdmin = currentPortal === 'admin';
  const rootUrl = `http://localhost:5173`;

  return (
    <div className="fixed left-0 top-0 h-full w-20 hover:w-64 bg-white/80 backdrop-blur-md border-r border-gray-200 transition-all duration-300 z-50 group flex flex-col items-center py-8 gap-8 shadow-xl">
      <div className="flex items-center gap-3 px-4 w-full">
        <div className="bg-blue-600 p-2 rounded-xl text-white">
          <ArrowRightLeft className="h-6 w-6" />
        </div>
        <span className="font-bold text-gray-900 opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap">
          Portal Switcher
        </span>
      </div>

      <div className="flex flex-col gap-4 w-full px-2">
        {/* Admin Portal Link */}
        <a 
          href={rootUrl}
          className={`flex items-center gap-4 p-3 rounded-xl transition-all ${
            isAdmin 
              ? 'bg-blue-50 text-blue-600 shadow-sm ring-1 ring-blue-100' 
              : 'text-gray-500 hover:bg-gray-50 hover:text-gray-900'
          }`}
        >
          <ShieldCheck className="h-6 w-6 shrink-0" />
          <span className={`font-medium opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap ${isAdmin ? 'text-blue-700' : ''}`}>
            Admin Portal
          </span>
        </a>

        {/* Tenant Portal Link (Assuming we might want to jump back to root or a specific one) */}
        <button 
          onClick={() => {
            const college = prompt("Enter college subdomain (e.g., swehg):");
            if (college) window.location.href = `http://${college}.localhost:5173`;
          }}
          className={`flex items-center gap-4 p-3 rounded-xl transition-all ${
            !isAdmin 
              ? 'bg-indigo-50 text-indigo-600 shadow-sm ring-1 ring-indigo-100' 
              : 'text-gray-500 hover:bg-gray-50 hover:text-gray-900'
          }`}
        >
          <Building2 className="h-6 w-6 shrink-0" />
          <span className={`font-medium opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap ${!isAdmin ? 'text-indigo-700' : ''}`}>
            College Portal
          </span>
        </button>
      </div>

      <div className="mt-auto w-full px-2">
        <div className="p-4 rounded-2xl bg-gray-50 border border-gray-100 opacity-0 group-hover:opacity-100 transition-opacity duration-300">
          <p className="text-xs text-gray-500 leading-relaxed">
            Switch between the **Global Admin** and individual **College Environments**.
          </p>
        </div>
      </div>
    </div>
  );
}
