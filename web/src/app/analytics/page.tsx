import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { StatsCards } from "@/components/analytics/StatsCards";
import { ViralScoreChart } from "@/components/analytics/ViralScoreChart";
import { CategoryPieChart } from "@/components/analytics/CategoryPieChart";

async function getUser() {
  const supabase = await createClient();
  const { data: { user } } = await supabase.auth.getUser();
  return user;
}

async function getUrlStats() {
  const supabase = await createClient();

  const { data: urls, error } = await supabase
    .from("scrape_results")
    .select("*")
    .order("scraped_at", { ascending: false });

  if (error || !urls) {
    console.error("Error fetching URLs:", error);
    return {
      totalUrls: 0,
      avgViralScore: 0,
      successRate: 0,
      totalTokens: 0,
      viralScoreDistribution: [],
      categoryData: [],
    };
  }

  const totalUrls = urls.length;
  const urlsWithScore = urls.filter((u) => u.viral_score !== null);
  const avgViralScore =
    urlsWithScore.length > 0
      ? urlsWithScore.reduce((sum, u) => sum + (u.viral_score || 0), 0) /
        urlsWithScore.length
      : 0;
  const successRate = totalUrls > 0 ? (urlsWithScore.length / totalUrls) * 100 : 0;
  const totalTokens = urls.reduce((sum, u) => sum + (u.total_tokens || 0), 0);

  const distribution = { "1-3": 0, "4-6": 0, "7-10": 0 };
  urlsWithScore.forEach((url) => {
    const score = url.viral_score || 0;
    if (score <= 3) distribution["1-3"]++;
    else if (score <= 6) distribution["4-6"]++;
    else distribution["7-10"]++;
  });
  const viralScoreDistribution = Object.entries(distribution).map(
    ([score, count]) => ({ score, count })
  );

  const categories: Record<string, number> = {};
  urls.forEach((url) => {
    const cat = url.category || "Unknown";
    categories[cat] = (categories[cat] || 0) + 1;
  });
  const categoryData = Object.entries(categories).map(([name, value]) => ({
    name,
    value,
  }));

  return {
    totalUrls,
    avgViralScore,
    successRate,
    totalTokens,
    viralScoreDistribution,
    categoryData,
  };
}

export default async function AnalyticsPage() {
  const user = await getUser();
  if (!user) {
    redirect("/login");
  }

  const stats = await getUrlStats();

  return (
    <div className="flex-1 p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-100">Analytics</h1>
        <p className="text-slate-400">Track your scraped URLs performance</p>
      </div>

      <div className="space-y-6">
        <StatsCards
          totalUrls={stats.totalUrls}
          avgViralScore={stats.avgViralScore}
          successRate={stats.successRate}
          totalTokens={stats.totalTokens}
        />

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <ViralScoreChart data={stats.viralScoreDistribution} />
          <CategoryPieChart data={stats.categoryData} />
        </div>
      </div>
    </div>
  );
}
