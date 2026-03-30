import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { UrlList } from "@/components/urls/UrlList";
import { AddUrlForm } from "@/components/urls/AddUrlForm";
import { RunScrapeButton } from "@/components/urls/RunScrapeButton";

async function getUser() {
  const supabase = await createClient();
  const { data: { user } } = await supabase.auth.getUser();
  return user;
}

async function getUrls() {
  const supabase = await createClient();

  const { data: trackedUrls, error: urlsError } = await supabase
    .from("tracked_urls")
    .select("*")
    .order("created_at", { ascending: false });

  const { data: scrapeResults, error: resultsError } = await supabase
    .from("scrape_results")
    .select("*")
    .order("scraped_at", { ascending: false })
    .limit(20);

  if (urlsError || resultsError) {
    console.error("Error fetching URLs:", urlsError, resultsError);
    return { trackedUrls: [], scrapeResults: [] };
  }

  return {
    trackedUrls: trackedUrls || [],
    scrapeResults: scrapeResults || [],
  };
}

export default async function UrlsPage() {
  const user = await getUser();
  if (!user) {
    redirect("/login");
  }
  const { trackedUrls, scrapeResults } = await getUrls();

  return (
    <div className="flex-1 p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-100">URLs</h1>
        <p className="text-slate-400">Manage your tracked URLs and view results</p>
      </div>

      <div className="space-y-6">
        <RunScrapeButton />

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div>
            <h2 className="text-lg font-semibold mb-4 text-slate-100">Tracked URLs</h2>
            <UrlList urls={trackedUrls} />
          </div>
          <div>
            <h2 className="text-lg font-semibold mb-4 text-slate-100">Add New URL</h2>
            <AddUrlForm />
          </div>
        </div>

        <div>
          <h2 className="text-lg font-semibold mb-4 text-slate-100">Recent Scrape Results</h2>
          <ScrapeResultsList results={scrapeResults} />
        </div>
      </div>
    </div>
  );
}

function ScrapeResultsList({
  results,
}: {
  results: {
    id: string;
    url: string;
    title: string | null;
    viral_score: number | null;
    category: string | null;
    status: string;
    scraped_at: string;
  }[];
}) {
  if (results.length === 0) {
    return (
      <div className="bg-slate-800 rounded-xl p-6 shadow-sm border border-slate-700">
        <p className="text-slate-400 text-center">No scrape results yet</p>
      </div>
    );
  }

  return (
    <div className="bg-slate-800 rounded-xl shadow-sm border border-slate-700 overflow-hidden">
      <table className="w-full">
        <thead className="bg-slate-900 border-b border-slate-700">
          <tr>
            <th className="text-left px-6 py-3 text-sm font-medium text-slate-400">URL</th>
            <th className="text-left px-6 py-3 text-sm font-medium text-slate-400">Title</th>
            <th className="text-left px-6 py-3 text-sm font-medium text-slate-400">Score</th>
            <th className="text-left px-6 py-3 text-sm font-medium text-slate-400">Category</th>
            <th className="text-left px-6 py-3 text-sm font-medium text-slate-400">Status</th>
            <th className="text-left px-6 py-3 text-sm font-medium text-slate-400">Date</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-700">
          {results.map((result) => (
            <tr key={result.id} className="hover:bg-slate-700/50">
              <td className="px-6 py-4">
                <a
                  href={result.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-400 hover:underline truncate max-w-xs block"
                >
                  {result.url}
                </a>
              </td>
              <td className="px-6 py-4 text-slate-300 truncate max-w-xs">
                {result.title || "-"}
              </td>
              <td className="px-6 py-4">
                {result.viral_score !== null ? (
                  <span
                    className={`px-2 py-1 rounded-full text-xs font-medium ${
                      result.viral_score >= 7
                        ? "bg-green-900/50 text-green-400"
                        : result.viral_score >= 4
                        ? "bg-yellow-900/50 text-yellow-400"
                        : "bg-red-900/50 text-red-400"
                    }`}
                  >
                    {result.viral_score}
                  </span>
                ) : (
                  "-"
                )}
              </td>
              <td className="px-6 py-4 text-slate-300">
                {result.category || "-"}
              </td>
              <td className="px-6 py-4">
                <span
                  className={`px-2 py-1 rounded-full text-xs font-medium ${
                    result.status === "success"
                      ? "bg-green-900/50 text-green-400"
                      : "bg-red-900/50 text-red-400"
                  }`}
                >
                  {result.status}
                </span>
              </td>
              <td className="px-6 py-4 text-slate-400 text-sm">
                {new Date(result.scraped_at).toLocaleDateString()}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
