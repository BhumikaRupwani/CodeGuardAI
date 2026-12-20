import {
  LayoutDashboard,
  GitBranch,
  ScanLine,
  Package,
  Bot,
  BarChart3,
  FileText,
} from 'lucide-react'

export const navigationItems = [
  { label: 'Overview', path: '/', icon: LayoutDashboard },
  { label: 'Repositories', path: '/repositories', icon: GitBranch },
  { label: 'AI Code Review', path: '/code-review', icon: ScanLine },

  { label: 'Dependencies', path: '/dependencies', icon: Package },
  { label: 'AI Assistant', path: '/assistant', icon: Bot },
  { label: 'Analytics', path: '/analytics', icon: BarChart3 },
  { label: 'Reports', path: '/reports', icon: FileText },
]
