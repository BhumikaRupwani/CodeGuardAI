import {
  LayoutDashboard,
  GitBranch,
  Code2,
  ScanLine,
  ShieldCheck,
  Package,
  FlaskConical,
  Bot,
  BarChart3,
  FileText,
  Settings,
} from 'lucide-react'

export const navigationItems = [
  { label: 'Overview', path: '/', icon: LayoutDashboard },
  { label: 'Repositories', path: '/repositories', icon: GitBranch },
  { label: 'Code Explorer', path: '/explorer', icon: Code2 },
  { label: 'AI Code Review', path: '/code-review', icon: ScanLine },

  { label: 'Security Centre', path: '/security', icon: ShieldCheck },
  { label: 'Dependencies', path: '/dependencies', icon: Package },
  { label: 'Test Lab', path: '/tests', icon: FlaskConical },
  { label: 'AI Assistant', path: '/assistant', icon: Bot },
  { label: 'Analytics', path: '/analytics', icon: BarChart3 },
  { label: 'Reports', path: '/reports', icon: FileText },
  { label: 'Settings', path: '/settings', icon: Settings },
]
