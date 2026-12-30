import React, { useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { API_ENDPOINTS, apiRequest } from '../../services/api';

// Real restaurant sample (YAZ, chicken, last 35 days). Replace with your own daily sales.
const SAMPLE = '22, 31, 24, 31, 37, 35, 61, 38, 30, 36, 35, 29, 55, 76, 15, 47, 33, 34, 32, 33, 50, 28, 27, 35, 34, 34, 39, 64, 50, 26, 47, 38, 47, 50, 45';

interface Forecast {
  model_status: string;
  disclaimer: string;
  total_7day_forecasted_demand: number;
  shortage_quantity: number;
  daily_forecast: { day_of_week: string; predicted_demand: number }[];
}

const input = 'w-full rounded-xl border border-[#E7E2D8] bg-white px-3 py-2 text-sm';

export const DemandForecastPage: React.FC = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [sales, setSales] = useState(SAMPLE);
  const [stock, setStock] = useState('50');
  const [result, setResult] = useState<Forecast | null>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const run = async () => {
    setError('');
    setResult(null);
    const history = sales.split(',').map((v) => v.trim()).filter(Boolean).map(Number);
    if (!history.length || history.some((v) => !Number.isFinite(v) || v < 0)) {
      setError('Enter sales as comma-separated numbers, one per day.');
      return;
    }
    setBusy(true);
    try {
      const login = await apiRequest<{ access_token: string }>(API_ENDPOINTS.auth.login, {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      });
      const t = new Date();
      t.setDate(t.getDate() + 1);
      const start = [t.getFullYear(), t.getMonth() + 1, t.getDate()]
        .map((n) => String(n).padStart(2, '0'))
        .join('-');
      setResult(
        await apiRequest<Forecast>(API_ENDPOINTS.ai.demand, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${login.access_token}` },
          body: JSON.stringify({
            product_id: 1,
            start_date: start,
            historical_sales: history,
            available_inventory: Number(stock),
          }),
        })
      );
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Request failed. Is the backend running?');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-4">
      <h1 className="font-display text-2xl font-bold text-forest-950">Demand Forecasting</h1>
      <div className="grid gap-3 md:grid-cols-3">
        <input className={input} placeholder="Backend donor email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <input className={input} type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} />
        <input className={input} type="number" min="0" aria-label="Current stock" placeholder="Current stock" value={stock} onChange={(e) => setStock(e.target.value)} />
      </div>
      <label className="block text-xs text-slate-500">
        Daily sales, oldest first, ending today (28+ days for the model)
        <textarea className={input} rows={4} value={sales} onChange={(e) => setSales(e.target.value)} />
      </label>
      <button className="rounded-xl bg-forest-950 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50" onClick={run} disabled={busy}>
        {busy ? 'Forecasting…' : 'Forecast 7 days'}
      </button>
      {error && <p className="text-sm text-red-600">{error}</p>}
      {result && (
        <div className="rounded-2xl border border-[#E7E2D8] bg-white p-5">
          <p className="text-sm font-semibold">
            7-day demand: {result.total_7day_forecasted_demand} · Shortage: {result.shortage_quantity}
          </p>
          <p className="mb-3 text-xs text-slate-500">{result.model_status}: {result.disclaimer}</p>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={result.daily_forecast}>
              <XAxis dataKey="day_of_week" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="predicted_demand" fill="#166534" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
};
