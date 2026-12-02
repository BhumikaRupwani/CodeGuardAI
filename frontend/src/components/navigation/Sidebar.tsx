import { NavLink } from 'react-router-dom'
import {
  ShieldCheck,
  PanelLeftClose,
  PanelLeftOpen,
} from 'lucide-react'
import { navigationItems } from '../../config/navigation'

interface SidebarProps {
  collapsed: boolean
  onToggle: () => void
}

export default function Sidebar({
  collapsed,
  onToggle,
}: SidebarProps) {
  return (
    <aside
      className={`flex shrink-0 flex-col border-r border-slate-800 bg-[#0d1320] transition-all duration-300 ${
        collapsed ? 'w-20' : 'w-64'
      }`}
    >
      <div className="flex h-20 items-center justify-between border-b border-slate-800 px-4">
        {!collapsed && (
          <div className="flex items-center gap-3">
            <ShieldCheck className="text-cyan-400" size={30} />
            <div>
              <h1 className="font-bold text-white">
                CodeGuard AI
              </h1>
              <p className="text-xs text-slate-500">
                Developer Intelligence
              </p>
            </div>
          </div>
        )}

        <button
          onClick={onToggle}
          aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          className="rounded-lg p-2 text-slate-400 hover:bg-slate-800"
        >
          {collapsed ? <PanelLeftOpen /> : <PanelLeftClose />}
        </button>
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto p-3">
        {!collapsed && (
          <p className="mb-4 px-3 pt-3 text-xs font-semibold tracking-widest text-slate-500">
            WORKSPACE
          </p>
        )}

        {navigationItems.map(({ label, path, icon: Icon }) => (
          <NavLink
            key={path}
            to={path}
            end={path === '/'}
            title={label}
            aria-label={label}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-lg px-3 py-3 text-sm transition-colors ${
                isActive
                  ? 'bg-cyan-500/10 text-cyan-400'
                  : 'text-slate-400 hover:bg-slate-800 hover:text-white'
              } ${collapsed ? 'justify-center' : ''}`
            }
          >
            <Icon size={20} className="shrink-0" />
            {!collapsed && <span>{label}</span>}
          </NavLink>
        ))}
      </nav>

      <div className="border-t border-slate-800 p-4">
        <div className="flex items-center gap-3">
          <div className="h-2 w-2 shrink-0 rounded-full bg-cyan-400" />
          {!collapsed && (
            <span className="text-xs text-slate-400">
              Development Workspace
            </span>
          )}
        </div>
      </div>
    </aside>
  )
}
