import React, { useEffect, useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  Database,
  Info,
  KeyRound,
  PlugZap,
  Search,
  ShieldCheck,
  UploadCloud,
} from 'lucide-react';
import { api } from '../api';
import { DemoBadge, StatusBadge } from '../components/StatusBadge';

export function ApiDiscoveryPage({ meta, notify, onDataChange }) {
  const [connections, setConnections] = useState([]);
  const [imports, setImports] = useState([]);
  const [provider, setProvider] = useState('ImportYeti API');
  const [product, setProduct] = useState('Spices & Herbs');
  const [country, setCountry] = useState('United States');
  const [limit, setLimit] = useState(8);

  const [searching, setSearching] = useState(false);
  const [importing, setImporting] = useState(false);
  const [searchResponse, setSearchResponse] = useState(null);
  const [selectedIds, setSelectedIds] = useState([]);
  const [skipDuplicates, setSkipDuplicates] = useState(true);
  const [skipInvalid, setSkipInvalid] = useState(false);

  const [editingConn, setEditingConn] = useState(null);
  const [keyInput, setKeyInput] = useState('');
  const [urlInput, setUrlInput] = useState('');

  const loadMetaData = () => {
    api.listApiConnections().then(setConnections).catch((e) => notify(e.message, 'error'));
    api.listApiImports().then(setImports).catch((e) => notify(e.message, 'error'));
  };

  useEffect(() => {
    loadMetaData();
  }, []);

  const handleSearch = async (e) => {
    e.preventDefault();
    setSearching(true);
    try {
      const res = await api.searchApiBuyers({
        provider_name: provider,
        product_category: product,
        country,
        limit: Number(limit),
      });
      setSearchResponse(res);
      setSelectedIds(
        res.results
          .filter((r) => !r.is_duplicate && r.email_verification_status !== 'Invalid')
          .map((r) => r.temp_id)
      );
      notify(`Fetched ${res.results.length} DEMO DATA buyer candidates from ${provider}.`, 'info');
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      setSearching(false);
    }
  };

  const toggleSelect = (tempId) => {
    setSelectedIds((prev) =>
      prev.includes(tempId) ? prev.filter((id) => id !== tempId) : [...prev, tempId]
    );
  };

  const handleImport = async () => {
    if (!searchResponse || selectedIds.length === 0) return;
    setImporting(true);
    try {
      const records = searchResponse.results.filter((r) => selectedIds.includes(r.temp_id));
      const res = await api.importApiBuyers({
        provider_name: provider,
        query_product: product,
        query_country: country,
        skip_duplicates: skipDuplicates,
        skip_invalid: skipInvalid,
        records,
      });
      notify(
        `Imported ${res.imported_count} buyers (skipped ${res.duplicate_count} duplicates, ${res.invalid_skipped} invalid).`,
        'success'
      );
      loadMetaData();
      onDataChange();
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      setImporting(false);
    }
  };

  const handleSaveConnection = async (conn) => {
    try {
      await api.updateApiConnection(conn.id, {
        base_url: urlInput,
        api_key_input: keyInput,
      });
      notify(`Saved configuration for ${conn.provider_name}. Live outbound calls require backend connector activation.`, 'success');
      setEditingConn(null);
      setKeyInput('');
      loadMetaData();
    } catch (err) {
      notify(err.message, 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2.5">
            <h2 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
              API-Based Buyer Discovery
            </h2>
            <DemoBadge />
          </div>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Configure trade/contact APIs, run product & country queries, validate contacts, detect duplicates, and import cleanly.
          </p>
        </div>
      </div>

      {/* Honest integration disclaimer */}
      <div className="p-4 rounded-2xl border border-amber-200 dark:border-amber-800/70 bg-amber-50/80 dark:bg-amber-950/30 flex items-start gap-3">
        <Info className="w-5 h-5 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
        <div className="text-sm text-amber-900 dark:text-amber-200">
          <p className="font-semibold">Transparent Integration Status — Demo Mode Active</p>
          <p className="text-xs mt-1 text-amber-800/90 dark:text-amber-300/90">
            No live external trade API credentials are connected. Searches return clearly labeled synthetic{' '}
            <strong>DEMO DATA</strong> using RFC-2606 <code>.example</code> domains so you can test data validation,
            duplicate detection, and batch database import without misrepresenting mock results as live data.
          </p>
        </div>
      </div>

      {/* API Connection Cards */}
      <div>
        <h3 className="text-sm font-bold uppercase tracking-wide text-slate-500 dark:text-slate-400 mb-3 flex items-center gap-2">
          <PlugZap className="w-4 h-4 text-brand-600" />
          API Connection Configurations
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {connections.map((conn) => (
            <div key={conn.id} className="card p-4 flex flex-col justify-between gap-3">
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h4 className="font-bold text-slate-900 dark:text-white text-sm">{conn.provider_name}</h4>
                    <p className="text-xs text-slate-400">{conn.category}</p>
                  </div>
                  <span className="px-2 py-0.5 text-[11px] font-semibold rounded-full bg-amber-100 text-amber-800 dark:bg-amber-950/70 dark:text-amber-300 border border-amber-200 dark:border-amber-800 whitespace-nowrap">
                    {conn.status}
                  </span>
                </div>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-2.5 leading-relaxed">
                  {conn.notes}
                </p>
                <div className="mt-2.5 text-[11px] text-slate-400 font-mono truncate">
                  ENV: {conn.env_key_name} {conn.api_key_preview ? `(${conn.api_key_preview})` : '(not set)'}
                </div>
              </div>

              {editingConn === conn.id ? (
                <div className="space-y-2 pt-2 border-t border-slate-100 dark:border-slate-800">
                  <input
                    className="input-field !text-xs !py-1.5"
                    placeholder="Base URL"
                    value={urlInput}
                    onChange={(e) => setUrlInput(e.target.value)}
                  />
                  <input
                    className="input-field !text-xs !py-1.5"
                    type="password"
                    placeholder="Optional API key (leave empty for Demo Mode)"
                    value={keyInput}
                    onChange={(e) => setKeyInput(e.target.value)}
                  />
                  <div className="flex items-center justify-end gap-2">
                    <button onClick={() => setEditingConn(null)} className="btn-secondary !py-1 !px-2.5 !text-xs">Cancel</button>
                    <button onClick={() => handleSaveConnection(conn)} className="btn-primary !py-1 !px-2.5 !text-xs">Save</button>
                  </div>
                </div>
              ) : (
                <button
                  onClick={() => { setEditingConn(conn.id); setUrlInput(conn.base_url); setKeyInput(''); }}
                  className="btn-secondary !py-1.5 !text-xs w-full"
                >
                  <KeyRound className="w-3.5 h-3.5" /> Configure Connection
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Discovery Search Form */}
      <form onSubmit={handleSearch} className="card p-5 space-y-4">
        <div className="flex items-center gap-2">
          <Search className="w-4 h-4 text-brand-600" />
          <h3 className="text-base font-bold text-slate-900 dark:text-white">
            Query Buyer API (Product & Country)
          </h3>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 items-end">
          <div>
            <label className="label-text">Provider</label>
            <select className="select-field w-full" value={provider} onChange={(e) => setProvider(e.target.value)}>
              {connections.map((c) => <option key={c.id} value={c.provider_name}>{c.provider_name}</option>)}
            </select>
          </div>
          <div>
            <label className="label-text">Product Category</label>
            <select className="select-field w-full" value={product} onChange={(e) => setProduct(e.target.value)}>
              {(meta?.product_categories || ['Spices & Herbs']).map((p) => <option key={p} value={p}>{p}</option>)}
            </select>
          </div>
          <div>
            <label className="label-text">Target Country</label>
            <select className="select-field w-full" value={country} onChange={(e) => setCountry(e.target.value)}>
              {['United States', 'United Kingdom', 'Germany', 'UAE', 'Canada', 'Australia', 'Netherlands', 'France', 'Singapore', 'Japan', 'Saudi Arabia', 'Italy'].map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label-text">Sample Size</label>
            <input
              type="number"
              min={3}
              max={15}
              className="input-field"
              value={limit}
              onChange={(e) => setLimit(e.target.value)}
            />
          </div>
          <button type="submit" disabled={searching} className="btn-primary h-[38px]">
            <Search className="w-4 h-4" />
            {searching ? 'Running...' : 'Run Demo Search'}
          </button>
        </div>
      </form>

      {/* Search Results + Validation + Deduplication */}
      {searchResponse && (
        <div className="card overflow-hidden">
          <div className="p-5 border-b border-slate-200 dark:border-slate-800 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  Preview & Validation Queue
                </h3>
                <DemoBadge compact />
                <span className="text-xs px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">
                  {searchResponse.summary.fetched} fetched
                </span>
                <span className="text-xs px-2 py-0.5 rounded-full bg-amber-100 dark:bg-amber-950/60 text-amber-700 dark:text-amber-300">
                  {searchResponse.summary.duplicates} duplicates
                </span>
                <span className="text-xs px-2 py-0.5 rounded-full bg-rose-100 dark:bg-rose-950/60 text-rose-700 dark:text-rose-300">
                  {searchResponse.summary.with_validation_issues} validation issues
                </span>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{searchResponse.notice}</p>
            </div>
            <div className="flex flex-wrap items-center gap-3">
              <label className="inline-flex items-center gap-1.5 text-xs text-slate-600 dark:text-slate-300 cursor-pointer">
                <input type="checkbox" checked={skipDuplicates} onChange={(e) => setSkipDuplicates(e.target.checked)} className="rounded" />
                Skip duplicates
              </label>
              <label className="inline-flex items-center gap-1.5 text-xs text-slate-600 dark:text-slate-300 cursor-pointer">
                <input type="checkbox" checked={skipInvalid} onChange={(e) => setSkipInvalid(e.target.checked)} className="rounded" />
                Skip invalid emails
              </label>
              <button
                onClick={handleImport}
                disabled={importing || selectedIds.length === 0}
                className="btn-primary"
              >
                <UploadCloud className="w-4 h-4" />
                {importing ? 'Importing...' : `Import Selected (${selectedIds.length})`}
              </button>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-slate-50 dark:bg-slate-800/60 text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                <tr>
                  <th className="px-4 py-3 w-10">Pick</th>
                  <th className="px-4 py-3">Company</th>
                  <th className="px-4 py-3">Contact & Email</th>
                  <th className="px-4 py-3">Location</th>
                  <th className="px-4 py-3">Email Check</th>
                  <th className="px-4 py-3">Deduplication & Validation</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800/80">
                {searchResponse.results.map((r) => (
                  <tr key={r.temp_id} className={`${r.is_duplicate ? 'bg-amber-50/40 dark:bg-amber-950/10' : ''}`}>
                    <td className="px-4 py-3">
                      <input
                        type="checkbox"
                        checked={selectedIds.includes(r.temp_id)}
                        onChange={() => toggleSelect(r.temp_id)}
                        className="rounded border-slate-300 text-brand-600 focus:ring-brand-500"
                      />
                    </td>
                    <td className="px-4 py-3 font-semibold text-slate-900 dark:text-white whitespace-nowrap">
                      {r.company_name}
                    </td>
                    <td className="px-4 py-3">
                      <div className="text-slate-800 dark:text-slate-200">{r.contact_person}</div>
                      <div className="text-xs text-slate-500 font-mono">{r.email}</div>
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300 whitespace-nowrap">
                      {r.city}, {r.country}
                    </td>
                    <td className="px-4 py-3">
                      <StatusBadge type="verification" value={r.email_verification_status} />
                    </td>
                    <td className="px-4 py-3 text-xs">
                      {r.is_duplicate ? (
                        <span className="inline-flex items-center gap-1 text-amber-700 dark:text-amber-400 font-medium">
                          <AlertTriangle className="w-3.5 h-3.5 shrink-0" /> {r.duplicate_reason}
                        </span>
                      ) : r.validation_issues.length > 0 ? (
                        <span className="inline-flex items-center gap-1 text-rose-600 dark:text-rose-400 font-medium">
                          <AlertTriangle className="w-3.5 h-3.5 shrink-0" /> {r.validation_issues.join(' • ')}
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-emerald-600 dark:text-emerald-400 font-medium">
                          <ShieldCheck className="w-3.5 h-3.5 shrink-0" /> Clean & ready to import
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Import History */}
      <div className="card overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center gap-2">
          <Database className="w-4 h-4 text-brand-600" />
          <h3 className="text-base font-bold text-slate-900 dark:text-white">Recent API Import Logs</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 dark:bg-slate-800/60 text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
              <tr>
                <th className="px-4 py-3">Provider</th>
                <th className="px-4 py-3">Query</th>
                <th className="px-4 py-3">Mode</th>
                <th className="px-4 py-3">Fetched</th>
                <th className="px-4 py-3">Imported</th>
                <th className="px-4 py-3">Duplicates Skipped</th>
                <th className="px-4 py-3">Invalid Skipped</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800/80">
              {imports.map((log) => (
                <tr key={log.id}>
                  <td className="px-4 py-3 font-medium text-slate-900 dark:text-white">{log.provider_name}</td>
                  <td className="px-4 py-3 text-slate-600 dark:text-slate-300">{log.query_product} • {log.query_country}</td>
                  <td className="px-4 py-3"><DemoBadge compact /></td>
                  <td className="px-4 py-3 tabular-nums">{log.fetched_count}</td>
                  <td className="px-4 py-3 tabular-nums text-emerald-600 font-semibold">{log.imported_count}</td>
                  <td className="px-4 py-3 tabular-nums text-amber-600">{log.duplicate_count}</td>
                  <td className="px-4 py-3 tabular-nums text-rose-600">{log.invalid_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
