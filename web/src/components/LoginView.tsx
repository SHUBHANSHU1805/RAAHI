import { useState, type FormEvent } from 'react';
import { Route, ShieldCheck } from 'lucide-react';
import { api, setStoredToken } from '../api';
import type { User } from '../types';

interface LoginViewProps {
  onLogin: (user: User) => void;
}

const DEMO_ACCOUNTS = [
  { label: 'Admin', email: 'admin@raahi.in' },
  { label: 'Dispatcher', email: 'dispatch@raahi.in' },
  { label: 'Officer', email: 'officer@raahi.in' },
  { label: 'Driver', email: 'driver1@raahi.in' },
];

export function LoginView({ onLogin }: LoginViewProps) {
  const [email, setEmail] = useState('admin@raahi.in');
  const [password, setPassword] = useState('raahi123');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const res = await api.login(email, password);
      setStoredToken(res.access_token);
      onLogin(res.user);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to sign in');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-950 px-4">
      <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900/90 p-8 shadow-2xl">
        <div className="mb-6 flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-sky-500/15 text-sky-400 border border-sky-500/30">
            <Route className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight text-white">RAAHI</h1>
            <p className="text-xs text-slate-400">
              Real-time AI Accessibility & Highway Intelligence
            </p>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="mb-1.5 block text-xs font-medium text-slate-300">
              Email Address
            </label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-white outline-none transition focus:border-sky-500"
            />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-medium text-slate-300">
              Password
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-white outline-none transition focus:border-sky-500"
            />
          </div>

          {error && (
            <div className="rounded-xl border border-red-500/40 bg-red-500/10 px-3.5 py-2.5 text-xs text-red-300">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-sky-500 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-sky-400 disabled:opacity-60"
          >
            {loading ? 'Signing in...' : 'Sign in to Control Center'}
          </button>
        </form>

        <div className="mt-6 border-t border-slate-800 pt-5">
          <p className="mb-2.5 flex items-center gap-1.5 text-[11px] font-medium uppercase tracking-wider text-slate-400">
            <ShieldCheck className="h-3.5 w-3.5" /> Quick Demo Accounts (pw: raahi123)
          </p>
          <div className="grid grid-cols-2 gap-2">
            {DEMO_ACCOUNTS.map((acct) => (
              <button
                key={acct.email}
                type="button"
                onClick={() => {
                  setEmail(acct.email);
                  setPassword('raahi123');
                }}
                className="rounded-lg border border-slate-700 bg-slate-950/60 px-2.5 py-1.5 text-left text-xs text-slate-300 transition hover:border-sky-500/50 hover:text-white"
              >
                <span className="font-semibold">{acct.label}</span>
                <span className="block truncate text-[10px] text-slate-500">
                  {acct.email}
                </span>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
