import {
  CalendarClock,
  FileStack,
  History,
  LayoutDashboard,
  MousePointerClick,
  Plug,
  Sparkles,
  Stethoscope,
  UserCheck,
  Workflow,
  type LucideIcon,
} from 'lucide-react'

export type NavItem = { to: string; label: string; icon: LucideIcon; group: string }

export const NAV: NavItem[] = [
  { to: '/tour', label: 'Product tour', icon: Sparkles, group: '' },
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard, group: 'Operations' },
  { to: '/cases', label: 'Cases', icon: FileStack, group: 'Operations' },
  { to: '/review', label: 'Needs your approval', icon: UserCheck, group: 'Operations' },
  { to: '/browser', label: 'Insurer websites', icon: MousePointerClick, group: 'Operations' },
  { to: '/follow-up', label: 'Insurer answers', icon: CalendarClock, group: 'Operations' },
  { to: '/ehr', label: 'Order entry', icon: Stethoscope, group: 'Clinic system (demo)' },
  { to: '/graph', label: 'Workflow graph', icon: Workflow, group: 'Agents' },
  { to: '/audit', label: 'Audit replay', icon: History, group: 'Agents' },
  { to: '/integrations', label: 'Integrations', icon: Plug, group: 'Setup' },
]
