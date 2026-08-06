import React, { useEffect, useState } from 'react';
import { getTenantBySubdomain } from '../lib/api';

export const TenantContext = React.createContext(null);
export const SidebarContext = React.createContext({
  collapsed: false,
  toggleCollapsed: () => {}
});

export default function TenantResolver({ children }) {
  const [tenant, setTenant] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [collapsed, setCollapsed] = useState(
    localStorage.getItem('sidebar_collapsed') === 'true'
  );

  const toggleCollapsed = () => {
    const newVal = !collapsed;
    setCollapsed(newVal);
    localStorage.setItem('sidebar_collapsed', String(newVal));
  };

  useEffect(() => {
    const resolveTenant = async () => {
      const hostname = window.location.hostname;
      const parts = hostname.split('.');
      
      // Strict Subdomain Logic:
      // localhost -> subdomain = '' (Admin)
      // swehg.localhost -> subdomain = 'swehg'
      // admin.localhost -> subdomain = 'admin'
      
      let subdomain = '';
      if (parts.length > 1) {
        // This handles cases like swehg.localhost or swehg.collegeai.com
        subdomain = parts[0];
      }

      console.log(`[TenantResolver] Detected subdomain: "${subdomain}"`);

      // If we are on root or 'admin' subdomain, it's the Superadmin world
      if (!subdomain || subdomain === 'admin' || subdomain === 'localhost') {
        setTenant({ id: 'admin', name: 'Global Superadmin', subdomain: 'admin' });
        setLoading(false);
        return;
      }

      try {
        const data = await getTenantBySubdomain(subdomain);
        setTenant(data);
        if (data && data.name) {
          document.title = `${data.name} | Aura AI Admissions`;
        } else {
          document.title = 'Aura | AI College Admissions';
        }
      } catch (err) {
        document.title = 'Aura | AI College Admissions';
        setError(err.response?.status === 404 ? 'College not found' : 'Connection error');
      } finally {
        setLoading(false);
      }
    };

    resolveTenant();
  }, []);

  if (loading) {
    return (
      <div className="h-screen flex items-center justify-center bg-slate-50">
        <div className="flex flex-col items-center gap-4 text-center">
          <div className="w-14 h-14 rounded-2xl bg-indigo-600 text-white flex items-center justify-center shadow-lg shadow-indigo-200 animate-pulse">
            <svg className="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
          </div>
          <div>
            <h3 className="font-extrabold text-gray-900 text-lg">Aura AI</h3>
            <p className="text-gray-500 font-medium text-xs mt-0.5">Loading College Admissions Portal...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="h-screen flex items-center justify-center bg-background px-4">
        <div className="max-w-md w-full text-center p-10 bg-white rounded-2xl shadow-xl border border-gray-100">
          <div className="bg-red-50 text-red-600 rounded-full w-20 h-20 flex items-center justify-center mx-auto mb-6">
            <svg className="w-10 h-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          </div>
          <h1 className="text-3xl font-extrabold text-gray-900 mb-2">Access Denied</h1>
          <p className="text-gray-600 mb-8">{error}. Please check the URL or contact the administrator.</p>
          <a href="http://admin.lvh.me:5173" className="inline-block bg-blue-600 text-white px-6 py-2 rounded-lg font-semibold hover:bg-blue-700 transition-colors">
            Return to Admin Portal
          </a>
        </div>
      </div>
    );
  }

  return (
    <TenantContext.Provider value={tenant}>
      <SidebarContext.Provider value={{ collapsed, toggleCollapsed }}>
        {children}
      </SidebarContext.Provider>
    </TenantContext.Provider>
  );
}
