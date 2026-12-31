import React, { useEffect, useState } from 'react';
import { BookOpen, Globe2, PlusCircle, Search, Share2, Ship, Users } from 'lucide-react';
import { api } from '../api';
import { DemoBadge, StatusBadge } from '../components/StatusBadge';

const MANUAL_CHANNELS = [
  { name: 'Google', icon: Search, desc: 'Search operators like "spice importer" + country + distributor email' },
  { name: 'LinkedIn', icon: Users, desc: 'Target Procurement Managers, Heads of Sourcing & Importers' },
  { name: 'Facebook', icon: Share2, desc: 'Business pages, trade groups, and wholesale buyer communities' },
  { name: 'ImportYeti', icon: Ship, desc: 'US bill-of-lading shipment history & competitor buyer reverse lookup' },
  { name: 'Trade Directory', icon: BookOpen, desc: 'Kompass, Europages, ThomasNet, Alibaba & export council listings' },
  { name: 'Company Website', icon: Globe2, desc: 'Direct contact pages, RFQs, and regional distributor portals' },
];

const INITIAL_FORM = {
  company_name: '',
  contact_person: '',
  country: 'United States',
  city: '',
  product_category: 'Spices & Herbs',
  business_website: '',
  email: '',
  phone: '',
  linkedin_url: '',
  discovery_source: 'ImportYeti',
  follow_up_date: '',
  notes: '',
};

