import React, { useState } from 'react';
import { LogOut, Menu, MessageSquare, RefreshCw, ShieldCheck, X } from 'lucide-react';
import { SystemStats } from '../api/client';
import { useAuth } from '../context/AuthContext';

export type AppTab = 'users' | 'reports' | 'audit' | 'model-monitoring' | 'dashboard' | 'vims' | 'digital-twin' | 'challans' | 'authorized' | 'spotted' | 'anpr-review' | 'evidence' | 'geofences' | 'violations' | 'live-camera';

interface NavbarProps {
  activeTab: AppTab;
  setActiveTab: (tab: AppTab) => void;
  stats: SystemStats | null;
  onRefresh: () => void;
  isRefreshing: boolean;
  onOpenWhatsAppSettings?: () => void;
  isWhatsAppConfigured?: boolean;
}

const groups: { label: string; items: { tab: AppTab; label: string; roles?: string[] }[] }[] = [
  { label: 'Workspace', items: [
    { tab: 'dashboard', label: 'Overview' }, { tab: 'authorized', label: 'Fleet' },
    { tab: 'digital-twin', label: 'Vehicle profiles' }, { tab: 'spotted', label: 'Sightings' },
    { tab: 'live-camera', label: 'Live camera', roles: ['Administrator'] },
  ] },
  { label: 'Review', items: [
    { tab: 'anpr-review', label: 'ANPR' }, { tab: 'evidence', label: 'Evidence' },
    { tab: 'violations', label: 'Violations' }, { tab: 'challans', label: 'Cases' },
  ] },
  { label: 'Administration', items: [
    { tab: 'geofences', label: 'Zones', roles: ['Administrator'] },
    { tab: 'vims', label: 'VIMS', roles: ['Administrator'] },
    { tab: 'reports', label: 'Reports' },
    { tab: 'model-monitoring', label: 'Model quality', roles: ['Administrator', 'Auditor'] },
    { tab: 'audit', label: 'Audit', roles: ['Administrator', 'Auditor', 'Supervisory Officer'] },
    { tab: 'users', label: 'Users', roles: ['Administrator'] },
  ] },
];

export const Navbar: React.FC<NavbarProps> = ({ activeTab, setActiveTab, stats, onRefresh,
  isRefreshing, onOpenWhatsAppSettings, isWhatsAppConfigured }) => {
  const { user, logout } = useAuth();
  const [menuOpen, setMenuOpen] = useState(false);
  const isAuditor = user?.role === 'Auditor';
  const visibleGroups = groups.map(group => ({ ...group, items: group.items.filter(item =>
    (!item.roles || item.roles.includes(user?.role || '')) && (!isAuditor || ['reports', 'audit', 'model-monitoring'].includes(item.tab)))
  })).filter(group => group.items.length);
  const activeLabel = visibleGroups.flatMap(group => group.items).find(item => item.tab === activeTab)?.label || 'Workspace';

  return <header className="app-header sticky top-0 z-40 border-b border-slate-800 bg-slate-950/95 backdrop-blur-xl">
    <div className="mx-auto max-w-7xl px-4 sm:px-6">
      <div className="flex min-h-16 items-center justify-between gap-3">
        <div className="flex min-w-0 items-center gap-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-sky-700/50 bg-sky-950 text-sky-300"><ShieldCheck size={20} /></div>
          <div className="min-w-0"><p className="text-sm font-bold tracking-wide text-white">JUST METER</p>
            <p className="truncate text-[11px] text-slate-400">Government fleet oversight</p></div>
          <span className="hidden rounded-md border border-slate-700 px-2 py-1 text-xs text-slate-300 sm:inline-flex">{activeLabel}</span>
        </div>
        <div className="flex items-center gap-2">
          {stats && !isAuditor && <div className="hidden items-center gap-3 text-xs text-slate-400 lg:flex">
            <span>Fleet <strong className="ml-1 text-slate-100">{stats.authorized_vehicles_count}</strong></span>
            <span>Violations <strong className="ml-1 text-slate-100">{stats.violations_count}</strong></span>
          </div>}
          {onOpenWhatsAppSettings && <button type="button" onClick={onOpenWhatsAppSettings}
            className="app-icon-button" title="WhatsApp settings" aria-label="WhatsApp settings">
            <MessageSquare size={17} /><span className={`h-2 w-2 rounded-full ${isWhatsAppConfigured ? 'bg-emerald-400' : 'bg-slate-500'}`} /></button>}
          <button type="button" onClick={onRefresh} disabled={isRefreshing} className="app-icon-button" title="Refresh data" aria-label="Refresh data"><RefreshCw size={17} className={isRefreshing ? 'animate-spin' : ''} /></button>
          <div className="hidden items-center gap-2 border-l border-slate-800 pl-3 sm:flex"><span className="max-w-32 truncate text-xs text-slate-300">{user?.name || user?.role}</span>
            <button type="button" onClick={logout} className="app-icon-button" title="Sign out" aria-label="Sign out"><LogOut size={17} /></button></div>
          <button type="button" onClick={() => setMenuOpen(!menuOpen)} className="app-icon-button md:hidden" aria-expanded={menuOpen} aria-label="Toggle navigation">{menuOpen ? <X size={19} /> : <Menu size={19} />}</button>
        </div>
      </div>
      <nav aria-label="Main navigation" className={`${menuOpen ? 'block' : 'hidden'} border-t border-slate-800 py-3 md:block md:py-2`}>
        <div className="flex flex-col gap-4 md:flex-row md:flex-wrap md:items-center md:gap-x-6 md:gap-y-2">
          {visibleGroups.map(group => <div key={group.label} className="flex flex-wrap items-center gap-1">
            <span className="mr-2 min-w-[5.5rem] text-[10px] font-semibold uppercase tracking-widest text-slate-500 md:min-w-0">{group.label}</span>
            {group.items.map(item => <button key={item.tab} type="button" onClick={() => { setActiveTab(item.tab); setMenuOpen(false); }}
              aria-current={activeTab === item.tab ? 'page' : undefined}
              className={`app-nav-item ${activeTab === item.tab ? 'app-nav-item-active' : ''}`}>{item.label}</button>)}
          </div>)}
          <button type="button" onClick={logout} className="app-nav-item text-left sm:hidden">Sign out</button>
        </div>
      </nav>
    </div>
  </header>;
};
