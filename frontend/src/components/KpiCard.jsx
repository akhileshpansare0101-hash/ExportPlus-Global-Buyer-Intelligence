import React from 'react';

const COLOR_STYLES = {
  blue: 'bg-blue-50 text-blue-600 dark:bg-blue-950/70 dark:text-blue-400 ring-blue-100 dark:ring-blue-900/50',
  emerald: 'bg-emerald-50 text-emerald-600 dark:bg-emerald-950/70 dark:text-emerald-400 ring-emerald-100 dark:ring-emerald-900/50',
  amber: 'bg-amber-50 text-amber-600 dark:bg-amber-950/70 dark:text-amber-400 ring-amber-100 dark:ring-amber-900/50',
  violet: 'bg-violet-50 text-violet-600 dark:bg-violet-950/70 dark:text-violet-400 ring-violet-100 dark:ring-violet-900/50',
  cyan: 'bg-cyan-50 text-cyan-600 dark:bg-cyan-950/70 dark:text-cyan-400 ring-cyan-100 dark:ring-cyan-900/50',
  rose: 'bg-rose-50 text-rose-600 dark:bg-rose-950/70 dark:text-rose-400 ring-rose-100 dark:ring-rose-900/50',
};

export function KpiCard({ title, value, subtitle, icon: Icon, color = 'blue', badge }) {
  return (
    <div className="card p-5 hover:shadow-card-hover transition-shadow duration-200 flex flex-col justify-between gap-3">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
            {title}
          </p>
          <p className="text-3xl font-bold tracking-tight text-slate-900 dark:text-white mt-1.5 tabular-nums">
            {value}
          </p>
        </div>
        {Icon && (
          <div className={`p-2.5 rounded-xl ring-1 shrink-0 ${COLOR_STYLES[color] || COLOR_STYLES.blue}`}>
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>
      <div className="flex items-center justify-between gap-2 text-xs text-slate-500 dark:text-slate-400">
        <span>{subtitle}</span>
        {badge && (
          <span className="font-semibold text-slate-700 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 px-2 py-0.5 rounded-full whitespace-nowrap">
            {badge}
          </span>
        )}
      </div>
    </div>
  );
}
