"use client";

import { TrendingUp, Target, AlertCircle, Zap } from "lucide-react";

interface StatsCardsProps {
  totalUrls: number;
  avgViralScore: number;
  successRate: number;
  totalTokens: number;
}

export function StatsCards({ totalUrls, avgViralScore, successRate, totalTokens }: StatsCardsProps) {
  const stats = [
    {
      label: "Total URLs",
      value: totalUrls,
      icon: Target,
      color: "blue",
    },
    {
      label: "Avg Viral Score",
      value: avgViralScore.toFixed(1),
      icon: TrendingUp,
      color: "green",
    },
    {
      label: "Success Rate",
      value: `${successRate.toFixed(1)}%`,
      icon: AlertCircle,
      color: "purple",
    },
    {
      label: "Total Tokens",
      value: totalTokens.toLocaleString(),
      icon: Zap,
      color: "cyan",
    },
  ];

  const colorClasses: Record<string, string> = {
    blue: "bg-blue-900/50 text-blue-400",
    green: "bg-green-900/50 text-green-400",
    purple: "bg-purple-900/50 text-purple-400",
    orange: "bg-orange-900/50 text-orange-400",
    cyan: "bg-cyan-900/50 text-cyan-400",
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {stats.map((stat) => {
        const Icon = stat.icon;
        return (
          <div
            key={stat.label}
            className="bg-slate-800 rounded-xl p-6 shadow-sm border border-slate-700"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-slate-400">{stat.label}</p>
                <p className="text-2xl font-bold mt-1 text-slate-100">{stat.value}</p>
              </div>
              <div className={`p-3 rounded-lg ${colorClasses[stat.color]}`}>
                <Icon className="w-6 h-6" />
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
