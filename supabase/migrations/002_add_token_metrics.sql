-- Add token usage metrics to scrape_results table

ALTER TABLE public.scrape_results 
ADD COLUMN IF NOT EXISTS prompt_tokens INTEGER,
ADD COLUMN IF NOT EXISTS completion_tokens INTEGER,
ADD COLUMN IF NOT EXISTS total_tokens INTEGER;

-- Create index for querying token usage
CREATE INDEX IF NOT EXISTS idx_scrape_results_total_tokens ON public.scrape_results(total_tokens);
