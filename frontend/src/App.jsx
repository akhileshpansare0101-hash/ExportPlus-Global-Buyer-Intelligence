import React, { useEffect, useState } from 'react';
import {
  BarChart3,
  CheckCircle2,
  Database,
  FileSpreadsheet,
  Globe2,
  LayoutDashboard,
  MailCheck,
  Menu,
  Moon,
  PlugZap,
  Sun,
  UserPlus,
  Users,
  X,
} from 'lucide-react';
import { api } from './api';
import { DashboardPage } from './pages/DashboardPage';
import { BuyersPage } from './pages/BuyersPage';
import { ApiDiscoveryPage } from './pages/ApiDiscoveryPage';
import { ManualDiscoveryPage } from './pages/ManualDiscoveryPage';
import { EmailOutreachPage } from './pages/EmailOutreachPage';
import { ReportsExportPage } from './pages/ReportsExportPage';

const NAV_ITEMS = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'buyers', label: 'Buyer Management', icon: Users },
  { id: 'api-discovery', label: 'API Discovery', icon: PlugZap },
  { id: 'manual-discovery', label: 'Manual Discovery', icon: UserPlus },
  { id: 'email-outreach', label: 'Email & Outreach', icon: MailCheck },
  { id: 'reports', label: 'Reports & Export', icon: FileSpreadsheet },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [darkMode, setDarkMode] = useState(() => {
    try {
      return localStorage.getItem('exportplus-theme') === 'dark';
    } catch {
      return false;
    }
  });
  const [meta, setMeta] = useState(null);
  const [refreshKey, setRefreshKey] = useState(0);
  const [toast, setToast] = useState(null);

  useEffect(() => {
    const root = document.documentElement;
    if (darkMode) root.classList.add('dark');
    else root.classList.remove('dark');
    try {
      localStorage.setItem('exportplus-theme', darkMode ? 'dark' : 'light');
    } catch {
      // ignore storage errors
    }
  }, [darkMode]);

  useEffect(() => {
    api.meta().then(setMeta).catch(() => {});
  }, [refreshKey]);

  const notify = (message, type = 'info') => {
    setToast({ message, type });
    setTimeout(() => setToast((curr) => (curr?.message === message ? null : curr)), 4200);
  };

  const triggerRefresh = () => setRefreshKey((k) => k + 1);

  const navigate = (tabId) => {
    setActiveTab(tabId);
    setSidebarOpen(false);
  };

  return (
    <div className="min-h-screen flex bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      {/* Mobile Sidebar Overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-slate-950/60 backdrop-blur-sm lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed lg:sticky top-0 left-0 z-50 h-screen w-64 shrink-0 bg-white dark:bg-slate-900 border-r border-slate-200 dark:border-slate-800 flex flex-col transition-transform duration-200 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}
      >
        {/* Brand */}
        <div className="px-5 py-5 border-b border-slate-100 dark:border-slate-800 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-600 to-cyan-500 flex items-center justify-center shadow-sm">
              <Globe2 className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="font-extrabold text-base tracking-tight text-slate-900 dark:text-white leading-none">
                ExportPlus
              </h1>
              <p className="text-[10px] font-medium text-slate-500 dark:text-slate-400 mt-1 leading-tight">
                Buyer Intelligence BI
              </p>
            </div>
          </div>
          <button onClick={() => setSidebarOpen(false)} className="lg:hidden p-1 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800">
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          <p className="px-3 pt-2 pb-1 text-[10px] font-bold uppercase tracking-wider text-slate-400">
            Workspace
          </p>
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => navigate(item.id)}
                className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                  active
                    ? 'bg-brand-600 text-white shadow-sm'
                    : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/80'
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        {/* System Status Card */}
        <div className="p-3 border-t border-slate-100 dark:border-slate-800 space-y-2">
          <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200/70 dark:border-slate-700/60 text-xs space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="inline-flex items-center gap-1.5 text-slate-600 dark:text-slate-300 font-medium">
                <Database className="w-3.5 h-3.5 text-emerald-500" /> Database
              </span>
              <span className="text-[10px] font-semibold text-emerald-600 dark:text-emerald-400">
                {meta?.database?.dialect?.toUpperCase() || 'SQLITE'}
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="inline-flex items-center gap-1.5 text-slate-600 dark:text-slate-300 font-medium">
                <BarChart3 className="w-3.5 h-3.5 text-amber-500" /> External APIs
              </span>
              <span className="text-[10px] font-semibold text-amber-600 dark:text-amber-400">
                Demo Mode
              </span>
            </div>
            <p className="text-[10px] text-slate-400 pt-1 leading-snug">
              JP IT Staffing LLC Assignment
            </p>
          </div>
        </div>
      </aside>

      {/* Main Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Topbar */}
        <header className="sticky top-0 z-30 h-16 px-4 lg:px-8 bg-white/90 dark:bg-slate-900/90 backdrop-blur border-b border-slate-200 dark:border-slate-800 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 min-w-0">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800"
              aria-label="Open navigation"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="min-w-0">
              <p className="text-xs sm:text-sm font-bold text-slate-900 dark:text-white truncate">
                Global Buyer Intelligence & Export Management System
              </p>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 hidden sm:block">
                ExportPlus • Sample records are clearly labeled DEMO DATA (RFC-2606 .example domains)
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            <span className="hidden md:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-amber-100 text-amber-800 border border-amber-300/70 dark:bg-amber-950/70 dark:text-amber-300 dark:border-amber-700/70">
              DEMO DATA MODE
            </span>
            <button
              onClick={() => setDarkMode((d) => !d)}
              className="p-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-600 dark:text-slate-300 transition"
              title={darkMode ? 'Switch to light mode' : 'Switch to dark mode'}
              aria-label="Toggle theme"
            >
              {darkMode ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4" />}
            </button>
          </div>
        </header>

        {/* Page Body */}
        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-[1600px] w-full mx-auto">
          {activeTab === 'dashboard' && (
            <DashboardPage darkMode={darkMode} onNavigate={navigate} refreshKey={refreshKey} />
          )}
          {activeTab === 'buyers' && (
            <BuyersPage meta={meta} notify={notify} onDataChange={triggerRefresh} refreshKey={refreshKey} />
          )}
          {activeTab === 'api-discovery' && (
            <ApiDiscoveryPage meta={meta} notify={notify} onDataChange={triggerRefresh} />
          )}
          {activeTab === 'manual-discovery' && (
            <ManualDiscoveryPage meta={meta} notify={notify} onDataChange={triggerRefresh} refreshKey={refreshKey} />
          )}
          {activeTab === 'email-outreach' && (
            <EmailOutreachPage notify={notify} onDataChange={triggerRefresh} refreshKey={refreshKey} />
          )}
          {activeTab === 'reports' && (
            <ReportsExportPage darkMode={darkMode} refreshKey={refreshKey} />
          )}
        </main>
      </div>

      {/* Toast Notification */}
      {toast && (
        <div
          className={`fixed bottom-5 right-5 z-50 max-w-sm px-4 py-3 rounded-xl shadow-xl border text-sm font-medium flex items-center gap-2.5 animate-fade-in ${
            toast.type === 'error'
              ? 'bg-rose-600 text-white border-rose-500'
              : toast.type === 'success'
                ? 'bg-emerald-600 text-white border-emerald-500'
                : 'bg-slate-900 text-white border-slate-700'
          }`}
        >
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          <span>{toast.message}</span>
        </div>
      )}
    </div>
  );
}
