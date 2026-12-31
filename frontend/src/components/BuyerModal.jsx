import React, { useEffect, useState } from 'react';
import { X } from 'lucide-react';

const EMPTY_FORM = {
  company_name: '',
  contact_person: '',
  country: 'United States',
  city: '',
  product_category: 'Spices & Herbs',
  business_website: '',
  email: '',
  phone: '',
  linkedin_url: '',
  discovery_source: 'Google',
  email_verification_status: 'Unverified',
  outreach_status: 'Not Contacted',
  follow_up_date: '',
  notes: '',
  is_demo: false,
};

export function BuyerModal({ isOpen, onClose, onSave, initialData, meta, saving }) {
  const [form, setForm] = useState(EMPTY_FORM);
  const [error, setError] = useState('');

  useEffect(() => {
    if (initialData) {
      setForm({
        ...EMPTY_FORM,
        ...initialData,
        follow_up_date: initialData.follow_up_date || '',
      });
    } else {
      setForm(EMPTY_FORM);
    }
    setError('');
  }, [initialData, isOpen]);

  if (!isOpen) return null;

  const setField = (key, val) => setForm((prev) => ({ ...prev, [key]: val }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.company_name.trim() || !form.country.trim() || !form.product_category.trim()) {
      setError('Company name, country, and product category are required.');
      return;
    }
    setError('');
    try {
      await onSave({
        ...form,
        follow_up_date: form.follow_up_date || null,
      });
    } catch (err) {
      setError(err.message || 'Failed to save buyer.');
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/60 backdrop-blur-sm">
      <div className="card w-full max-w-3xl max-h-[90vh] overflow-hidden flex flex-col shadow-2xl">
        <div className="px-6 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
          <div>
            <h3 className="text-lg font-bold text-slate-900 dark:text-white">
              {initialData ? 'Edit Buyer Record' : 'Add New Buyer'}
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              All updates sync directly to the database and live dashboard analytics.
            </p>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-500 transition"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="overflow-y-auto p-6 space-y-5">
          {error && (
            <div className="p-3 rounded-xl bg-rose-50 dark:bg-rose-950/60 border border-rose-200 dark:border-rose-800 text-sm text-rose-700 dark:text-rose-300">
              {error}
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="label-text">Company Name *</label>
              <input
                className="input-field"
                value={form.company_name}
                onChange={(e) => setField('company_name', e.target.value)}
                placeholder="e.g. Harborview Spice Imports LLC"
                required
              />
            </div>
            <div>
              <label className="label-text">Contact Person</label>
              <input
                className="input-field"
                value={form.contact_person}
                onChange={(e) => setField('contact_person', e.target.value)}
                placeholder="e.g. Procurement Manager"
              />
            </div>
            <div>
              <label className="label-text">Country *</label>
              <input
                className="input-field"
                list="country-suggestions"
                value={form.country}
                onChange={(e) => setField('country', e.target.value)}
                required
              />
              <datalist id="country-suggestions">
                {(meta?.countries || []).map((c) => <option key={c} value={c} />)}
              </datalist>
            </div>
            <div>
              <label className="label-text">City</label>
              <input
                className="input-field"
                value={form.city}
                onChange={(e) => setField('city', e.target.value)}
                placeholder="e.g. Houston"
              />
            </div>
            <div>
              <label className="label-text">Product Category *</label>
              <select
                className="select-field w-full"
                value={form.product_category}
                onChange={(e) => setField('product_category', e.target.value)}
              >
                {(meta?.product_categories || ['Spices & Herbs']).map((p) => (
                  <option key={p} value={p}>{p}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label-text">Discovery Source</label>
              <select
                className="select-field w-full"
                value={form.discovery_source}
                onChange={(e) => setField('discovery_source', e.target.value)}
              >
                {(meta?.discovery_sources || ['Google']).map((s) => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label-text">Email Address</label>
              <input
                className="input-field"
                type="text"
                value={form.email}
                onChange={(e) => setField('email', e.target.value)}
                placeholder="buyer@company-demo.example"
              />
            </div>
            <div>
              <label className="label-text">Phone Number</label>
              <input
                className="input-field"
                value={form.phone}
                onChange={(e) => setField('phone', e.target.value)}
                placeholder="+1-555-010-2000"
              />
            </div>
            <div>
              <label className="label-text">Business Website</label>
              <input
                className="input-field"
                value={form.business_website}
                onChange={(e) => setField('business_website', e.target.value)}
                placeholder="https://company-demo.example"
              />
            </div>
            <div>
              <label className="label-text">LinkedIn Profile</label>
              <input
                className="input-field"
                value={form.linkedin_url}
                onChange={(e) => setField('linkedin_url', e.target.value)}
                placeholder="https://www.linkedin.com/company/..."
              />
            </div>
            <div>
              <label className="label-text">Email Verification</label>
              <select
                className="select-field w-full"
                value={form.email_verification_status}
                onChange={(e) => setField('email_verification_status', e.target.value)}
              >
                {(meta?.verification_statuses || ['Unverified']).map((v) => (
                  <option key={v} value={v}>{v}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label-text">Outreach Status</label>
              <select
                className="select-field w-full"
                value={form.outreach_status}
                onChange={(e) => setField('outreach_status', e.target.value)}
              >
                {(meta?.outreach_statuses || ['Not Contacted']).map((s) => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label-text">Follow-Up Date</label>
              <input
                className="input-field"
                type="date"
                value={form.follow_up_date}
                onChange={(e) => setField('follow_up_date', e.target.value)}
              />
            </div>
            <div className="flex items-end pb-2">
              <label className="inline-flex items-center gap-2 text-sm text-slate-600 dark:text-slate-300 cursor-pointer">
                <input
                  type="checkbox"
                  checked={form.is_demo}
                  onChange={(e) => setField('is_demo', e.target.checked)}
                  className="rounded border-slate-300 text-brand-600 focus:ring-brand-500"
                />
                Tag this record as DEMO DATA
              </label>
            </div>
          </div>

          <div>
            <label className="label-text">Research Notes</label>
            <textarea
              rows={3}
              className="input-field"
              value={form.notes}
              onChange={(e) => setField('notes', e.target.value)}
              placeholder="Import history, HS codes, shipment frequency, or outreach context..."
            />
          </div>

          <div className="pt-2 flex items-center justify-end gap-3 border-t border-slate-200 dark:border-slate-800">
            <button type="button" onClick={onClose} className="btn-secondary">
              Cancel
            </button>
            <button type="submit" disabled={saving} className="btn-primary">
              {saving ? 'Saving...' : initialData ? 'Save Changes' : 'Create Buyer'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
