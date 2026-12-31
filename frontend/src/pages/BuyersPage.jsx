import React, { useEffect, useState } from 'react';
import {
  ArrowUpDown,
  ChevronLeft,
  ChevronRight,
  Download,
  Edit3,
  ExternalLink,
  Mail,
  Plus,
  Search,
  Trash2,
} from 'lucide-react';
import { api } from '../api';
import { BuyerModal } from '../components/BuyerModal';
import { DemoBadge, StatusBadge } from '../components/StatusBadge';

export function BuyersPage({ meta, notify, onDataChange, refreshKey }) {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);

  const [search, setSearch] = useState('');
  const [country, setCountry] = useState('All');
  const [productCategory, setProductCategory] = useState('All');
  const [source, setSource] = useState('All');
  const [verification, setVerification] = useState('All');
  const [outreach, setOutreach] = useState('All');
  const [sortBy, setSortBy] = useState('created_at');
  const [sortDir, setSortDir] = useState('desc');

  const [modalOpen, setModalOpen] = useState(false);
  const [editingBuyer, setEditingBuyer] = useState(null);
  const [saving, setSaving] = useState(false);

  const activeFilters = {
    search,
    country,
    product_category: productCategory,
    source,
    verification_status: verification,
    outreach_status: outreach,
  };

  useEffect(() => {
    let active = true;
    setLoading(true);
    api.listBuyers({
      ...activeFilters,
      sort_by: sortBy,
      sort_dir: sortDir,
      page,
      page_size: 10,
    })
      .then((res) => {
        if (!active) return;
        setItems(res.items || []);
        setTotal(res.total || 0);
        setTotalPages(res.total_pages || 1);
      })
      .catch((err) => notify(err.message, 'error'))
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [search, country, productCategory, source, verification, outreach, sortBy, sortDir, page, refreshKey]);

  const toggleSort = (field) => {
    if (sortBy === field) {
      setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'));
    } else {
      setSortBy(field);
      setSortDir('asc');
    }
    setPage(1);
  };

  const handleSave = async (payload) => {
    setSaving(true);
    try {
      if (editingBuyer) {
        await api.updateBuyer(editingBuyer.id, payload);
        notify(`Updated buyer "${payload.company_name}".`, 'success');
      } else {
        await api.createBuyer(payload);
        notify(`Added buyer "${payload.company_name}".`, 'success');
      }
      setModalOpen(false);
      setEditingBuyer(null);
      onDataChange();
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (buyer) => {
    if (!window.confirm(`Delete "${buyer.company_name}" from the database?`)) return;
    try {
      await api.deleteBuyer(buyer.id);
      notify(`Deleted "${buyer.company_name}".`, 'success');
      onDataChange();
    } catch (err) {
      notify(err.message, 'error');
    }
  };

  const SortHeader = ({ field, children }) => (
    <button
      onClick={() => toggleSort(field)}
      className="inline-flex items-center gap-1 hover:text-slate-900 dark:hover:text-white transition whitespace-nowrap"
    >
      {children}
      <ArrowUpDown className={`w-3.5 h-3.5 ${sortBy === field ? 'text-brand-600' : 'opacity-40'}`} />
    </button>
  );

  return (
    <div className="space-y-5">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2.5">
            <h2 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
              Buyer Management
            </h2>
            <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-slate-200/80 dark:bg-slate-800 text-slate-700 dark:text-slate-300">
              {total} records
            </span>
          </div>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Add, edit, delete, search, filter, sort, and export international buyer records.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <a href={api.exportUrl('/export/buyers.csv', activeFilters)} className="btn-secondary">
            <Download className="w-4 h-4" />
            CSV
          </a>
          <a href={api.exportUrl('/export/buyers.xlsx', activeFilters)} className="btn-secondary">
            <Download className="w-4 h-4" />
            Excel
          </a>
          <button
            onClick={() => { setEditingBuyer(null); setModalOpen(true); }}
            className="btn-primary"
          >
            <Plus className="w-4 h-4" />
            Add Buyer
          </button>
        </div>
      </div>

      {/* Search & Filters */}
      <div className="card p-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3">
        <div className="relative lg:col-span-2">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            className="input-field !pl-9"
            placeholder="Search company, contact, email, city..."
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1); }}
          />
        </div>
        <select className="select-field" value={country} onChange={(e) => { setCountry(e.target.value); setPage(1); }}>
          <option value="All">All Countries</option>
          {(meta?.countries || []).map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <select className="select-field" value={productCategory} onChange={(e) => { setProductCategory(e.target.value); setPage(1); }}>
          <option value="All">All Products</option>
          {(meta?.product_categories || []).map((p) => <option key={p} value={p}>{p}</option>)}
        </select>
        <select className="select-field" value={verification} onChange={(e) => { setVerification(e.target.value); setPage(1); }}>
          <option value="All">All Email Status</option>
          {(meta?.verification_statuses || []).map((v) => <option key={v} value={v}>{v}</option>)}
        </select>
        <select className="select-field" value={outreach} onChange={(e) => { setOutreach(e.target.value); setPage(1); }}>
          <option value="All">All Outreach</option>
          {(meta?.outreach_statuses || []).map((o) => <option key={o} value={o}>{o}</option>)}
        </select>
      </div>

      {/* Responsive Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 dark:bg-slate-800/70 text-[11px] font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400 border-b border-slate-200 dark:border-slate-800">
              <tr>
                <th className="px-3 py-3"><SortHeader field="company_name">Company</SortHeader></th>
                <th className="px-3 py-3"><SortHeader field="contact_person">Contact</SortHeader></th>
                <th className="px-3 py-3"><SortHeader field="country">Location</SortHeader></th>
                <th className="px-3 py-3"><SortHeader field="product_category">Product</SortHeader></th>
                <th className="px-3 py-3">Email</th>
                <th className="px-3 py-3"><SortHeader field="discovery_source">Source</SortHeader></th>
                <th className="px-3 py-3"><SortHeader field="email_verification_status">Check</SortHeader></th>
                <th className="px-3 py-3"><SortHeader field="outreach_status">Outreach</SortHeader></th>
                <th className="px-3 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800/80 text-xs">
              {loading ? (
                <tr>
                  <td colSpan={9} className="px-4 py-12 text-center text-slate-500">
                    Loading buyers...
                  </td>
                </tr>
              ) : items.length === 0 ? (
                <tr>
                  <td colSpan={9} className="px-4 py-12 text-center text-slate-500">
                    No buyers match your current search and filter criteria.
                  </td>
                </tr>
              ) : (
                items.map((buyer) => (
                  <tr key={buyer.id} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/40 transition-colors">
                    <td className="px-3 py-3 max-w-[205px]">
                      <div className="font-semibold text-slate-900 dark:text-white truncate" title={buyer.company_name}>
                        {buyer.company_name}
                      </div>
                      <div className="flex flex-wrap items-center gap-2 mt-1 text-[11px] text-slate-400">
                        {buyer.is_demo && <DemoBadge compact />}
                        {buyer.business_website && (
                          <a href={buyer.business_website} target="_blank" rel="noreferrer" className="hover:text-brand-600 inline-flex items-center gap-0.5">
                            Web <ExternalLink className="w-2.5 h-2.5" />
                          </a>
                        )}
                        {buyer.linkedin_url && (
                          <a href={buyer.linkedin_url} target="_blank" rel="noreferrer" className="hover:text-brand-600 inline-flex items-center gap-0.5">
                            LI <ExternalLink className="w-2.5 h-2.5" />
                          </a>
                        )}
                      </div>
                    </td>
                    <td className="px-3 py-3 text-slate-700 dark:text-slate-300 whitespace-nowrap">
                      {buyer.contact_person || '—'}
                    </td>
                    <td className="px-3 py-3 whitespace-nowrap">
                      <div className="font-medium text-slate-800 dark:text-slate-200">{buyer.country}</div>
                      <div className="text-[11px] text-slate-400">{buyer.city}</div>
                    </td>
                    <td className="px-3 py-3 text-slate-700 dark:text-slate-300 max-w-[145px] truncate" title={buyer.product_category}>
                      {buyer.product_category}
                    </td>
                    <td className="px-3 py-3 max-w-[165px]">
                      <div className="flex items-center gap-1 text-slate-700 dark:text-slate-300">
                        <Mail className="w-3 h-3 text-slate-400 shrink-0" />
                        <span className="truncate" title={buyer.email}>{buyer.email || '—'}</span>
                      </div>
                      <div className="text-[11px] text-slate-400 mt-0.5">{buyer.phone || 'No phone'}</div>
                    </td>
                    <td className="px-3 py-3">
                      <StatusBadge type="source" value={buyer.discovery_source} />
                    </td>
                    <td className="px-3 py-3">
                      <StatusBadge type="verification" value={buyer.email_verification_status} />
                    </td>
                    <td className="px-3 py-3">
                      <StatusBadge type="outreach" value={buyer.outreach_status} />
                    </td>
                    <td className="px-3 py-3">
                      <div className="flex items-center justify-end gap-1">
                        <button
                          onClick={() => { setEditingBuyer(buyer); setModalOpen(true); }}
                          className="p-1.5 rounded-lg hover:bg-slate-200/70 dark:hover:bg-slate-700 text-slate-600 dark:text-slate-300 transition"
                          title="Edit buyer"
                        >
                          <Edit3 className="w-3.5 h-3.5" />
                        </button>
                        <button
                          onClick={() => handleDelete(buyer)}
                          className="p-1.5 rounded-lg hover:bg-rose-100 dark:hover:bg-rose-950/70 text-rose-600 dark:text-rose-400 transition"
                          title="Delete buyer"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        <div className="px-4 py-3 border-t border-slate-200 dark:border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs text-slate-500 dark:text-slate-400">
          <div className="flex items-center gap-3">
            <span>
              Page <strong className="text-slate-800 dark:text-slate-200">{page}</strong> of{' '}
              <strong className="text-slate-800 dark:text-slate-200">{totalPages}</strong> ({total} total buyers)
            </span>
            <select
              className="select-field !py-1 !text-xs"
              value={source}
              onChange={(e) => { setSource(e.target.value); setPage(1); }}
            >
              <option value="All">Source: All</option>
              {(meta?.discovery_sources || []).map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={page <= 1}
              className="btn-secondary !px-2.5 !py-1.5 !text-xs"
            >
              <ChevronLeft className="w-4 h-4" /> Prev
            </button>
            <button
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              disabled={page >= totalPages}
              className="btn-secondary !px-2.5 !py-1.5 !text-xs"
            >
              Next <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      <BuyerModal
        isOpen={modalOpen}
        onClose={() => { setModalOpen(false); setEditingBuyer(null); }}
        onSave={handleSave}
        initialData={editingBuyer}
        meta={meta}
        saving={saving}
      />
    </div>
  );
}
