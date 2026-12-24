import { useCallback, useEffect, useState, type FormEvent } from 'react';
import {
  AlertTriangle,
  Bell,
  LayoutDashboard,
  LogOut,
  Package,
  Plus,
  RefreshCw,
  Route as RouteIcon,
  Truck,
  Wifi,
  WifiOff,
} from 'lucide-react';
import { api, getStoredToken, setStoredToken } from './api';
import { CorridorMap } from './components/CorridorMap';
import { LoginView } from './components/LoginView';
import { StatusBadge } from './components/StatusBadge';
import type {
  DashboardSummary,
  Delivery,
  Incident,
  LiveVehicleLocation,
  NotificationItem,
  RouteItem,
  User,
  Vehicle,
} from './types';
import { useTrackingSocket, type LiveEvent } from './useTrackingSocket';

type Tab = 'overview' | 'vehicles' | 'incidents' | 'deliveries';

export function App() {
  const [user, setUser] = useState<User | null>(null);
  const [booting, setBooting] = useState(true);
  const [tab, setTab] = useState<Tab>('overview');
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [liveVehicles, setLiveVehicles] = useState<LiveVehicleLocation[]>([]);
  const [routes, setRoutes] = useState<RouteItem[]>([]);
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [deliveries, setDeliveries] = useState<Delivery[]>([]);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [loadingData, setLoadingData] = useState(false);

  // Quick-add incident form state
  const [incTitle, setIncTitle] = useState('');
  const [incType, setIncType] = useState<Incident['type']>('landslide');
  const [incSeverity, setIncSeverity] = useState<Incident['severity']>('high');
  const [incLocation, setIncLocation] = useState('');
  const [incLat, setIncLat] = useState('30.1400');
  const [incLng, setIncLng] = useState('78.5200');

  // Quick-add vehicle form state
  const [vehReg, setVehReg] = useState('');
  const [vehType, setVehType] = useState('supply_truck');
  const [vehCap, setVehCap] = useState('5');

  const refreshAll = useCallback(async () => {
    setLoadingData(true);
    try {
      const [s, v, lv, r, inc, del, notif] = await Promise.all([
        api.summary(),
        api.vehicles(),
        api.liveLocations(),
        api.routes(),
        api.incidents(),
        api.deliveries(),
        api.notifications(),
      ]);
      setSummary(s);
      setVehicles(v);
      setLiveVehicles(lv);
      setRoutes(r);
      setIncidents(inc);
      setDeliveries(del);
      setNotifications(notif);
    } finally {
      setLoadingData(false);
    }
  }, []);

  useEffect(() => {
    const token = getStoredToken();
    if (!token) {
      setBooting(false);
      return;
    }
    api
      .me()
      .then((u) => {
        setUser(u);
      })
      .catch(() => {
        setStoredToken(null);
      })
      .finally(() => setBooting(false));
  }, []);

  useEffect(() => {
    if (user) {
      void refreshAll();
    }
  }, [user, refreshAll]);

  const handleWsEvent = useCallback(
    (ev: LiveEvent) => {
      if (
        ev.event === 'gps_update' ||
        ev.event === 'incident_created' ||
        ev.event === 'incident_updated'
      ) {
        void refreshAll();
      }
    },
    [refreshAll]
  );

  const wsConnected = useTrackingSocket(Boolean(user), handleWsEvent);

  const handleLogout = () => {
    setStoredToken(null);
    setUser(null);
  };

  const handleCreateIncident = async (e: FormEvent) => {
    e.preventDefault();
    await api.createIncident({
      title: incTitle,
      type: incType,
      severity: incSeverity,
      latitude: Number(incLat),
      longitude: Number(incLng),
      location_name: incLocation || undefined,
      district: 'Tehri Garhwal',
    });
    setIncTitle('');
    setIncLocation('');
    await refreshAll();
  };

  const handleCreateVehicle = async (e: FormEvent) => {
    e.preventDefault();
    await api.createVehicle({
      registration: vehReg,
      vehicle_type: vehType,
      capacity_tons: Number(vehCap),
      status: 'idle',
    });
    setVehReg('');
    await refreshAll();
  };

  if (booting) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-950 text-sm text-slate-400">
        Loading RAAHI Control Center...
      </div>
    );
  }

  if (!user) {
    return <LoginView onLogin={(u) => setUser(u)} />;
  }

  const canManage = user.role === 'admin' || user.role === 'dispatcher';
  const navItems: { id: Tab; label: string; icon: typeof LayoutDashboard }[] = [
    { id: 'overview', label: 'Corridor Map', icon: LayoutDashboard },
    { id: 'vehicles', label: 'Vehicles', icon: Truck },
    { id: 'incidents', label: 'Incidents', icon: AlertTriangle },
    { id: 'deliveries', label: 'Deliveries', icon: Package },
  ];

  return (
    <div className="flex min-h-screen bg-slate-950 text-slate-100">
      {/* Sidebar */}
      <aside className="hidden w-64 flex-col border-r border-slate-800/80 bg-slate-900/60 p-4 md:flex">
        <div className="mb-8 flex items-center gap-3 px-2">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl border border-sky-500/30 bg-sky-500/15 text-sky-400">
            <RouteIcon className="h-5 w-5" />
          </div>
          <div>
            <div className="text-base font-bold tracking-tight text-white">RAAHI</div>
            <div className="text-[10px] uppercase tracking-widest text-slate-400">
              Uttarakhand Hub
            </div>
          </div>
        </div>

        <nav className="flex-1 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = tab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setTab(item.id)}
                className={`flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                  active
                    ? 'bg-sky-500/15 text-sky-300 border border-sky-500/30'
                    : 'text-slate-400 hover:bg-slate-800/60 hover:text-slate-100 border border-transparent'
                }`}
              >
                <Icon className="h-4 w-4" />
                {item.label}
              </button>
            );
          })}
        </nav>

        <div className="mt-auto rounded-xl border border-slate-800 bg-slate-950/60 p-3">
          <div className="text-xs font-semibold text-white">{user.name}</div>
          <div className="text-[11px] text-slate-400">
            {user.role.toUpperCase()} · {user.district ?? 'HQ'}
          </div>
          <button
            onClick={handleLogout}
            className="mt-3 flex w-full items-center justify-center gap-1.5 rounded-lg border border-slate-700 py-1.5 text-xs text-slate-300 transition hover:bg-slate-800 hover:text-white"
          >
            <LogOut className="h-3.5 w-3.5" /> Sign out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-x-hidden">
        <header className="sticky top-0 z-20 flex flex-wrap items-center justify-between gap-3 border-b border-slate-800/80 bg-slate-950/85 px-6 py-4 backdrop-blur">
          <div>
            <h1 className="text-lg font-bold text-white">
              {navItems.find((n) => n.id === tab)?.label}
            </h1>
            <p className="text-xs text-slate-400">
              NH-07 & Tehri/Srinagar Hill-Highway Intelligence
            </p>
          </div>

          <div className="flex items-center gap-2.5">
            <span
              className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-medium ${
                wsConnected
                  ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-300'
                  : 'border-slate-700 bg-slate-900 text-slate-400'
              }`}
            >
              {wsConnected ? (
                <>
                  <Wifi className="h-3.5 w-3.5" /> Live WS
                </>
              ) : (
                <>
                  <WifiOff className="h-3.5 w-3.5" /> Reconnecting
                </>
              )}
            </span>

            <button
              onClick={() => void refreshAll()}
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-sky-500/50"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${loadingData ? 'animate-spin' : ''}`} />
              Refresh
            </button>
          </div>
        </header>

        <div className="space-y-6 p-6">
          {/* Mobile Tab Bar */}
          <div className="flex gap-2 overflow-x-auto md:hidden">
            {navItems.map((item) => (
              <button
                key={item.id}
                onClick={() => setTab(item.id)}
                className={`rounded-lg px-3 py-1.5 text-xs font-medium whitespace-nowrap ${
                  tab === item.id
                    ? 'bg-sky-500 text-slate-950'
                    : 'bg-slate-900 text-slate-300'
                }`}
              >
                {item.label}
              </button>
            ))}
          </div>

          {/* KPI Strip */}
          <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <KpiCard
              label="Active Vehicles"
              value={`${summary?.active_vehicles ?? 0} / ${summary?.total_vehicles ?? 0}`}
              accent="text-sky-400"
            />
            <KpiCard
              label="In-Transit / Delayed"
              value={`${summary?.in_transit_deliveries ?? 0} · ${summary?.delayed_deliveries ?? 0}`}
              accent="text-emerald-400"
            />
            <KpiCard
              label="Open Incidents"
              value={`${summary?.open_incidents ?? 0}`}
              sub={`${summary?.critical_incidents ?? 0} critical`}
              accent="text-orange-400"
            />
            <KpiCard
              label="Unread Alerts"
              value={`${summary?.unread_notifications ?? 0}`}
              accent="text-amber-300"
            />
          </section>

          {tab === 'overview' && (
            <section className="grid gap-6 xl:grid-cols-3">
              <div className="xl:col-span-2">
                <CorridorMap
                  routes={routes}
                  vehicles={liveVehicles}
                  incidents={incidents}
                  heightClass="h-[480px]"
                />
              </div>

              <div className="flex flex-col gap-4 rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
                <div className="flex items-center justify-between">
                  <h2 className="flex items-center gap-2 text-sm font-semibold text-white">
                    <Bell className="h-4 w-4 text-amber-400" /> Recent Alerts
                  </h2>
                  <span className="text-[11px] text-slate-400">
                    {notifications.length} total
                  </span>
                </div>
                <div className="space-y-2.5 overflow-y-auto max-h-[410px] pr-1">
                  {notifications.length === 0 ? (
                    <p className="text-xs text-slate-500">No alerts yet.</p>
                  ) : (
                    notifications.map((n) => (
                      <div
                        key={n.id}
                        className={`rounded-xl border p-3 ${
                          n.is_read
                            ? 'border-slate-800 bg-slate-950/40'
                            : 'border-amber-500/30 bg-amber-500/5'
                        }`}
                      >
                        <div className="flex items-start justify-between gap-2">
                          <div className="text-xs font-semibold text-white">{n.title}</div>
                          {!n.is_read && (
                            <button
                              onClick={() =>
                                void api.markNotificationRead(n.id).then(refreshAll)
                              }
                              className="text-[10px] text-sky-400 hover:underline whitespace-nowrap"
                            >
                              Mark read
                            </button>
                          )}
                        </div>
                        <p className="mt-1 text-[11px] text-slate-400">{n.message}</p>
                      </div>
                    ))
                  )}
                </div>
              </div>
            </section>
          )}

          {tab === 'vehicles' && (
            <section className="space-y-4">
              {canManage && (
                <form
                  onSubmit={handleCreateVehicle}
                  className="flex flex-wrap items-end gap-3 rounded-2xl border border-slate-800 bg-slate-900/70 p-4"
                >
                  <div>
                    <label className="mb-1 block text-[11px] text-slate-400">
                      Registration
                    </label>
                    <input
                      required
                      placeholder="UK-07-GA-5520"
                      value={vehReg}
                      onChange={(e) => setVehReg(e.target.value)}
                      className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white outline-none focus:border-sky-500"
                    />
                  </div>
                  <div>
                    <label className="mb-1 block text-[11px] text-slate-400">Type</label>
                    <select
                      value={vehType}
                      onChange={(e) => setVehType(e.target.value)}
                      className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white"
                    >
                      <option value="supply_truck">Supply Truck</option>
                      <option value="medical_van">Medical Van</option>
                      <option value="relief_truck">Relief Truck</option>
                    </select>
                  </div>
                  <div>
                    <label className="mb-1 block text-[11px] text-slate-400">
                      Capacity (tons)
                    </label>
                    <input
                      type="number"
                      step="0.5"
                      min="0.5"
                      value={vehCap}
                      onChange={(e) => setVehCap(e.target.value)}
                      className="w-24 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white"
                    />
                  </div>
                  <button
                    type="submit"
                    className="inline-flex items-center gap-1.5 rounded-lg bg-sky-500 px-3.5 py-2 text-xs font-semibold text-slate-950 hover:bg-sky-400"
                  >
                    <Plus className="h-3.5 w-3.5" /> Add Vehicle
                  </button>
                </form>
              )}

              <div className="overflow-x-auto rounded-2xl border border-slate-800 bg-slate-900/60">
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-slate-800 text-[11px] uppercase tracking-wider text-slate-400">
                    <tr>
                      <th className="px-4 py-3">Registration</th>
                      <th className="px-4 py-3">Type</th>
                      <th className="px-4 py-3">Capacity</th>
                      <th className="px-4 py-3">Status</th>
                      {canManage && <th className="px-4 py-3">Action</th>}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/70">
                    {vehicles.map((v) => (
                      <tr key={v.id} className="hover:bg-slate-800/30">
                        <td className="px-4 py-3 font-semibold text-white">
                          {v.registration}
                        </td>
                        <td className="px-4 py-3 text-slate-300">
                          {v.vehicle_type.replace('_', ' ')}
                        </td>
                        <td className="px-4 py-3 text-slate-300">
                          {v.capacity_tons} tons
                        </td>
                        <td className="px-4 py-3">
                          <StatusBadge value={v.status} />
                        </td>
                        {canManage && (
                          <td className="px-4 py-3">
                            <select
                              value={v.status}
                              onChange={(e) =>
                                void api
                                  .updateVehicleStatus(
                                    v.id,
                                    e.target.value as Vehicle['status']
                                  )
                                  .then(refreshAll)
                              }
                              className="rounded-lg border border-slate-700 bg-slate-950 px-2 py-1 text-xs text-slate-200"
                            >
                              <option value="idle">Idle</option>
                              <option value="active">Active</option>
                              <option value="maintenance">Maintenance</option>
                            </select>
                          </td>
                        )}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          )}

          {tab === 'incidents' && (
            <section className="space-y-4">
              <form
                onSubmit={handleCreateIncident}
                className="grid gap-3 rounded-2xl border border-slate-800 bg-slate-900/70 p-4 md:grid-cols-6"
              >
                <input
                  required
                  placeholder="Incident title (e.g. Rockfall near Devprayag)"
                  value={incTitle}
                  onChange={(e) => setIncTitle(e.target.value)}
                  className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white md:col-span-2"
                />
                <input
                  placeholder="Location name"
                  value={incLocation}
                  onChange={(e) => setIncLocation(e.target.value)}
                  className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white"
                />
                <select
                  value={incType}
                  onChange={(e) => setIncType(e.target.value as Incident['type'])}
                  className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white"
                >
                  <option value="landslide">Landslide</option>
                  <option value="blocked">Blocked</option>
                  <option value="flooding">Flooding</option>
                  <option value="bridge_damage">Bridge Damage</option>
                  <option value="accident">Accident</option>
                </select>
                <select
                  value={incSeverity}
                  onChange={(e) => setIncSeverity(e.target.value as Incident['severity'])}
                  className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white"
                >
                  <option value="low">Low</option>
                  <option value="moderate">Moderate</option>
                  <option value="high">High</option>
                  <option value="critical">Critical</option>
                </select>
                <button
                  type="submit"
                  className="inline-flex items-center justify-center gap-1.5 rounded-lg bg-orange-500 px-3 py-2 text-xs font-semibold text-slate-950 hover:bg-orange-400"
                >
                  <Plus className="h-3.5 w-3.5" /> Report
                </button>
                <div className="flex gap-2 md:col-span-2">
                  <input
                    value={incLat}
                    onChange={(e) => setIncLat(e.target.value)}
                    placeholder="Lat"
                    className="w-1/2 rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-slate-300"
                  />
                  <input
                    value={incLng}
                    onChange={(e) => setIncLng(e.target.value)}
                    placeholder="Lng"
                    className="w-1/2 rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-slate-300"
                  />
                </div>
              </form>

              <div className="grid gap-4 md:grid-cols-2">
                {incidents.map((inc) => (
                  <div
                    key={inc.id}
                    className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <StatusBadge value={inc.severity} />
                        <StatusBadge value={inc.status} />
                      </div>
                      <span className="text-[11px] text-slate-500">
                        {inc.latitude.toFixed(4)}, {inc.longitude.toFixed(4)}
                      </span>
                    </div>
                    <h3 className="mt-2.5 text-sm font-semibold text-white">
                      {inc.title}
                    </h3>
                    <p className="mt-1 text-xs text-slate-400">
                      {inc.location_name ?? 'Unnamed location'} · {inc.district ?? ''}
                    </p>
                    {inc.description && (
                      <p className="mt-2 text-xs text-slate-300">{inc.description}</p>
                    )}
                    {user.role !== 'driver' && inc.status !== 'resolved' && (
                      <div className="mt-3 flex gap-2">
                        {inc.status === 'open' && (
                          <button
                            onClick={() =>
                              void api
                                .updateIncidentStatus(inc.id, 'verified')
                                .then(refreshAll)
                            }
                            className="rounded-lg border border-amber-500/40 bg-amber-500/10 px-2.5 py-1 text-[11px] font-medium text-amber-300 hover:bg-amber-500/20"
                          >
                            Verify
                          </button>
                        )}
                        <button
                          onClick={() =>
                            void api
                              .updateIncidentStatus(inc.id, 'resolved')
                              .then(refreshAll)
                          }
                          className="rounded-lg border border-emerald-500/40 bg-emerald-500/10 px-2.5 py-1 text-[11px] font-medium text-emerald-300 hover:bg-emerald-500/20"
                        >
                          Mark Resolved
                        </button>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </section>
          )}

          {tab === 'deliveries' && (
            <section className="overflow-x-auto rounded-2xl border border-slate-800 bg-slate-900/60">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-800 text-[11px] uppercase tracking-wider text-slate-400">
                  <tr>
                    <th className="px-4 py-3">Cargo</th>
                    <th className="px-4 py-3">Corridor</th>
                    <th className="px-4 py-3">Priority</th>
                    <th className="px-4 py-3">ETA</th>
                    <th className="px-4 py-3">Status</th>
                    <th className="px-4 py-3">Update</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/70">
                  {deliveries.map((d) => (
                    <tr key={d.id} className="hover:bg-slate-800/30">
                      <td className="px-4 py-3 font-medium text-white">{d.cargo_type}</td>
                      <td className="px-4 py-3 text-xs text-slate-300">
                        {d.origin_name} → {d.destination_name}
                      </td>
                      <td className="px-4 py-3">
                        <StatusBadge value={d.priority} />
                      </td>
                      <td className="px-4 py-3 text-slate-300">
                        {d.eta_minutes ? `${Math.round(d.eta_minutes)} min` : '—'}
                      </td>
                      <td className="px-4 py-3">
                        <StatusBadge value={d.status} />
                      </td>
                      <td className="px-4 py-3">
                        <select
                          value={d.status}
                          onChange={(e) =>
                            void api
                              .updateDeliveryStatus(
                                d.id,
                                e.target.value as Delivery['status']
                              )
                              .then(refreshAll)
                          }
                          className="rounded-lg border border-slate-700 bg-slate-950 px-2 py-1 text-xs text-slate-200"
                        >
                          <option value="pending">Pending</option>
                          <option value="in_transit">In Transit</option>
                          <option value="delayed">Delayed</option>
                          <option value="delivered">Delivered</option>
                        </select>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>
          )}
        </div>
      </main>
    </div>
  );
}

function KpiCard({
  label,
  value,
  sub,
  accent,
}: {
  label: string;
  value: string;
  sub?: string;
  accent: string;
}) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
      <div className="text-xs font-medium text-slate-400">{label}</div>
      <div className={`mt-2 text-2xl font-bold tracking-tight ${accent}`}>{value}</div>
      {sub && <div className="mt-1 text-[11px] text-slate-500">{sub}</div>}
    </div>
  );
}

export default App;