export function ManualDiscoveryPage({ meta, notify, onDataChange, refreshKey }) {
  const [form, setForm] = useState(INITIAL_FORM);
  const [saving, setSaving] = useState(false);
  const [sourceStats, setSourceStats] = useState([]);
  const [recentManual, setRecentManual] = useState([]);

  useEffect(() => {
    api.analytics().then((res) => setSourceStats(res.by_source || [])).catch(() => {});
    api.listBuyers({ page: 1, page_size: 8, sort_by: 'created_at', sort_dir: 'desc' })
      .then((res) => setRecentManual((res.items || []).filter((b) => b.discovery_source !== 'API Discovery')))
      .catch(() => {});
  }, [refreshKey]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.company_name.trim()) return;
    setSaving(true);
    try {
      await api.createBuyer({
        ...form,
        follow_up_date: form.follow_up_date || null,
        email_verification_status: 'Unverified',
        outreach_status: 'Not Contacted',
        is_demo: false,
      });
      notify(`Saved manual buyer "${form.company_name}" from ${form.discovery_source}.`, 'success');
      setForm({ ...INITIAL_FORM, discovery_source: form.discovery_source });
      onDataChange();
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      setSaving(false);
    }
  };

  const countFor = (name) => sourceStats.find((s) => s.name === name)?.value || 0;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
          Manual Buyer Discovery
        </h2>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
          Capture researched buyers from Google, LinkedIn, Facebook, ImportYeti, trade directories, and company websites with full source attribution.
        </p>
      </div>

      {/* Source Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
        {MANUAL_CHANNELS.map((ch) => {
          const Icon = ch.icon;
          const active = form.discovery_source === ch.name;
          return (
            <button
              key={ch.name}
              type="button"
              onClick={() => setForm((f) => ({ ...f, discovery_source: ch.name }))}
              className={`card p-4 text-left transition-all ${
                active
                  ? 'ring-2 ring-brand-600 border-brand-500 bg-brand-50/40 dark:bg-brand-950/20'
                  : 'hover:border-slate-300 dark:hover:border-slate-700'
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-2.5">
                  <div className={`p-2 rounded-xl ${active ? 'bg-brand-600 text-white' : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300'}`}>
                    <Icon className="w-4 h-4" />
                  </div>
                  <div>
                    <h4 className="font-bold text-sm text-slate-900 dark:text-white">{ch.name}</h4>
                    <span className="text-[11px] text-slate-400">{countFor(ch.name)} buyers tracked</span>
                  </div>
                </div>
                {active && (
                  <span className="text-[10px] font-bold uppercase px-2 py-0.5 rounded-full bg-brand-600 text-white">
                    Selected
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-2.5">{ch.desc}</p>
            </button>
          );
        })}
      </div>

      {/* Capture Form + Recent Activity */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        <form onSubmit={handleSubmit} className="card p-6 xl:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <PlusCircle className="w-5 h-5 text-brand-600" />
              Log Manual Research Buyer
            </h3>
            <StatusBadge type="source" value={form.discovery_source} />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="label-text">Company Name *</label>
              <input className="input-field" required value={form.company_name} onChange={(e) => setForm({ ...form, company_name: e.target.value })} placeholder="e.g. Alpine Organics GmbH" />
            </div>
            <div>
              <label className="label-text">Contact Person</label>
              <input className="input-field" value={form.contact_person} onChange={(e) => setForm({ ...form, contact_person: e.target.value })} placeholder="e.g. Head of Procurement" />
            </div>
            <div>
              <label className="label-text">Country *</label>
              <input className="input-field" required list="manual-countries" value={form.country} onChange={(e) => setForm({ ...form, country: e.target.value })} />
              <datalist id="manual-countries">
                {(meta?.countries || []).map((c) => <option key={c} value={c} />)}
              </datalist>
            </div>
            <div>
              <label className="label-text">City</label>
              <input className="input-field" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} placeholder="e.g. Hamburg" />
            </div>
            <div>
              <label className="label-text">Product Category *</label>
              <select className="select-field w-full" value={form.product_category} onChange={(e) => setForm({ ...form, product_category: e.target.value })}>
                {(meta?.product_categories || ['Spices & Herbs']).map((p) => <option key={p} value={p}>{p}</option>)}
              </select>
            </div>
            <div>
              <label className="label-text">Discovery Source</label>
              <select className="select-field w-full" value={form.discovery_source} onChange={(e) => setForm({ ...form, discovery_source: e.target.value })}>
                {MANUAL_CHANNELS.map((c) => <option key={c.name} value={c.name}>{c.name}</option>)}
              </select>
            </div>
            <div>
              <label className="label-text">Email Address</label>
              <input className="input-field" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="sourcing@buyer-domain.example" />
            </div>
            <div>
              <label className="label-text">Phone Number</label>
              <input className="input-field" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} placeholder="+49-40-555-0199" />
            </div>
            <div>
              <label className="label-text">Business Website</label>
              <input className="input-field" value={form.business_website} onChange={(e) => setForm({ ...form, business_website: e.target.value })} placeholder="https://..." />
            </div>
            <div>
              <label className="label-text">LinkedIn Profile URL</label>
              <input className="input-field" value={form.linkedin_url} onChange={(e) => setForm({ ...form, linkedin_url: e.target.value })} placeholder="https://linkedin.com/in/..." />
            </div>
          </div>

          <div>
            <label className="label-text">Follow-Up Reminder Date</label>
            <input type="date" className="input-field max-w-xs" value={form.follow_up_date} onChange={(e) => setForm({ ...form, follow_up_date: e.target.value })} />
          </div>

          <div>
            <label className="label-text">Research Notes / Source Link</label>
            <textarea rows={3} className="input-field" value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} placeholder="Note shipment frequency on ImportYeti, LinkedIn title, or trade directory listing details..." />
          </div>

          <div className="flex justify-end">
            <button type="submit" disabled={saving} className="btn-primary">
              <PlusCircle className="w-4 h-4" />
              {saving ? 'Saving Buyer...' : 'Add Buyer with Source Tracking'}
            </button>
          </div>
        </form>

        {/* Recent manual buyers */}
        <div className="card p-5 space-y-3">
          <h3 className="text-base font-bold text-slate-900 dark:text-white">Recently Logged Manual Buyers</h3>
          <div className="space-y-3">
            {recentManual.length === 0 ? (
              <p className="text-xs text-slate-500">No recent manual buyers yet.</p>
            ) : recentManual.map((b) => (
              <div key={b.id} className="p-3 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/40 space-y-1.5">
                <div className="flex items-start justify-between gap-2">
                  <p className="font-semibold text-sm text-slate-900 dark:text-white leading-tight">{b.company_name}</p>
                  {b.is_demo && <DemoBadge compact />}
                </div>
                <p className="text-xs text-slate-500">{b.city}, {b.country} • {b.product_category}</p>
                <div className="flex flex-wrap items-center gap-1.5 pt-0.5">
                  <StatusBadge type="source" value={b.discovery_source} />
                  <StatusBadge type="verification" value={b.email_verification_status} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
