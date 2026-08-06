import React from 'react';
import { Bot, Sparkles } from 'lucide-react';

export const CardSkeleton = () => (
  <div className="bg-white rounded-2xl p-6 border border-gray-200/80 shadow-xs animate-pulse space-y-4">
    <div className="flex items-center justify-between">
      <div className="h-4 bg-gray-200 rounded-md w-28"></div>
      <div className="w-10 h-10 bg-gray-100 rounded-xl"></div>
    </div>
    <div className="h-8 bg-gray-200 rounded-md w-20"></div>
    <div className="h-3 bg-gray-100 rounded-md w-36"></div>
  </div>
);

export const TableSkeleton = () => (
  <div className="bg-white rounded-2xl border border-gray-200/80 p-4 space-y-3 animate-pulse">
    <div className="h-5 bg-gray-200 rounded-md w-full"></div>
    <div className="h-10 bg-gray-100 rounded-lg w-full"></div>
    <div className="h-10 bg-gray-100 rounded-lg w-full"></div>
    <div className="h-10 bg-gray-100 rounded-lg w-full"></div>
  </div>
);

export const ThinkingIndicator = ({ primaryColor }) => (
  <div className="flex gap-3 max-w-[80%] animate-in fade-in duration-300">
    <div 
      className="w-8 h-8 rounded-xl text-white flex items-center justify-center shadow-xs shrink-0"
      style={{ backgroundColor: primaryColor || '#E76F51' }}
    >
      <Bot className="w-4.5 h-4.5" />
    </div>
    <div className="bg-white border border-gray-200 rounded-2xl rounded-tl-xs px-4 py-3 shadow-xs space-y-2">
      <div className="flex items-center gap-2 text-xs font-semibold text-indigo-600">
        <Sparkles className="w-3.5 h-3.5 animate-spin" />
        <span>Aura is thinking & querying college knowledge base...</span>
      </div>
      <div className="flex items-center gap-1.5 pt-1">
        <span className="w-2 h-2 rounded-full bg-indigo-500 animate-bounce"></span>
        <span className="w-2 h-2 rounded-full bg-indigo-500 animate-bounce [animation-delay:0.2s]"></span>
        <span className="w-2 h-2 rounded-full bg-indigo-500 animate-bounce [animation-delay:0.4s]"></span>
      </div>
    </div>
  </div>
);
