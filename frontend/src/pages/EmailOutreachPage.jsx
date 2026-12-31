import React, { useEffect, useState } from 'react';
import {
  CalendarClock,
  CheckCheck,
  Download,
  ExternalLink,
  Info,
  Mail,
  Plus,
  Send,
  ShieldCheck,
  Trash2,
} from 'lucide-react';
import { api } from '../api';
import { StatusBadge } from '../components/StatusBadge';

export function EmailOutreachPage({ notify, onDataChange, refreshKey }) {
  const [gmailStatus, setGmailStatus] = useState(null);
  const [templates, setTemplates] = useState([]);
  const [buyers, setBuyers] = useState([]);
  const [followUps, setFollowUps] = useState([]);
  const [logs, setLogs] = useState([]);

  const [selectedTemplateId, setSelectedTemplateId] = useState('');
  const [selectedBuyerIds, setSelectedBuyerIds] = useState([]);
  const [senderName, setSenderName] = useState('Export Sales Team');
  const [senderCompany, setSenderCompany] = useState('ExportPlus India');
  const [previews, setPreviews] = useState([]);

  const [newTplOpen, setNewTplOpen] = useState(false);
  const [tplForm, setTplForm] = useState({ name: '', category: 'Initial Outreach', subject: '', body: '' });
  const [verifying, setVerifying] = useState(false);

  const loadAll = () => {
    api.gmailStatus().then(setGmailStatus).catch(() => {});
    api.listTemplates().then((res) => {
      setTemplates(res);
      if (res.length && !selectedTemplateId) setSelectedTemplateId(String(res[0].id));
    }).catch(() => {});
    api.listBuyers({ page: 1, page_size: 100, sort_by: 'company_name', sort_dir: 'asc' })
      .then((res) => setBuyers(res.items || []))
      .catch(() => {});
    api.listFollowUps().then(setFollowUps).catch(() => {});
    api.listOutreachLogs(15).then(setLogs).catch(() => {});
  };

  useEffect(() => {
    loadAll();
  }, [refreshKey]);

  const handleRunVerification = async () => {
    setVerifying(true);
    try {
      const ids = selectedBuyerIds.length ? selectedBuyerIds : null;
      const res = await api.verifyEmails({ buyer_ids: ids });
      notify(
        `Checked ${res.checked_count} emails — Verified: ${res.counts.Verified || 0}, Unverified/Pending: ${(res.counts.Unverified || 0) + (res.counts.Pending || 0)}, Invalid: ${res.counts.Invalid || 0}.`,
        'success'
      );
      onDataChange();
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      setVerifying(false);
    }
  };

  const toggleBuyer = (id) => {
    setSelectedBuyerIds((prev) => prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]);
  };

  const handleGeneratePreviews = async () => {
    if (!selectedTemplateId || selectedBuyerIds.length === 0) {
      notify('Select a template and at least one buyer first.', 'info');
      return;
    }
    try {
      const res = await api.renderEmails({
        template_id: Number(selectedTemplateId),
        buyer_ids: selectedBuyerIds,
        sender_name: senderName,
        sender_company: senderCompany,
      });
      setPreviews(res.previews || []);
      notify(`Generated ${res.previews.length} personalized email drafts.`, 'success');
    } catch (err) {
      notify(err.message, 'error');
    }
  };

  const handleExportDrafts = async () => {
    if (!selectedTemplateId || selectedBuyerIds.length === 0) return;
    try {
      await api.downloadEmailDraftsCsv({
        template_id: Number(selectedTemplateId),
        buyer_ids: selectedBuyerIds,
        sender_name: senderName,
        sender_company: senderCompany,
      });
      await api.recordOutreach({
        buyer_ids: selectedBuyerIds,
        template_id: Number(selectedTemplateId),
        status: 'Drafted',
        channel: 'CSV Draft Export',
        notes: 'Exported personalized email drafts to CSV.',
      });
      notify('Exported drafts CSV and logged status as Drafted.', 'success');
      onDataChange();
    } catch (err) {
      notify(err.message, 'error');
    }
  };

  const handleBulkStatus = async (status) => {
    if (selectedBuyerIds.length === 0) {
      notify('Select at least one buyer first.', 'info');
      return;
    }
    try {
      await api.recordOutreach({
        buyer_ids: selectedBuyerIds,
        template_id: selectedTemplateId ? Number(selectedTemplateId) : null,
        status,
        channel: 'Manual Status Update',
        notes: `Outreach status updated to ${status}.`,
      });
      notify(`Updated ${selectedBuyerIds.length} buyer(s) to "${status}".`, 'success');
      onDataChange();
    } catch (err) {
      notify(err.message, 'error');
    }
  };

  const handleCreateTemplate = async (e) => {
    e.preventDefault();
    try {
      const created = await api.createTemplate(tplForm);
      notify(`Created template "${created.name}".`, 'success');
      setTplForm({ name: '', category: 'Initial Outreach', subject: '', body: '' });
      setNewTplOpen(false);
      setSelectedTemplateId(String(created.id));
      loadAll();
    } catch (err) {
      notify(err.message, 'error');
    }
  };

  const handleDeleteTemplate = async (id) => {
    if (!window.confirm('Delete this email template?')) return;
    try {
      await api.deleteTemplate(id);
      notify('Template deleted.', 'success');
      loadAll();
    } catch (err) {
      notify(err.message, 'error');
    }
  };

  const activeTpl = templates.find((t) => String(t.id) === String(selectedTemplateId));

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
            Email Verification & Outreach
          </h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Validate email syntax, personalize templates, export outreach drafts, track statuses, and manage follow-up reminders.
          </p>
        </div>
        <button onClick={handleRunVerification} disabled={verifying} className="btn-primary">
          <ShieldCheck className="w-4 h-4" />
          {verifying ? 'Checking...' : selectedBuyerIds.length ? `Verify Selected (${selectedBuyerIds.length})` : 'Verify All Emails'}
        </button>
      </div>

      {/* Gmail API Honest Status */}
      <div className="p-4 rounded-2xl border border-sky-200 dark:border-sky-800/70 bg-sky-50/70 dark:bg-sky-950/30 flex items-start gap-3">
        <Info className="w-5 h-5 text-sky-600 dark:text-sky-400 shrink-0 mt-0.5" />
        <div className="text-xs text-sky-900 dark:text-sky-200 space-y-1">
          <p className="font-semibold text-sm">
            Gmail API Status: {gmailStatus?.status || 'Checking...'}
          </p>
          <p>{gmailStatus?.message}</p>
        </div>
      </div>

      {/* Main Composer Grid */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        {/* Buyer Selection */}
        <div className="card p-5 xl:col-span-5 flex flex-col max-h-[540px]">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-base font-bold text-slate-900 dark:text-white">
              1. Select Buyers ({selectedBuyerIds.length})
            </h3>
            <div className="flex items-center gap-2 text-xs">
              <button
                onClick={() => setSelectedBuyerIds(buyers.filter((b) => b.email_verification_status === 'Verified').map((b) => b.id))}
                className="text-brand-600 dark:text-brand-400 hover:underline font-medium"
              >
                Verified Only
              </button>
              <span className="text-slate-300">|</span>
              <button
                onClick={() => setSelectedBuyerIds([])}
                className="text-slate-500 hover:underline"
              >
                Clear
              </button>
            </div>
          </div>

          <div className="overflow-y-auto space-y-2 pr-1 flex-1">
            {buyers.map((b) => (
              <label
                key={b.id}
                className={`flex items-start gap-2.5 p-2.5 rounded-xl border cursor-pointer transition ${
                  selectedBuyerIds.includes(b.id)
                    ? 'border-brand-400 bg-brand-50/50 dark:bg-brand-950/30'
                    : 'border-slate-100 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/40'
                }`}
              >
                <input
                  type="checkbox"
                  checked={selectedBuyerIds.includes(b.id)}
                  onChange={() => toggleBuyer(b.id)}
                  className="mt-1 rounded text-brand-600"
                />
                <div className="min-w-0 flex-1">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-xs text-slate-900 dark:text-white truncate">{b.company_name}</span>
                    <StatusBadge type="verification" value={b.email_verification_status} />
                  </div>
                  <div className="text-[11px] text-slate-500 truncate">{b.email}</div>
                  <div className="mt-1 flex items-center gap-2">
                    <span className="text-[10px] text-slate-400">{b.country}</span>
                    <StatusBadge type="outreach" value={b.outreach_status} />
                  </div>
                </div>
              </label>
            ))}
          </div>
        </div>

        {/* Templates & Action Bar */}
        <div className="card p-5 xl:col-span-7 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-bold text-slate-900 dark:text-white">
              2. Email Template & Draft Workflow
            </h3>
            <button onClick={() => setNewTplOpen((v) => !v)} className="btn-secondary !py-1.5 !text-xs">
              <Plus className="w-3.5 h-3.5" /> New Template
            </button>
          </div>

          {newTplOpen && (
            <form onSubmit={handleCreateTemplate} className="p-4 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800/50 space-y-3">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <input className="input-field !text-xs" placeholder="Template Name *" required value={tplForm.name} onChange={(e) => setTplForm({ ...tplForm, name: e.target.value })} />
                <select className="select-field !text-xs" value={tplForm.category} onChange={(e) => setTplForm({ ...tplForm, category: e.target.value })}>
                  <option>Initial Outreach</option>
                  <option>Follow-Up</option>
                  <option>Sample Offer</option>
                </select>
              </div>
              <input className="input-field !text-xs" placeholder="Subject (supports {{company_name}}, {{product_category}})" required value={tplForm.subject} onChange={(e) => setTplForm({ ...tplForm, subject: e.target.value })} />
              <textarea rows={4} className="input-field !text-xs" placeholder="Body (supports {{contact_person}}, {{company_name}}, {{country}}, {{city}}, {{product_category}}, {{sender_name}}, {{sender_company}})" required value={tplForm.body} onChange={(e) => setTplForm({ ...tplForm, body: e.target.value })} />
              <div className="flex justify-end gap-2">
                <button type="button" onClick={() => setNewTplOpen(false)} className="btn-secondary !py-1 !text-xs">Cancel</button>
                <button type="submit" className="btn-primary !py-1 !text-xs">Save Template</button>
              </div>
            </form>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div className="sm:col-span-1">
              <label className="label-text">Template</label>
              <select className="select-field w-full" value={selectedTemplateId} onChange={(e) => setSelectedTemplateId(e.target.value)}>
                {templates.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
              </select>
            </div>
            <div>
              <label className="label-text">Sender Name</label>
              <input className="input-field" value={senderName} onChange={(e) => setSenderName(e.target.value)} />
            </div>
            <div>
              <label className="label-text">Sender Company</label>
              <input className="input-field" value={senderCompany} onChange={(e) => setSenderCompany(e.target.value)} />
            </div>
          </div>

          {activeTpl && (
            <div className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/40 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold uppercase tracking-wide text-slate-500">{activeTpl.category}</span>
                <button onClick={() => handleDeleteTemplate(activeTpl.id)} className="text-rose-500 hover:text-rose-700">
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
              <p className="text-sm font-semibold text-slate-900 dark:text-white">Subject: {activeTpl.subject}</p>
              <pre className="text-xs text-slate-600 dark:text-slate-300 whitespace-pre-wrap font-sans leading-relaxed">{activeTpl.body}</pre>
            </div>
          )}

          <div className="flex flex-wrap items-center gap-2 pt-1">
            <button onClick={handleGeneratePreviews} className="btn-primary">
              <Mail className="w-4 h-4" /> Preview Personalized Drafts
            </button>
            <button onClick={handleExportDrafts} className="btn-secondary">
              <Download className="w-4 h-4" /> Export Drafts CSV
            </button>
            <div className="flex flex-wrap items-center gap-1.5 ml-auto">
              {['Sent', 'Follow-Up Needed', 'Replied', 'Interested'].map((st) => (
                <button key={st} onClick={() => handleBulkStatus(st)} className="btn-secondary !py-1.5 !px-2.5 !text-xs">
                  <CheckCheck className="w-3.5 h-3.5" /> Mark {st}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Rendered Draft Previews */}
      {previews.length > 0 && (
        <div className="card p-5 space-y-4">
          <h3 className="text-base font-bold text-slate-900 dark:text-white">
            Personalized Draft Previews ({previews.length})
          </h3>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {previews.map((p) => (
              <div key={p.buyer_id} className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 space-y-2">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <p className="font-bold text-sm text-slate-900 dark:text-white">{p.company_name}</p>
                    <p className="text-xs text-slate-500">To: {p.email}</p>
                  </div>
                  <a
                    href={`mailto:${encodeURIComponent(p.email)}?subject=${encodeURIComponent(p.subject)}&body=${encodeURIComponent(p.body)}`}
                    className="btn-secondary !py-1 !px-2.5 !text-xs"
                  >
                    Open Mail <ExternalLink className="w-3 h-3" />
                  </a>
                </div>
                <p className="text-xs font-semibold text-brand-700 dark:text-brand-400">Subject: {p.subject}</p>
                <pre className="text-xs text-slate-600 dark:text-slate-300 whitespace-pre-wrap font-sans bg-slate-50 dark:bg-slate-800/50 p-3 rounded-lg">{p.body}</pre>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Follow-ups & Logs */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <div className="card p-5">
          <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2 mb-3">
            <CalendarClock className="w-4 h-4 text-amber-500" />
            Follow-Up Reminders ({followUps.length})
          </h3>
          <div className="space-y-2 max-h-72 overflow-y-auto pr-1">
            {followUps.slice(0, 12).map((b) => (
              <div key={b.id} className="flex items-center justify-between gap-3 p-3 rounded-xl border border-slate-100 dark:border-slate-800">
                <div className="min-w-0">
                  <p className="font-semibold text-sm text-slate-900 dark:text-white truncate">{b.company_name}</p>
                  <p className="text-xs text-slate-500">{b.country} • Due: {b.follow_up_date || 'Not scheduled'}</p>
                </div>
                <StatusBadge type="outreach" value={b.outreach_status} />
              </div>
            ))}
          </div>
        </div>

        <div className="card p-5">
          <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2 mb-3">
            <Send className="w-4 h-4 text-brand-600" />
            Recent Outreach Activity
          </h3>
          <div className="space-y-2 max-h-72 overflow-y-auto pr-1">
            {logs.map((l) => (
              <div key={l.id} className="flex items-start justify-between gap-3 p-3 rounded-xl border border-slate-100 dark:border-slate-800">
                <div className="min-w-0">
                  <p className="font-semibold text-sm text-slate-900 dark:text-white truncate">{l.company_name}</p>
                  <p className="text-xs text-slate-500 truncate">{l.subject}</p>
                  <p className="text-[11px] text-slate-400 mt-0.5">{l.channel}</p>
                </div>
                <StatusBadge type="outreach" value={l.status} />
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
