"use client";

interface UrlListProps {
  urls: {
    id: string;
    url: string;
    name: string | null;
    active: boolean;
    created_at: string;
  }[];
}

export function UrlList({ urls }: UrlListProps) {
  if (urls.length === 0) {
    return (
      <div className="bg-slate-800 rounded-xl p-6 shadow-sm border border-slate-700">
        <p className="text-slate-400 text-center">No URLs being tracked</p>
      </div>
    );
  }

  return (
    <div className="bg-slate-800 rounded-xl shadow-sm border border-slate-700 overflow-hidden">
      <ul className="divide-y divide-slate-700">
        {urls.map((url) => (
          <li key={url.id} className="px-6 py-4 hover:bg-slate-700/50">
            <div className="flex items-center justify-between">
              <div className="flex-1 min-w-0">
                <a
                  href={url.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-400 hover:underline truncate block"
                >
                  {url.name || url.url}
                </a>
                <p className="text-sm text-slate-400 truncate">{url.url}</p>
              </div>
              <div className="ml-4 flex items-center gap-2">
                <span
                  className={`px-2 py-1 rounded-full text-xs font-medium ${
                    url.active
                      ? "bg-green-900/50 text-green-400"
                      : "bg-slate-700 text-slate-300"
                  }`}
                >
                  {url.active ? "Active" : "Paused"}
                </span>
              </div>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
