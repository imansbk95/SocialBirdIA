"use client";

import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from "recharts";

interface CategoryPieChartProps {
  data: { name: string; value: number }[];
}

const COLORS = [
  "#3b82f6",
  "#10b981",
  "#f59e0b",
  "#ef4444",
  "#8b5cf6",
  "#ec4899",
  "#06b6d4",
  "#84cc16",
];

export function CategoryPieChart({ data }: CategoryPieChartProps) {
  if (data.length === 0) {
    return (
      <div className="bg-slate-800 rounded-xl p-6 shadow-sm border border-slate-700">
        <h3 className="text-lg font-semibold mb-4 text-slate-100">Categories</h3>
        <div className="h-64 flex items-center justify-center text-slate-400">
          No data yet
        </div>
      </div>
    );
  }

  return (
    <div className="bg-slate-800 rounded-xl p-6 shadow-sm border border-slate-700">
      <h3 className="text-lg font-semibold mb-4 text-slate-100">Categories</h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              innerRadius={60}
              outerRadius={80}
              paddingAngle={2}
              dataKey="value"
            >
              {data.map((_, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                backgroundColor: "#1e293b",
                border: "1px solid #334155",
                borderRadius: "8px",
                color: "#f1f5f9"
              }}
              itemStyle={{ color: "#f1f5f9" }}
            />
            <Legend wrapperStyle={{ color: "#94a3b8" }} />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
