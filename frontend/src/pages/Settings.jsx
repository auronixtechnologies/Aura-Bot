import React, { useState } from 'react';
import { 
  Globe, 
  Code, 
  Webhook, 
  Copy, 
  Check, 
  RefreshCw, 
  AlertTriangle, 
  CheckCircle, 
  Info,
  ChevronRight,
  ShieldCheck,
  Building2,
  Sliders
} from 'lucide-react';

const SlackIcon = (props) => (
  <svg viewBox="0 0 24 24" fill="currentColor" {...props}>
    <path d="M5.042 15.165a2.528 2.528 0 0 1-2.52 2.523 2.528 2.528 0 0 1-2.522-2.523 2.528 2.528 0 0 1 2.522-2.52h2.52v2.52zm1.261 0a2.528 2.528 0 0 1 2.52-2.52h5.043a2.528 2.528 0 0 1 2.522 2.52v5.042a2.528 2.528 0 0 1-2.522 2.52H8.823a2.528 2.528 0 0 1-2.52-2.52v-5.042zM8.823 5.043a2.528 2.528 0 0 1-2.52-2.52A2.528 2.528 0 0 1 8.823 0a2.528 2.528 0 0 1 2.52 2.522v2.52h-2.52zm0 1.261a2.528 2.528 0 0 1 2.52 2.52v5.043a2.528 2.528 0 0 1-2.52 2.522H3.78a2.528 2.528 0 0 1-2.52-2.522V8.824a2.528 2.528 0 0 1 2.52-2.52h5.043zm10.135 3.779a2.528 2.528 0 0 1 2.52-2.522 2.528 2.528 0 0 1 2.522 2.522 2.528 2.528 0 0 1-2.522 2.52h-2.52v-2.52zm-1.262 0a2.528 2.528 0 0 1-2.52 2.52h-5.043a2.528 2.528 0 0 1-2.522-2.52V3.78a2.528 2.528 0 0 1 2.522-2.52h5.043a2.528 2.528 0 0 1 2.52 2.52v5.043zm-3.779 10.135a2.528 2.528 0 0 1 2.52 2.52 2.528 2.528 0 0 1-2.52 2.522 2.528 2.528 0 0 1-2.522-2.522v-2.52h2.522zm0-1.262a2.528 2.528 0 0 1-2.522-2.52v-5.043a2.528 2.528 0 0 1 2.522-2.52h5.043a2.528 2.528 0 0 1 2.52 2.52v5.043a2.528 2.528 0 0 1-2.52 2.52h-5.043z" />
  </svg>
);

