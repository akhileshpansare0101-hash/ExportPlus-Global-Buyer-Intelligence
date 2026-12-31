import React, { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Download, FileSpreadsheet, FileText } from 'lucide-react';
import { api } from '../api';
import { DemoBadge } from '../components/StatusBadge';

const REPORT_TABS = [
  { id: 'country', label: 'Country-Wise Report' },
  { id: 'product', label: 'Product-Wise Report' },
  { id: 'verification', label: 'Email Verification Report' },
  { id: 'outreach', label: 'Outreach Performance Report' },
];

export function ReportsExportPage({ darkMode, refreshKey }) {
  const [reportType, setReportType] = useState('country');
  const [reportData, setReportData] = useState({ rows: [], total_records: 0 });
  const [loading, setLoading] = useState(true);

  const axisColor = darkMode ? '#94a3b8' : '#64748b';
  const gridColor = darkMode ? '#1e293b' : '#e2e8f0';

  useEffect(() => {
    let active = true;
    setLoading(true);
    api.getReport(reportType)
      .then((res) => { if (active) setReportData(res); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [reportType, refreshKey]);

  const rows = reportData.rows || [];
  const columns = rows.length ? Object.keys(rows[0]) : [];

  const prettyHeader = (key) =>
    key.replace(/_/g, ' ').replace(/\b\w/g, (m) => m.toUpperCase());

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2.5">
            <h2 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
              Reports & Data Exports
            </h2>
            <DemoBadge />
          </div>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Pandas-powered export analytics with styled multi-sheet Excel workbooks and UTF-8 CSV downloads.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <a href={api.exportUrl('/export/buyers.csv')} className="btn-secondary">
            <FileText className="w-4 h-4" /> Full Buyers CSV
          </a>
          <a href={api.exportUrl('/export/buyers.xlsx')} className="btn-primary">
            <FileSpreadsheet className="w-4 h-4" /> Full Workbook (.xlsx)
          </a>
        </div>
      </div>

      {/* Report Tabs */}
      <div className="flex flex-wrap items-center gap-2">
        {REPORT_TABS.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setReportType(tab.id)}
            className={`px-4 py-2 rounded-xl text-sm font-medium transition ${
              reportType === tab.id
                ? 'bg-brand-600 text-white shadow-sm'
                : 'bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Chart Preview */}
      <div className="card p-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
          <div>
            <h3 className="text-base font-bold text-slate-900 dark:text-white">
              {REPORT_TABS.find((t) => t.id === reportType)?.label}
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Aggregated from {reportData.total_records} database records using Pandas
            </p>
          </div>
          <div className="flex items-center gap-2">
            <a href={api.exportUrl(`/export/report/${reportType}.csv`)} className="btn-secondary !py-1.5 !text-xs">
              <Download className="w-3.5 h-3.5" /> Report CSV
            </a>
            <a href={api.exportUrl(`/export/report/${reportType}.xlsx`)} className="btn-secondary !py-1.5 !text-xs">
              <Download className="w-3.5 h-3.5" /> Report Excel
            </a>
          </div>
        </div>

        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={rows} margin={{ top: 8, right: 16, left: -10, bottom: 28 }}>
              <CartesianGrid strokeDasharray="3 3" stroke={gridColor} vertical={false} />
              <XAxis dataKey="dimension" tick={{ fill: axisColor, fontSize: 10 }} angle={-18} textAnchor="end" interval={0} />
              <YAxis tick={{ fill: axisColor, fontSize: 11 }} allowDecimals={false} />
              <Tooltip
                contentStyle={{
                  backgroundColor: darkMode ? '#0f172a' : '#fff',
                  borderColor: darkMode ? '#334155' : '#e2e8f0',
                  borderRadius: '12px',
                  fontSize: '12px',
                }}
              />
              <Bar dataKey="total_buyers" name="Total Buyers" fill="#2563eb" radius={[6, 6, 0, 0]} maxBarSize={42} />
              {rows[0]?.verified_emails !== undefined && (
                <Bar dataKey="verified_emails" name="Verified Emails" fill="#10b981" radius={[6, 6, 0, 0]} maxBarSize={42} />
              )}
              {rows[0]?.interested !== undefined && (
                <Bar dataKey="interested" name="Interested" fill="#8b5cf6" radius={[6, 6, 0, 0]} maxBarSize={42} />
              )}
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Report Data Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-50 dark:bg-slate-800/70 text-[11px] font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
              <tr>
                {columns.map((col) => (
                  <th key={col} className="px-3 py-2.5 whitespace-nowrap">
                    {col === 'dimension' ? 'Category' : prettyHeader(col)}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800/80">
              {loading ? (
                <tr><td colSpan={Math.max(1, columns.length)} className="px-3 py-10 text-center text-slate-500">Generating report...</td></tr>
              ) : rows.map((row, idx) => (
                <tr key={idx} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                  {columns.map((col) => (
                    <td key={col} className={`px-3 py-2.5 whitespace-nowrap ${col === 'dimension' ? 'font-semibold text-slate-900 dark:text-white' : 'tabular-nums text-slate-600 dark:text-slate-300'}`}>
                      {col.endsWith('_rate') || col.endsWith('_pct') ? `${row[col]}%` : row[col]}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
