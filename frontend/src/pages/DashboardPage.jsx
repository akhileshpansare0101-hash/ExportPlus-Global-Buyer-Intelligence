import React, { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  Building2,
  CheckCircle2,
  Filter,
  MailCheck,
  MessageSquareReply,
  RotateCcw,
  Send,
  ShieldAlert,
  Sparkles,
} from 'lucide-react';
import { api } from '../api';
import { KpiCard } from '../components/KpiCard';
import { DemoBadge } from '../components/StatusBadge';

const PIE_COLORS = ['#2563eb', '#06b6d4', '#10b981', '#8b5cf6', '#f59e0b', '#ec4899', '#64748b'];

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl px-3.5 py-2.5 shadow-lg text-xs">
      {label && <p className="font-semibold text-slate-800 dark:text-slate-100 mb-1">{label}</p>}
      {payload.map((entry, idx) => (
        <div key={idx} className="flex items-center justify-between gap-4 py-0.5">
          <span className="flex items-center gap-1.5 text-slate-600 dark:text-slate-300">
            <span className="w-2 h-2 rounded-full" style={{ background: entry.color || entry.fill }} />
            {entry.name}
          </span>
          <span className="font-bold text-slate-900 dark:text-white tabular-nums">{entry.value}</span>
        </div>
      ))}
    </div>
  );
}

