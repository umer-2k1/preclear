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
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, group: 'Operations' },
  { to: '/cases', label: 'Cases', icon: FileStack, group: 'Operations' },
  { to: '/review', label: 'Review queue', icon: UserCheck, group: 'Operations' },
  { to: '/browser', label: 'Browser sessions', icon: MousePointerClick, group: 'Operations' },
  { to: '/follow-up', label: 'Payer follow-up', icon: CalendarClock, group: 'Operations' },
  { to: '/ehr', label: 'Order entry', icon: Stethoscope, group: 'Demo EHR' },
  { to: '/graph', label: 'Workflow graph', icon: Workflow, group: 'Agents' },
  { to: '/audit', label: 'Audit replay', icon: History, group: 'Agents' },
  { to: '/integrations', label: 'Integrations', icon: Plug, group: 'Setup' },
]
