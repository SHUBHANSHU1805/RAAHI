export function StatusBadge({ value }: { value: string }) {
  const styles: Record<string, string> = {
    // Incident severities
    critical: 'bg-red-500/15 text-red-300 border-red-500/40',
    high: 'bg-orange-500/15 text-orange-300 border-orange-500/40',
    moderate: 'bg-amber-500/15 text-amber-300 border-amber-500/40',
    low: 'bg-sky-500/15 text-sky-300 border-sky-500/40',
    // Statuses
    open: 'bg-red-500/15 text-red-300 border-red-500/30',
    verified: 'bg-amber-500/15 text-amber-300 border-amber-500/30',
    resolved: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
    active: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
    in_transit: 'bg-sky-500/15 text-sky-300 border-sky-500/30',
    delayed: 'bg-orange-500/15 text-orange-300 border-orange-500/30',
    delivered: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
    pending: 'bg-slate-500/20 text-slate-300 border-slate-500/30',
    idle: 'bg-slate-500/20 text-slate-300 border-slate-500/30',
    maintenance: 'bg-purple-500/15 text-purple-300 border-purple-500/30',
    emergency: 'bg-red-500/20 text-red-200 border-red-500/40',
    normal: 'bg-slate-500/20 text-slate-300 border-slate-500/30',
    cancelled: 'bg-zinc-600/20 text-zinc-400 border-zinc-600/30',
  };

  const cls = styles[value] ?? 'bg-slate-500/20 text-slate-300 border-slate-500/30';
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-[11px] font-medium uppercase tracking-wide ${cls}`}
    >
      {value.replace('_', ' ')}
    </span>
  );
}
