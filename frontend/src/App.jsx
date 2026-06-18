import React, { useState, useContext } from 'react'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import TenantLogin from './pages/TenantLogin'
import TenantDashboard from './pages/TenantDashboard'
import TenantResolver, { TenantContext } from './components/TenantResolver'

function AppContent() {
  const [token, setToken] = useState(localStorage.getItem('token'))
  const tenant = useContext(TenantContext);

  // If on admin subdomain
  if (tenant.subdomain === 'admin') {
    if (!token) {
      return <Login setToken={setToken} />
    }
    return <Dashboard setToken={setToken} />
  }

  // If on a college subdomain (e.g. swehg)
  if (!token) {
    return <TenantLogin setToken={setToken} />
  }
  return <TenantDashboard setToken={setToken} />
}

function App() {
  return (
    <TenantResolver>
      <AppContent />
    </TenantResolver>
  )
}

export default App
