import React, { useState } from 'react';
import { 
  Bot, 
  User, 
  Copy, 
  Check, 
  ThumbsUp, 
  ThumbsDown, 
  RotateCcw,
  Sparkles,
  BookOpen
} from 'lucide-react';

const formatTimestamp = (date) => {
  if (!date) return '';
  const d = new Date(date);
  return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
};

const renderInlineFormatting = (text, isUser = false) => {
  if (!text) return null;
  const brSplit = text.split(/<br\s*\/?>/i);
  return brSplit.map((segment, sIdx) => {
    const parts = segment.split('**');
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

    return (
      <React.Fragment key={sIdx}>
        {sIdx > 0 && <br />}
        {processed}
      </React.Fragment>
    );
  });
};

const renderFormattedText = (text, isUser = false) => {
  if (!text) return null;
  const lines = text.split('\n');

  const elements = [];
  
  const flushTable = (tableLines, tableKey) => {
    if (!tableLines || tableLines.length === 0) return null;
    
    // Filter out delimiter lines like |---|---|
    const validLines = tableLines.filter(l => !l.trim().match(/^\|?\s*:?-+:?\s*(\|?\s*:?-+:?\s*)*\|?$/));
    if (validLines.length === 0) return null;

    const parseRow = (line) => {
      const trimmed = line.trim();
      let cells = trimmed.split('|');
      if (cells[0] === '') cells.shift();
      if (cells[cells.length - 1] === '') cells.pop();
      return cells.map(c => c.trim());
    };

    const headerCells = parseRow(validLines[0]);
    const bodyRows = validLines.slice(1).map(parseRow);

    return (
      <div key={tableKey} className="my-3 overflow-x-auto rounded-xl border border-gray-200 shadow-2xs bg-white max-w-full">
        <table className="w-full text-left text-xs border-collapse min-w-[320px]">
          {headerCells.length > 0 && (
            <thead>
              <tr className="bg-gray-100/90 border-b border-gray-200 text-gray-900 font-bold uppercase tracking-wider">
                {headerCells.map((cell, cIdx) => (
                  <th key={cIdx} className="px-3.5 py-2.5 font-bold border-r last:border-r-0 border-gray-200">
                    {renderInlineFormatting(cell, isUser)}
                  </th>
                ))}
              </tr>
            </thead>
          )}
          <tbody className="divide-y divide-gray-100 text-gray-800">
            {bodyRows.map((row, rIdx) => (
              <tr key={rIdx} className={rIdx % 2 === 0 ? 'bg-white' : 'bg-gray-50/50 hover:bg-gray-100/50 transition-colors'}>
                {row.map((cell, cIdx) => (
                  <td key={cIdx} className="px-3.5 py-2.5 border-r last:border-r-0 border-gray-100 font-medium leading-relaxed align-top">
                    {renderInlineFormatting(cell, isUser)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  };

  let idx = 0;
  while (idx < lines.length) {
    const line = lines[idx];
    const trimmed = line.trim();

    // Table row detection
    if (trimmed.startsWith('|')) {
      const tableLines = [];
      while (idx < lines.length && lines[idx].trim().startsWith('|')) {
        tableLines.push(lines[idx]);
        idx++;
      }
      elements.push(flushTable(tableLines, `table-${idx}`));
      continue;
    }

    if (!trimmed) {
      elements.push(<div key={`blank-${idx}`} className="h-2" />);
      idx++;
      continue;
    }

    // Horizontal Rule
    if (trimmed === '---' || trimmed === '***' || trimmed === '___') {
      elements.push(<hr key={`hr-${idx}`} className="my-3 border-gray-200/80" />);
      idx++;
      continue;
    }

    // Headings
    if (trimmed.startsWith('####')) {
      const headingText = trimmed.replace(/^#{4}\s*/, '');
      elements.push(
        <h4 key={`h4-${idx}`} className={`font-bold text-sm mt-3 mb-1 ${isUser ? 'text-white' : 'text-gray-900'}`}>
          {renderInlineFormatting(headingText, isUser)}
        </h4>
      );
      idx++;
      continue;
    }

    if (trimmed.startsWith('###')) {
      const headingText = trimmed.replace(/^#{3}\s*/, '');
      elements.push(
        <h3 key={`h3-${idx}`} className={`font-extrabold text-base mt-4 mb-1.5 ${isUser ? 'text-white' : 'text-gray-900'}`}>
          {renderInlineFormatting(headingText, isUser)}
        </h3>
      );
      idx++;
      continue;
    }

    if (trimmed.startsWith('##')) {
      const headingText = trimmed.replace(/^#{2}\s*/, '');
      elements.push(
        <h2 key={`h2-${idx}`} className={`font-black text-lg mt-4 mb-2 ${isUser ? 'text-white' : 'text-gray-900'}`}>
          {renderInlineFormatting(headingText, isUser)}
        </h2>
      );
      idx++;
      continue;
    }

    // Bullet lists
    const isBullet = trimmed.startsWith('*') || trimmed.startsWith('-');
    if (isBullet) {
      const cleanBullet = trimmed.replace(/^[\*\-]\s+/, '');
      elements.push(
        <div key={`bullet-${idx}`} className="flex items-start gap-2 ml-3 my-1 animate-in fade-in duration-200">
          <span className={`w-1.5 h-1.5 rounded-full shrink-0 mt-2 ${isUser ? 'bg-white/80' : 'bg-indigo-500'}`}></span>
          <span className={`${isUser ? 'text-white/95' : 'text-slate-700'} text-sm leading-relaxed`}>
            {renderInlineFormatting(cleanBullet, isUser)}
          </span>
        </div>
      );
      idx++;
      continue;
    }

    // Numbered lists e.g. 1. 2.
    const numMatch = trimmed.match(/^(\d+)\.\s+(.*)/);
    if (numMatch) {
      elements.push(
        <div key={`num-${idx}`} className="flex items-start gap-2 ml-2 my-1 animate-in fade-in duration-200">
          <span className={`font-bold text-xs shrink-0 mt-0.5 ${isUser ? 'text-white/90' : 'text-indigo-600'}`}>{numMatch[1]}.</span>
          <span className={`${isUser ? 'text-white/95' : 'text-slate-700'} text-sm leading-relaxed`}>
            {renderInlineFormatting(numMatch[2], isUser)}
          </span>
        </div>
      );
      idx++;
      continue;
    }

    // Regular paragraph
    elements.push(
      <p key={`p-${idx}`} className={`text-sm leading-relaxed mb-2 last:mb-0 ${isUser ? 'text-white' : 'text-slate-700'}`}>
        {renderInlineFormatting(trimmed, isUser)}
      </p>
    );
    idx++;
  }

  return elements;
};

const ChatMessage = ({ 
  msg, 
  primaryColor, 
  logoUrl, 
  onSend, 
  sending,
  onRegenerate 
}) => {
  const isUser = msg.role === 'user';
  const [copied, setCopied] = useState(false);
  const [feedback, setFeedback] = useState(null); // 'up' | 'down' | null

  const handleCopy = () => {
    if (msg.message) {
      navigator.clipboard.writeText(msg.message);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const text = msg.message || '';

  return (
    <div className={`flex gap-3 max-w-[88%] ${isUser ? 'ml-auto flex-row-reverse' : ''} group animate-in fade-in slide-in-from-bottom-2 duration-300`}>
      {/* Avatar */}
      <div className="shrink-0">
        {isUser ? (
          <div className="w-8 h-8 rounded-xl bg-slate-800 text-white flex items-center justify-center shadow-xs">
            <User className="w-4 h-4" />
          </div>
        ) : logoUrl ? (
          <img 
            src={logoUrl} 
            alt="AI Bot" 
            className="w-8 h-8 rounded-xl object-contain bg-white p-0.5 border border-indigo-100 shadow-xs" 
          />
        ) : (
          <div 
            className="w-8 h-8 rounded-xl text-white flex items-center justify-center shadow-xs"
            style={{ backgroundColor: primaryColor || '#E76F51' }}
          >
            <Bot className="w-4.5 h-4.5" />
          </div>
        )}
      </div>

      {/* Bubble Container */}
      <div className="space-y-1 max-w-full">
        <div className="flex items-center gap-2 px-1">
          <span className="text-[11px] font-semibold text-gray-400">
            {isUser ? 'You' : 'Aura AI'}
          </span>
          <span className="text-[10px] text-gray-400">
            {formatTimestamp(msg.created_at)}
          </span>
        </div>

        <div
          className={`rounded-2xl px-4 py-3 shadow-xs ${
            isUser
              ? 'text-white rounded-tr-xs'
              : 'bg-white border border-gray-200/90 text-gray-800 rounded-tl-xs hover:border-gray-300 transition-colors'
          }`}
          style={isUser ? { backgroundColor: primaryColor || '#E76F51' } : {}}
        >
          {/* Main Formatted Text */}
          {renderFormattedText(text, isUser)}

          {/* Special Interactive Consent Requests */}
          {!isUser && text.includes("Would you like our admissions team to contact you?") && (
            <div className="flex flex-wrap gap-2 pt-3">
              <button
                onClick={() => onSend("Yes, please")}
                disabled={sending}
                className="px-3.5 py-1.5 text-white rounded-xl text-xs font-bold shadow-xs hover:opacity-95 active:scale-95 transition-all cursor-pointer disabled:opacity-50"
                style={{ backgroundColor: primaryColor || '#E76F51' }}
              >
                Yes, please
              </button>
              <button
                onClick={() => onSend("No, thanks")}
                disabled={sending}
                className="px-3.5 py-1.5 bg-gray-100 text-gray-700 rounded-xl text-xs font-bold hover:bg-gray-200 active:scale-95 transition-all cursor-pointer disabled:opacity-50"
              >
                No, thanks
              </button>
            </div>
          )}

          {/* Form Prompts (Name / Email / Phone Inputs) */}
          {!isUser && text.includes("Please enter your full name:") && (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const val = e.target.elements.nameVal.value.trim();
                if (val) {
                  onSend(val);
                  e.target.reset();
                }
              }}
              className="flex gap-2 pt-3"
            >
              <input
                name="nameVal"
                type="text"
                required
                placeholder="e.g. John Doe"
                className="bg-gray-50 border border-gray-200 rounded-xl px-3 py-1.5 text-xs focus:border-indigo-500 focus:outline-none transition-all flex-1 text-gray-900 font-semibold"
              />
              <button
                type="submit"
                disabled={sending}
                className="px-3 py-1.5 text-white rounded-xl text-xs font-bold hover:opacity-95 transition-all cursor-pointer active:scale-95"
                style={{ backgroundColor: primaryColor || '#E76F51' }}
              >
                Submit
              </button>
            </form>
          )}

          {!isUser && text.includes("Please enter your email address:") && (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const val = e.target.elements.emailVal.value.trim();
                if (val) {
                  onSend(val);
                  e.target.reset();
                }
              }}
              className="flex gap-2 pt-3"
            >
              <input
                name="emailVal"
                type="email"
                required
                placeholder="e.g. john@example.com"
                className="bg-gray-50 border border-gray-200 rounded-xl px-3 py-1.5 text-xs focus:border-indigo-500 focus:outline-none transition-all flex-1 text-gray-900 font-semibold"
              />
              <button
                type="submit"
                disabled={sending}
                className="px-3 py-1.5 text-white rounded-xl text-xs font-bold hover:opacity-95 transition-all cursor-pointer active:scale-95"
                style={{ backgroundColor: primaryColor || '#E76F51' }}
              >
                Submit
              </button>
            </form>
          )}

          {!isUser && text.includes("Please enter your mobile phone number:") && (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const val = e.target.elements.phoneVal.value.trim();
                if (val) {
                  onSend(val);
                  e.target.reset();
                }
              }}
              className="flex gap-2 pt-3"
            >
              <input
                name="phoneVal"
                type="tel"
                required
                placeholder="e.g. +91 98765 43210"
                className="bg-gray-50 border border-gray-200 rounded-xl px-3 py-1.5 text-xs focus:border-indigo-500 focus:outline-none transition-all flex-1 text-gray-900 font-semibold"
              />
              <button
                type="submit"
                disabled={sending}
                className="px-3 py-1.5 text-white rounded-xl text-xs font-bold hover:opacity-95 transition-all cursor-pointer active:scale-95"
                style={{ backgroundColor: primaryColor || '#E76F51' }}
              >
                Submit
              </button>
            </form>
          )}

          {/* Recommendation Chips */}
          {!isUser && text && (
            <div className="pt-3 flex flex-wrap gap-1.5 animate-in fade-in duration-300">
              {(() => {
                const lower = text.toLowerCase();
                let chips = [];
                if (lower.includes('fee') || lower.includes('cost') || lower.includes('tuition')) {
                  chips = ['Scholarships', 'Hostel Fees', 'Admission Process'];
                } else if (lower.includes('placement') || lower.includes('salary') || lower.includes('company')) {
                  chips = ['Top Recruiters', 'Internships', 'Salary Statistics'];
                } else if (lower.includes('hostel') || lower.includes('room') || lower.includes('accommodation')) {
                  chips = ['Transport', 'Campus Facilities', 'Mess Details'];
                } else {
                  chips = ['Courses Offered', 'Eligibility Criteria', 'Contact Admissions'];
                }
                return chips.map((chip, cIdx) => (
                  <button
                    key={cIdx}
                    onClick={() => onSend && onSend(chip)}
                    disabled={sending}
                    className="px-2.5 py-1 bg-indigo-50/80 hover:bg-indigo-100 text-indigo-700 border border-indigo-100/80 rounded-lg text-[11px] font-bold transition-all cursor-pointer hover:-translate-y-0.5 active:scale-95 disabled:opacity-50"
                  >
                    ✨ {chip}
                  </button>
                ));
              })()}
            </div>
          )}

          {/* Sources Footnote */}
          {msg.sources && msg.sources.length > 0 && (
            <div className="mt-3 pt-2.5 border-t border-gray-100 flex items-center gap-1.5 text-[11px] text-gray-400">
              <BookOpen className="w-3.5 h-3.5 text-indigo-500 shrink-0" />
              <span>Verified from institution documents ({msg.sources.length} sources)</span>
            </div>
          )}
        </div>

        {/* Message Action Bar (Copy, Feedback, Regenerate) */}
        {!isUser && (
          <div className="flex items-center gap-1 px-1 pt-0.5 opacity-0 group-hover:opacity-100 transition-opacity duration-200">
            <button
              onClick={handleCopy}
              className="p-1 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
              title="Copy message"
            >
              {copied ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
            </button>

            <button
              onClick={() => setFeedback(feedback === 'up' ? null : 'up')}
              className={`p-1 rounded-lg transition-colors cursor-pointer ${
                feedback === 'up' ? 'text-emerald-600 bg-emerald-50' : 'text-gray-400 hover:text-gray-600 hover:bg-gray-100'
              }`}
              title="Good response"
            >
              <ThumbsUp className="w-3.5 h-3.5" />
            </button>

            <button
              onClick={() => setFeedback(feedback === 'down' ? null : 'down')}
              className={`p-1 rounded-lg transition-colors cursor-pointer ${
                feedback === 'down' ? 'text-rose-600 bg-rose-50' : 'text-gray-400 hover:text-gray-600 hover:bg-gray-100'
              }`}
              title="Poor response"
            >
              <ThumbsDown className="w-3.5 h-3.5" />
            </button>

            {onRegenerate && (
              <button
                onClick={onRegenerate}
                className="p-1 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
                title="Regenerate response"
              >
                <RotateCcw className="w-3.5 h-3.5" />
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default ChatMessage;
