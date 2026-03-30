"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Play, Loader2, CheckCircle, XCircle, Terminal, RefreshCw } from "lucide-react";

type ScrapeStatus = "idle" | "running" | "success" | "error";

export function RunScrapeButton() {
  const [status, setStatus] = useState<ScrapeStatus>("idle");
  const [output, setOutput] = useState("");
  const [showOutput, setShowOutput] = useState(false);
  const router = useRouter();

  const handleRunScrape = async () => {
    setStatus("running");
    setOutput("");
    setShowOutput(true);

    try {
      const response = await fetch("/api/scrape", {
        method: "POST",
      });
      const data = await response.json();

      if (data.success) {
        setStatus("success");
        setOutput(data.output || "Scrape completed successfully!");
      } else {
        setStatus("error");
        setOutput(data.error || "Unknown error occurred");
      }
    } catch (err) {
      setStatus("error");
      setOutput("Failed to connect to server");
    }
  };

  const handleGoToAnalytics = () => {
    router.push("/analytics");
  };

  const statusConfig: Record<ScrapeStatus, {
    icon: typeof Play;
    label: string;
    color: string;
    disabled: boolean;
    onClick?: () => void;
  }> = {
    idle: {
      icon: Play,
      label: "Run Scrape",
      color: "bg-blue-600 hover:bg-blue-700",
      disabled: false,
    },
    running: {
      icon: Loader2,
      label: "Scraping...",
      color: "bg-blue-600 opacity-50",
      disabled: true,
    },
    success: {
      icon: CheckCircle,
      label: "View Results",
      color: "bg-green-600 hover:bg-green-700",
      disabled: false,
      onClick: handleGoToAnalytics,
    },
    error: {
      icon: XCircle,
      label: "Retry",
      color: "bg-red-600 hover:bg-red-700",
      disabled: false,
    },
  };

  const config = statusConfig[status];
  const Icon = config.icon;

  return (
    <div className="bg-slate-800 rounded-xl p-6 shadow-sm border border-slate-700">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-lg font-semibold text-slate-100">Run Scraping</h3>
          <p className="text-sm text-slate-400">
            Execute the Python scraper to fetch and analyze URLs
          </p>
        </div>
        <button
          onClick={config.onClick || handleRunScrape}
          disabled={config.disabled}
          className={`flex items-center gap-2 px-4 py-2 text-white rounded-lg ${config.color} disabled:opacity-50 disabled:cursor-not-allowed`}
        >
          <Icon className={`w-4 h-4 ${status === "running" ? "animate-spin" : ""}`} />
          {config.label}
        </button>
      </div>

      {showOutput && (
        <div className="mt-4">
          <button
            onClick={() => setShowOutput(!showOutput)}
            className="flex items-center gap-2 text-sm text-slate-400 hover:text-slate-300"
          >
            <Terminal className="w-4 h-4" />
            {showOutput ? "Hide" : "Show"} Output
          </button>
          
          {showOutput && output && (
            <pre className="mt-2 p-4 bg-slate-900 rounded-lg text-xs text-slate-300 overflow-x-auto max-h-64">
              {output}
            </pre>
          )}
        </div>
      )}
    </div>
  );
}