export default function Settings({ tenant }) {
  const subdomain = tenant?.subdomain || 'swehg';
  const tenantName = tenant?.name || 'Study World College';

  // Domain Config State
  const [customDomain, setCustomDomain] = useState('');
  const [isVerifying, setIsVerifying] = useState(false);
  const [dnsStatus, setDnsStatus] = useState('none'); // none, error, verified
  const [savedDomain, setSavedDomain] = useState('');

  // Webhook State
  const [slackEnabled, setSlackEnabled] = useState(false);
  const [webhookUrl, setWebhookUrl] = useState('');
  const [testStatus, setTestStatus] = useState('idle'); // idle, testing, success, error
  const [confidenceThreshold, setConfidenceThreshold] = useState(70);
  const [autoEscalateLowRating, setAutoEscalateLowRating] = useState(true);

  // Copy embed script status
  const [copiedScript, setCopiedScript] = useState(false);

  const embedCode = `<!-- College AI Floating Chatbot Widget -->
<script 
  src="https://cdn.collegeai.com/widget.js" 
  data-tenant="${subdomain}" 
  defer>
</script>`;

  const handleCopyCode = async () => {
    try {
      await navigator.clipboard.writeText(embedCode);
      setCopiedScript(true);
      setTimeout(() => setCopiedScript(false), 2000);
    } catch (err) {
      console.error('Failed to copy text: ', err);
    }
  };

  const handleSaveDomain = (e) => {
    e.preventDefault();
    if (!customDomain) return;
    setSavedDomain(customDomain);
    setDnsStatus('pending');
  };

  const handleVerifyDns = () => {
    setIsVerifying(true);
    setTimeout(() => {
      setIsVerifying(false);
      // Randomly verify or throw a realistic DNS error for demo purposes
      if (customDomain.includes('studyworld') || customDomain.includes('.edu')) {
        setDnsStatus('verified');
      } else {
        setDnsStatus('error');
      }
    }, 1500);
  };

  const handleTestWebhook = () => {
    if (!webhookUrl) return;
    setTestStatus('testing');
    setTimeout(() => {
      setTestStatus('success');
      setTimeout(() => setTestStatus('idle'), 3000);
    }, 1200);
  };

  return (
    <div className="space-y-10 animate-fade-in pb-12">
      {/* Title */}
      <div>
        <h2 className="text-3xl font-black text-gray-900 tracking-tight">Portal Settings</h2>
        <p className="mt-1 text-gray-500 font-medium">
          Configure branding domains, embed options, and automation webhooks.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Left Columns - Configuration */}
        <div className="lg:col-span-2 space-y-8">
          
          {/* Card 1: Custom Domains */}
          <div className="bg-white rounded-2xl border border-gray-200/80 shadow-sm overflow-hidden transition-all duration-300 hover:shadow-md hover:border-gray-300/80">
            <div className="p-6 border-b border-gray-100 bg-gray-50/50 flex items-center gap-3">
              <div className="bg-indigo-50 text-indigo-600 p-2 rounded-xl">
                <Globe className="h-5 w-5" />
              </div>
              <div>
                <h3 className="font-bold text-gray-900 text-lg">Subdomain & Domain Routing</h3>
                <p className="text-xs text-gray-500 font-medium">Manage how students access your college AI assistant.</p>
              </div>
            </div>

            <div className="p-6 space-y-6">
              {/* Default Subdomain */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between p-4 rounded-xl bg-gray-50 border border-gray-200/60 gap-4">
                <div>
                  <span className="text-xs font-bold uppercase tracking-wider text-gray-400">Default Sandbox URL</span>
                  <div className="flex items-center gap-2 mt-1">
                    <span className="font-mono text-sm text-indigo-700 bg-indigo-50/80 px-2 py-1 rounded border border-indigo-100 font-semibold">
                      {subdomain}.collegeai.com
                    </span>
                  </div>
                </div>
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800 border border-emerald-200">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
                  Active / SSL Configured
                </span>
              </div>

              {/* Custom Domain Form */}
              <form onSubmit={handleSaveDomain} className="space-y-4">
                <div>
                  <label className="block text-sm font-bold text-gray-700 mb-1">Custom Domain</label>
                  <div className="flex gap-3 max-w-lg">
                    <div className="relative flex-1">
                      <input
                        type="text"
                        placeholder="e.g. chat.studyworld.edu"
                        value={customDomain}
                        onChange={(e) => setCustomDomain(e.target.value.toLowerCase().replace(/\s+/g, ''))}
                        className="w-full rounded-xl border border-gray-300/80 px-4 py-2.5 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-100 transition-all font-mono"
                      />
                    </div>
                    <button
                      type="submit"
                      className="px-5 py-2.5 bg-gray-900 text-white rounded-xl text-sm font-bold hover:bg-gray-800 transition-all active:scale-95 shadow-sm"
                    >
                      Configure
                    </button>
                  </div>
                  <p className="text-xs text-gray-400 mt-1">Configure your own branding to remove collegeai.com from student URLs.</p>
                </div>
              </form>

              {/* DNS Verification Box */}
              {savedDomain && (
                <div className="mt-4 rounded-2xl border border-gray-200/80 p-5 space-y-4 bg-gray-50/50">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <h4 className="font-bold text-gray-900 text-sm">DNS Settings for {savedDomain}</h4>
                    </div>
                    {dnsStatus === 'pending' && (
                      <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200">
                        Awaiting DNS Propagation
                      </span>
                    )}
                    {dnsStatus === 'verified' && (
                      <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                        <CheckCircle className="h-3 w-3 text-emerald-600" />
                        Domain Verified
                      </span>
                    )}
                    {dnsStatus === 'error' && (
                      <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200">
                        <AlertTriangle className="h-3 w-3 text-rose-600" />
                        Verification Failed
                      </span>
                    )}
                  </div>

                  <p className="text-xs text-gray-500 leading-relaxed">
                    Please log in to your DNS provider (e.g. GoDaddy, Cloudflare, Namecheap) and add the following CNAME record to resolve custom domains:
                  </p>

                  <div className="overflow-x-auto rounded-xl border border-gray-200 bg-white shadow-inner">
                    <table className="min-w-full divide-y divide-gray-100 text-xs font-mono text-left">
                      <thead className="bg-gray-50 text-gray-500 font-bold uppercase tracking-wider text-[10px]">
                        <tr>
                          <th className="px-4 py-2 border-b border-gray-200/80">Type</th>
                          <th className="px-4 py-2 border-b border-gray-200/80">Host / Name</th>
                          <th className="px-4 py-2 border-b border-gray-200/80">Value / Target</th>
                          <th className="px-4 py-2 border-b border-gray-200/80">TTL</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-gray-100 text-gray-700">
                        <tr>
                          <td className="px-4 py-3 bg-gray-50/30">CNAME</td>
                          <td className="px-4 py-3 font-semibold text-indigo-700">
                            {savedDomain.split('.')[0] || 'chat'}
                          </td>
                          <td className="px-4 py-3">cname.collegeai.com</td>
                          <td className="px-4 py-3 text-gray-400">Automatic / 3600</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>

                  {dnsStatus === 'error' && (
                    <div className="p-3 bg-rose-50 border border-rose-100 text-rose-800 rounded-xl flex gap-2 text-xs">
                      <AlertTriangle className="h-4 w-4 shrink-0 text-rose-600" />
                      <div>
                        <strong>Record not found.</strong> We could not resolve a CNAME record matching the hostname pointing to <code>cname.collegeai.com</code>. DNS propagation can take up to 24 hours.
                      </div>
                    </div>
                  )}

                  <div className="flex justify-end pt-2">
                    <button
                      type="button"
                      disabled={isVerifying}
                      onClick={handleVerifyDns}
                      className="inline-flex items-center gap-2 rounded-xl border border-gray-300 bg-white px-4 py-2 text-xs font-bold text-gray-700 shadow-sm hover:bg-gray-50 active:scale-95 disabled:opacity-50 transition-all cursor-pointer"
                    >
                      <RefreshCw className={`h-3 w-3 text-gray-500 ${isVerifying ? 'animate-spin' : ''}`} />
                      {isVerifying ? 'Querying DNS Servers...' : 'Verify DNS Status'}
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Card 2: Embed Code Widget */}
          <div className="bg-white rounded-2xl border border-gray-200/80 shadow-sm overflow-hidden transition-all duration-300 hover:shadow-md hover:border-gray-300/80">
            <div className="p-6 border-b border-gray-100 bg-gray-50/50 flex items-center gap-3">
              <div className="bg-purple-50 text-purple-600 p-2 rounded-xl">
                <Code className="h-5 w-5" />
              </div>
              <div>
                <h3 className="font-bold text-gray-900 text-lg">CDN Embed Script</h3>
                <p className="text-xs text-gray-500 font-medium">Embed the floating chat bubble on your existing college website.</p>
              </div>
            </div>

            <div className="p-6 space-y-6">
              <p className="text-sm text-gray-600 leading-relaxed">
                Adding the AI Chatbot to your official college website takes less than a minute. Paste this code snippet inside the <code>&lt;body&gt;</code> element of your website HTML.
              </p>

              <div className="relative group">
                <pre className="overflow-x-auto rounded-2xl bg-slate-900 p-5 text-xs text-slate-100 font-mono leading-relaxed border border-slate-950 shadow-inner">
                  {embedCode}
                </pre>
                <button
                  onClick={handleCopyCode}
                  className="absolute top-4 right-4 p-2 bg-slate-800 text-slate-300 rounded-xl hover:text-white hover:bg-slate-700 transition-all active:scale-90 border border-slate-700 flex items-center gap-1.5 shadow-md"
                  title="Copy Embed Script"
                >
                  {copiedScript ? (
                    <>
                      <Check className="h-4 w-4 text-emerald-400" />
                      <span className="text-[10px] font-bold text-emerald-400">Copied!</span>
                    </>
                  ) : (
                    <>
                      <Copy className="h-4 w-4" />
                      <span className="text-[10px] font-bold text-slate-400">Copy Code</span>
                    </>
                  )}
                </button>
              </div>

              <div className="rounded-xl bg-indigo-50/50 border border-indigo-100 p-4 flex gap-3 text-xs leading-relaxed text-indigo-900">
                <Info className="h-5 w-5 text-indigo-600 shrink-0 mt-0.5" />
                <div>
                  <h5 className="font-bold text-indigo-900 mb-0.5">Need a Custom Div Container Instead?</h5>
                  You can specify a target element by supplying <code>data-container="#my-chatbot"</code> inside the script tag. This will render the chatbot inline instead of as a floating bubble.
                </div>
              </div>
            </div>
          </div>

          {/* Card 3: Slack integration & webhooks */}
          <div className="bg-white rounded-2xl border border-gray-200/80 shadow-sm overflow-hidden transition-all duration-300 hover:shadow-md hover:border-gray-300/80">
            <div className="p-6 border-b border-gray-100 bg-gray-50/50 flex items-center gap-3">
              <div className="bg-rose-50 text-rose-600 p-2 rounded-xl">
                <Webhook className="h-5 w-5" />
              </div>
              <div>
                <h3 className="font-bold text-gray-900 text-lg">System Integrations & Webhooks</h3>
                <p className="text-xs text-gray-500 font-medium">Forward unanswered tickets or receive instant alerts in Slack.</p>
              </div>
            </div>

            <div className="p-6 space-y-6">
              {/* Slack Toggle */}
              <div className="flex items-center justify-between p-4 rounded-xl border border-gray-200/80 hover:border-gray-300 transition-colors">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 bg-slate-900 text-white rounded-xl flex items-center justify-center shrink-0">
                    <SlackIcon className="h-5 w-5" />
                  </div>
                  <div>
                    <h4 className="font-bold text-gray-900 text-sm">Slack Live Handoff Alerts</h4>
                    <p className="text-xs text-gray-500">Post ticket handoffs directly to a channel.</p>
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => setSlackEnabled(!slackEnabled)}
                  className={`w-12 h-6.5 rounded-full p-1 transition-all duration-300 ${
                    slackEnabled ? 'bg-indigo-600' : 'bg-gray-200'
                  } relative cursor-pointer`}
                >
                  <span
                    className={`block w-4.5 h-4.5 rounded-full bg-white transition-all shadow-sm ${
                      slackEnabled ? 'translate-x-5.5' : 'translate-x-0'
                    }`}
                  />
                </button>
              </div>

              {/* Slack Webhook Config Form */}
              {slackEnabled && (
                <div className="space-y-4 p-4 rounded-xl bg-gray-50 border border-gray-200/60 animate-in slide-in-from-top-4 duration-200">
                  <div>
                    <label className="block text-xs font-bold text-gray-500 uppercase tracking-wider mb-1">Incoming Webhook URL</label>
                    <div className="flex gap-2">
                      <input
                        type="text"
                        placeholder="https://hooks.slack.com/services/your/webhook/url"
                        value={webhookUrl}
                        onChange={(e) => setWebhookUrl(e.target.value)}
                        className="flex-1 rounded-lg border border-gray-300/80 px-3 py-2 text-xs focus:border-indigo-500 focus:outline-none transition-all font-mono"
                      />
                      <button
                        type="button"
                        onClick={handleTestWebhook}
                        disabled={!webhookUrl || testStatus === 'testing'}
                        className="px-4 py-2 bg-white border border-gray-300 rounded-lg text-xs font-bold text-gray-700 hover:bg-gray-50 transition-all cursor-pointer disabled:opacity-50"
                      >
                        {testStatus === 'testing' && 'Testing...'}
                        {testStatus === 'idle' && 'Send Test'}
                        {testStatus === 'success' && 'Success ✓'}
                        {testStatus === 'error' && 'Failed ✗'}
                      </button>
                    </div>
                    {testStatus === 'success' && (
                      <p className="text-[10px] text-emerald-600 font-bold mt-1">Test payload successfully posted to Slack channel!</p>
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Right Column - Automation Rules & Information */}
        <div className="space-y-8">
          
          {/* Card 4: Escalation Tuning */}
          <div className="bg-white rounded-2xl border border-gray-200/80 shadow-sm overflow-hidden transition-all duration-300 hover:shadow-md hover:border-gray-300/80">
            <div className="p-6 border-b border-gray-100 bg-gray-50/50 flex items-center gap-3">
              <div className="bg-amber-50 text-amber-600 p-2 rounded-xl">
                <Sliders className="h-5 w-5" />
              </div>
              <div>
                <h3 className="font-bold text-gray-900 text-base">RAG & Escalation Tuning</h3>
                <p className="text-xs text-gray-500 font-medium">Define automatic logic parameters.</p>
              </div>
            </div>

            <div className="p-6 space-y-6">
              
              {/* Confidence Threshold */}
              <div className="space-y-2">
                <div className="flex justify-between items-center text-xs">
                  <span className="font-bold text-gray-700">AI Confidence Trigger</span>
                  <span className="font-mono bg-indigo-50 text-indigo-700 px-2 py-0.5 rounded font-bold">
                    {confidenceThreshold}%
                  </span>
                </div>
                <input
                  type="range"
                  min="30"
                  max="95"
                  step="5"
                  value={confidenceThreshold}
                  onChange={(e) => setConfidenceThreshold(parseInt(e.target.value))}
                  className="w-full accent-indigo-600 h-1.5 bg-gray-200 rounded-lg cursor-pointer"
                />
                <p className="text-[11px] text-gray-400 leading-normal">
                  If semantic match scores drop below this %, the bot automatically includes a "Connect to Staff" button.
                </p>
              </div>

              {/* Auto Escalate Low Rating */}
              <label className="flex gap-3 cursor-pointer select-none items-start">
                <input
                  type="checkbox"
                  checked={autoEscalateLowRating}
                  onChange={(e) => setAutoEscalateLowRating(e.target.checked)}
                  className="mt-1 rounded text-indigo-600 focus:ring-indigo-500 h-4 w-4 border-gray-300"
                />
                <div>
                  <span className="text-sm font-bold text-gray-800">Auto-Escalate Bad Ratings</span>
                  <p className="text-xs text-gray-400 mt-0.5 leading-normal">
                    Instantly creates a high-priority ticket if a student leaves a thumbs-down rating on a response.
                  </p>
                </div>
              </label>
            </div>
          </div>

          {/* Card 5: Sandbox Info Box */}
          <div className="bg-gradient-to-br from-indigo-900 to-slate-900 rounded-2xl p-6 text-white relative overflow-hidden shadow-lg border border-indigo-950">
            <div className="relative z-10 space-y-4">
              <div className="w-10 h-10 rounded-xl bg-white/10 flex items-center justify-center border border-white/20">
                <ShieldCheck className="h-5 w-5 text-indigo-300" />
              </div>
              
              <div>
                <h4 className="font-bold text-base">White-Label Isolation</h4>
                <p className="text-xs text-indigo-200 mt-1.5 leading-relaxed">
                  All CSS variables and styles injected via our embed script are loaded into a modern <strong>Shadow DOM</strong> scope. This completely isolates our chatbot widget design and prevents it from interfering with your university's layout styles.
                </p>
              </div>

              <div className="pt-2 border-t border-white/10 flex items-center justify-between text-xs text-indigo-300 font-semibold hover:text-white transition-colors cursor-pointer group">
                <span>View Integration Guides</span>
                <ChevronRight className="h-4 w-4 transition-transform group-hover:translate-x-1" />
              </div>
            </div>
            {/* Background elements */}
            <div className="absolute right-0 bottom-0 opacity-10 pointer-events-none">
              <Building2 className="w-48 h-48 translate-x-12 translate-y-12" />
            </div>
          </div>
        </div>

      </div>
    </div>
  );
}
