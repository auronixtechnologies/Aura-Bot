import React, { useEffect, useState } from 'react';
import { getTenants, createTenant, deleteTenant, activateTenant, deactivateTenant } from '../lib/api';
import AppSidebar from '../components/AppSidebar';
import { SidebarContext } from '../components/TenantResolver';
import { Building2, Plus, Trash2, X } from 'lucide-react';

export default function Dashboard({ setToken }) {
  const [tenants, setTenants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [newTenant, setNewTenant] = useState({ name: '', subdomain: '' });
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('active'); // Matches AppSidebar IDs

  const fetchTenants = async () => {
    try {
      setLoading(true);
      // Ensure we fetch active/inactive based on activeTab
      const status = (activeTab === 'active' || activeTab === 'inactive') ? activeTab : 'active';
      const data = await getTenants(status);
      setTenants(data);
    } catch (err) {
      console.error("[Dashboard] Failed to fetch tenants", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTenants();
  }, [activeTab]);

  const handleLogout = () => {
    localStorage.removeItem('token');
    setToken(null);
  };

  const handleCreateTenant = async (e) => {
    e.preventDefault();
    try {
      await createTenant(newTenant);
      setIsModalOpen(false);
      setNewTenant({ name: '', subdomain: '' });
      fetchTenants();
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to create tenant");
    }
  };

  const handleToggleStatus = async (tenant) => {
    try {
      if (tenant.is_active) {
        await deactivateTenant(tenant.id);
      } else {
        await activateTenant(tenant.id);
      }
      fetchTenants();
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || "Unknown error";
      alert(`Failed to update tenant status: ${msg}`);
    }
  };

  const handleDeleteTenant = async (id) => {
    if (window.confirm("Are you sure you want to SOFT DELETE this college? It will be hidden from all lists.")) {
      try {
        await deleteTenant(id);
        fetchTenants();
      } catch (err) {
        alert(err.response?.data?.detail || "Failed to delete tenant");
      }
    }
  };

  const { collapsed } = React.useContext(SidebarContext);

  return (
    <div className="min-h-screen bg-background flex">
      <AppSidebar 
        isAdmin={true} 
        onLogout={handleLogout} 
        activeTab={activeTab} 
        setActiveTab={setActiveTab} 
      />

      <main className={`flex-1 p-8 lg:p-12 transition-all duration-300 ${collapsed ? 'ml-28' : 'ml-64'}`}>
        <div className="flex justify-between items-center mb-10">
          <div>
            <h2 className="text-3xl font-black text-gray-900 tracking-tight">Platform Overview</h2>
            <p className="mt-1 text-gray-500 font-medium">
              Manage multi-tenant college environments and system health.
            </p>
          </div>
          <button
            onClick={() => setIsModalOpen(true)}
            className="flex items-center gap-2 rounded-2xl bg-blue-600 px-6 py-3 font-bold text-white hover:bg-blue-700 shadow-lg shadow-blue-200 transition-all transform active:scale-95"
          >
            <Plus className="h-5 w-5" />
            Add New College
          </button>
        </div>
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-gray-900">College Lifecycle Management</h2>
          <p className="mt-1 text-sm text-gray-600">
            Monitor, deactivate, and manage college environments.
          </p>
        </div>

        {/* Tab Menu */}
        <div className="flex border-b border-gray-200 mb-6 bg-white rounded-t-xl overflow-hidden shadow-sm ring-1 ring-gray-200">
          <button
            onClick={() => setActiveTab('active')}
            className={`flex-1 py-4 px-6 text-sm font-bold border-b-2 transition-all ${
              activeTab === 'active'
                ? 'border-blue-600 text-blue-600 bg-blue-50/50'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:bg-gray-50'
            }`}
          >
            Active Colleges ({activeTab === 'active' ? tenants.length : '...'})
          </button>
          <button
            onClick={() => setActiveTab('inactive')}
            className={`flex-1 py-4 px-6 text-sm font-bold border-b-2 transition-all ${
              activeTab === 'inactive'
                ? 'border-blue-600 text-blue-600 bg-blue-50/50'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:bg-gray-50'
            }`}
          >
            Deactivated ({activeTab === 'inactive' ? tenants.length : '...'})
          </button>
        </div>
        
        <div className="overflow-hidden rounded-b-xl bg-white shadow-sm ring-1 ring-gray-200">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th scope="col" className="py-4 pl-6 pr-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">ID</th>
                <th scope="col" className="px-3 py-4 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Name</th>
                <th scope="col" className="px-3 py-4 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Subdomain</th>
                <th scope="col" className="px-3 py-4 text-right text-xs font-semibold text-gray-500 uppercase tracking-wider pr-6">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200 bg-white">
              {loading ? (
                <tr>
                  <td colSpan="4" className="py-12 text-center text-sm text-gray-500">
                    <div className="flex flex-col items-center gap-2">
                      <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                      Loading...
                    </div>
                  </td>
                </tr>
              ) : tenants.length === 0 ? (
                <tr>
                  <td colSpan="4" className="py-12 text-center text-sm text-gray-500">
                    No {activeTab} colleges found.
                  </td>
                </tr>
              ) : (
                tenants.map((tenant) => (
                  <tr key={tenant.id} className="hover:bg-gray-50 transition-colors">
                    <td className="whitespace-nowrap py-4 pl-6 pr-3 text-sm font-medium text-gray-900">{tenant.id}</td>
                    <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-700 font-medium">{tenant.name}</td>
                    <td className="whitespace-nowrap px-3 py-4 text-sm text-gray-500">
                      <code className="bg-gray-100 px-1.5 py-0.5 rounded text-blue-600">{tenant.subdomain}</code>
                    </td>
                    <td className="whitespace-nowrap px-3 py-4 text-right text-sm font-medium pr-6 flex justify-end gap-2">
                      <button 
                        onClick={() => handleToggleStatus(tenant)}
                        className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-colors ${
                          tenant.is_active 
                            ? 'bg-amber-50 text-amber-600 hover:bg-amber-100' 
                            : 'bg-green-50 text-green-600 hover:bg-green-100'
                        }`}
                        title={tenant.is_active ? "Deactivate" : "Activate"}
                      >
                        {tenant.is_active ? 'Deactivate' : 'Reactivate'}
                      </button>
                      <button 
                        onClick={() => handleDeleteTenant(tenant.id)}
                        className="text-red-600 hover:text-red-900 p-1.5 rounded-lg hover:bg-red-50 transition-colors"
                        title="Soft Delete"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </main>

      {/* Add Tenant Modal */}
      {isModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-50 backdrop-blur-sm px-4">
          <div className="w-full max-w-md rounded-xl bg-white p-6 shadow-2xl transform transition-all animate-in fade-in zoom-in duration-200">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-xl font-bold text-gray-900">Register New College</h3>
              <button onClick={() => setIsModalOpen(false)} className="text-gray-400 hover:text-gray-600">
                <X className="h-6 w-6" />
              </button>
            </div>

            {error && <div className="mb-4 p-3 bg-red-50 text-red-600 text-sm rounded-md border border-red-100">{error}</div>}

            <form onSubmit={handleCreateTenant} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">College Name</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Stanford University"
                  className="w-full rounded-lg border border-gray-300 px-4 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200 transition-all"
                  value={newTenant.name}
                  onChange={(e) => setNewTenant({ ...newTenant, name: e.target.value })}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Subdomain</label>
                <div className="relative">
                  <input
                    type="text"
                    required
                    placeholder="e.g. stanford"
                    className="w-full rounded-lg border border-gray-300 pl-4 pr-32 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200 transition-all"
                    value={newTenant.subdomain}
                    onChange={(e) => setNewTenant({ ...newTenant, subdomain: e.target.value.toLowerCase().replace(/\s+/g, '-') })}
                  />
                  <div className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none text-gray-400 text-sm">
                    .collegeai.com
                  </div>
                </div>
              </div>
              <div className="pt-4 flex gap-3">
                <button
                  type="button"
                  onClick={() => setIsModalOpen(false)}
                  className="flex-1 rounded-lg bg-gray-100 px-4 py-2 text-sm font-semibold text-gray-700 hover:bg-gray-200 transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="flex-1 rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700 shadow-md transition-colors"
                >
                  Register College
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