export function DashboardPage({ darkMode, onNavigate, refreshKey }) {
  const [filters, setFilters] = useState({
    country: 'All',
    product_category: 'All',
    source: 'All',
    verification_status: 'All',
  });
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  const axisColor = darkMode ? '#94a3b8' : '#64748b';
  const gridColor = darkMode ? '#1e293b' : '#e2e8f0';

  useEffect(() => {
    let active = true;
    setLoading(true);
    api.analytics(filters)
      .then((res) => {
        if (active) setData(res);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, [filters, refreshKey]);

  const kpis = data?.kpis || {};
  const opts = data?.filter_options || {};

  const resetFilters = () =>
    setFilters({
      country: 'All',
      product_category: 'All',
      source: 'All',
      verification_status: 'All',
    });

  return (
    <div className="space-y-6">
      {/* Page header + quick actions */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2.5">
            <h2 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
              Executive Buyer Intelligence
            </h2>
            <DemoBadge />
          </div>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Real-time analytics across international buyer discovery, email verification, and outreach conversion.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button onClick={() => onNavigate('api-discovery')} className="btn-secondary">
            API Discovery (Demo)
          </button>
          <button onClick={() => onNavigate('manual-discovery')} className="btn-primary">
            + Add Manual Buyer
          </button>
        </div>
      </div>

      {/* Interactive Filters Bar */}
      <div className="card p-4 flex flex-wrap items-center gap-3">
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400 pr-2">
          <Filter className="w-4 h-4 text-brand-600" />
          Filters
        </div>
        <select
          className="select-field flex-1 min-w-[140px]"
          value={filters.country}
          onChange={(e) => setFilters((f) => ({ ...f, country: e.target.value }))}
        >
          <option value="All">All Countries</option>
          {(opts.countries || []).map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <select
          className="select-field flex-1 min-w-[160px]"
          value={filters.product_category}
          onChange={(e) => setFilters((f) => ({ ...f, product_category: e.target.value }))}
        >
          <option value="All">All Products</option>
          {(opts.product_categories || []).map((p) => <option key={p} value={p}>{p}</option>)}
        </select>
        <select
          className="select-field flex-1 min-w-[145px]"
          value={filters.source}
          onChange={(e) => setFilters((f) => ({ ...f, source: e.target.value }))}
        >
          <option value="All">All Sources</option>
          {(opts.sources || []).map((s) => <option key={s} value={s}>{s}</option>)}
        </select>
        <select
          className="select-field flex-1 min-w-[145px]"
          value={filters.verification_status}
          onChange={(e) => setFilters((f) => ({ ...f, verification_status: e.target.value }))}
        >
          <option value="All">All Verification</option>
          {(opts.verification_statuses || []).map((v) => <option key={v} value={v}>{v}</option>)}
        </select>
        <button onClick={resetFilters} className="btn-secondary !px-3" title="Reset filters">
          <RotateCcw className="w-4 h-4" />
        </button>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
        <KpiCard
          title="Total Buyers Discovered"
          value={loading ? '—' : kpis.total_buyers ?? 0}
          subtitle="Across API & manual research channels"
          icon={Building2}
          color="blue"
          badge={`${(data?.by_country || []).length} countries`}
        />
        <KpiCard
          title="Verified Email Addresses"
          value={loading ? '—' : kpis.verified_emails ?? 0}
          subtitle="Ready for personalized outreach"
          icon={MailCheck}
          color="emerald"
          badge={`${kpis.verification_rate ?? 0}% rate`}
        />
        <KpiCard
          title="Unverified / Pending Emails"
          value={loading ? '—' : kpis.unverified_emails ?? 0}
          subtitle={`${kpis.invalid_emails ?? 0} invalid syntax detected`}
          icon={ShieldAlert}
          color="amber"
          badge="Needs review"
        />
        <KpiCard
          title="Total Contacted Buyers"
          value={loading ? '—' : kpis.contacted_buyers ?? 0}
          subtitle={`${kpis.follow_up_due ?? 0} flagged for follow-up`}
          icon={Send}
          color="violet"
          badge="Active pipeline"
        />
        <KpiCard
          title="Responses Received"
          value={loading ? '—' : kpis.responses_received ?? 0}
          subtitle="Replied, interested & closed outcomes"
          icon={MessageSquareReply}
          color="cyan"
          badge={`${kpis.response_rate ?? 0}% reply rate`}
        />
        <KpiCard
          title="Interested Buyers"
          value={loading ? '—' : kpis.interested_buyers ?? 0}
          subtitle="High-intent export opportunities"
          icon={Sparkles}
          color="rose"
          badge={`${kpis.interest_rate ?? 0}% conversion`}
        />
      </div>

      {/* Charts Row 1: Country Distribution + Acquisition Sources */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        <div className="card p-5 xl:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-base font-bold text-slate-900 dark:text-white">
                Buyer Distribution by Country
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Top international markets ranked by discovered buyer count
              </p>
            </div>
            <CheckCircle2 className="w-4 h-4 text-emerald-500" />
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.by_country || []} margin={{ top: 8, right: 16, left: -12, bottom: 24 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={gridColor} vertical={false} />
                <XAxis
                  dataKey="name"
                  tick={{ fill: axisColor, fontSize: 11 }}
                  angle={-22}
                  textAnchor="end"
                  interval={0}
                />
                <YAxis tick={{ fill: axisColor, fontSize: 11 }} allowDecimals={false} />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="value" name="Buyers" fill="#2563eb" radius={[6, 6, 0, 0]} maxBarSize={42}>
                  {(data?.by_country || []).map((_, idx) => (
                    <Cell key={idx} fill={idx === 0 ? '#1d4ed8' : idx < 3 ? '#2563eb' : '#60a5fa'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-5">
          <div className="mb-4">
            <h3 className="text-base font-bold text-slate-900 dark:text-white">
              Buyer Acquisition Sources
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Share of buyers from API vs manual channels
            </p>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data?.by_source || []}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="45%"
                  innerRadius={52}
                  outerRadius={82}
                  paddingAngle={3}
                >
                  {(data?.by_source || []).map((_, idx) => (
                    <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip content={<CustomTooltip />} />
                <Legend
                  verticalAlign="bottom"
                  iconType="circle"
                  wrapperStyle={{ fontSize: '11px', color: axisColor }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Charts Row 2: Outreach Funnel + Monthly Discovery Trend */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <div className="card p-5">
          <div className="mb-4">
            <h3 className="text-base font-bold text-slate-900 dark:text-white">
              Email Outreach Performance Funnel
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Conversion progression from discovery to interested buyers
            </p>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={data?.outreach_funnel || []}
                layout="vertical"
                margin={{ top: 4, right: 24, left: 20, bottom: 4 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke={gridColor} horizontal={false} />
                <XAxis type="number" tick={{ fill: axisColor, fontSize: 11 }} allowDecimals={false} />
                <YAxis type="category" dataKey="stage" tick={{ fill: axisColor, fontSize: 12 }} width={100} />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="count" name="Buyers" radius={[0, 8, 8, 0]} barSize={26}>
                  {(data?.outreach_funnel || []).map((_, idx) => (
                    <Cell key={idx} fill={['#2563eb', '#0ea5e9', '#8b5cf6', '#06b6d4', '#10b981'][idx % 5]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-5">
          <div className="mb-4">
            <h3 className="text-base font-bold text-slate-900 dark:text-white">
              Monthly Buyer Pipeline Trend
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Discovered, verified, and contacted cohorts over time
            </p>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data?.monthly_trend || []} margin={{ top: 8, right: 16, left: -12, bottom: 4 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={gridColor} />
                <XAxis dataKey="Month" tick={{ fill: axisColor, fontSize: 11 }} />
                <YAxis tick={{ fill: axisColor, fontSize: 11 }} allowDecimals={false} />
                <Tooltip content={<CustomTooltip />} />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Line type="monotone" dataKey="discovered" name="Discovered" stroke="#2563eb" strokeWidth={2.5} dot={{ r: 4 }} />
                <Line type="monotone" dataKey="verified" name="Verified" stroke="#10b981" strokeWidth={2.5} dot={{ r: 4 }} />
                <Line type="monotone" dataKey="contacted" name="Contacted" stroke="#8b5cf6" strokeWidth={2.5} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Product Category Summary */}
      <div className="card p-5">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-base font-bold text-slate-900 dark:text-white">
              Buyers by Indian Export Product Category
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Demand distribution across key export verticals
            </p>
          </div>
          <button onClick={() => onNavigate('reports')} className="text-xs font-semibold text-brand-600 dark:text-brand-400 hover:underline">
            View Full Reports →
          </button>
        </div>
        <div className="h-60">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data?.by_product || []} margin={{ top: 4, right: 16, left: -12, bottom: 32 }}>
              <CartesianGrid strokeDasharray="3 3" stroke={gridColor} vertical={false} />
              <XAxis dataKey="name" tick={{ fill: axisColor, fontSize: 10 }} angle={-18} textAnchor="end" interval={0} />
              <YAxis tick={{ fill: axisColor, fontSize: 11 }} allowDecimals={false} />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="value" name="Buyers" fill="#06b6d4" radius={[6, 6, 0, 0]} maxBarSize={44} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
