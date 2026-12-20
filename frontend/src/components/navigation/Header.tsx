import { ShieldCheck, UserCircle } from 'lucide-react'
import { useLocation } from 'react-router-dom'
import { navigationItems } from '../../config/navigation'

export default function Header() {
  const location = useLocation()

  const currentPage = navigationItems.find(
    item => item.path === location.pathname
  )?.label ?? 'Workspace'

  return (
    <header className="flex min-h-20 items-center justify-between gap-4 border-b border-slate-800 bg-[#0d1320] px-6">
      <div>
        <p className="text-xs text-slate-500">
          Workspace / {currentPage}
        </p>
        <h2 className="mt-1 text-xl font-semibold text-white">
          {currentPage}
        </h2>
      </div>

      <div className="flex items-center gap-4">
        <div className="hidden items-center gap-2 rounded-lg border border-slate-700 px-3 py-2 text-xs text-cyan-400 sm:flex">
          <ShieldCheck size={16} />
          Portfolio Release
        </div>

        <div className="rounded-full bg-slate-800 p-2 text-slate-300">
          <UserCircle size={24} />
        </div>
      </div>
    </header>
  )
}
