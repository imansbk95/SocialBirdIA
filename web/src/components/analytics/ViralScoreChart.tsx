"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

interface ViralScoreChartProps {
  data: { score: string; count: number }[];
}

export function ViralScoreChart({ data }: ViralScoreChartProps) {
  if (data.length === 0 || data.every(d => d.count === 0)) {
    return (
      <div className="bg-slate-800 rounded-xl p-6 shadow-sm border border-slate-700">
        <h3 className="text-lg font-semibold mb-4 text-slate-100">Viral Score Distribution</h3>
        <div className="h-64 flex items-center justify-center text-slate-400">
          No data yet
        </div>
      </div>
    );
  }

  return (
    <div className="bg-slate-800 rounded-xl p-6 shadow-sm border border-slate-700">
      <h3 className="text-lg font-semibold mb-4 text-slate-100">Viral Score Distribution</h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis
              dataKey="score"
              tick={{ fontSize: 12, fill: "#94a3b8" }}
              stroke="#475569"
            />
            <YAxis tick={{ fontSize: 12, fill: "#94a3b8" }} stroke="#475569" />
            <Tooltip
              contentStyle={{
                backgroundColor: "#1e293b",
                border: "1px solid #334155",
                borderRadius: "8px",
                color: "#f1f5f9"
              }}
              labelStyle={{ color: "#f1f5f9" }}
            />
            <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
