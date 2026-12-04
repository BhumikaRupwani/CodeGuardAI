import { useState } from 'react'
import { Outlet } from 'react-router-dom'
import Sidebar from '../components/navigation/Sidebar'
import Header from '../components/navigation/Header'

export default function DashboardLayout() {
  const [collapsed, setCollapsed] = useState(
    () => window.innerWidth < 768
  )

  return (
    <div className="flex h-screen overflow-hidden bg-[#080c14] text-slate-200">
      <Sidebar
        collapsed={collapsed}
        onToggle={() => setCollapsed(value => !value)}
      />

      <div className="flex min-w-0 flex-1 flex-col">
        <Header />

        <main className="flex-1 overflow-y-auto p-4 md:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
