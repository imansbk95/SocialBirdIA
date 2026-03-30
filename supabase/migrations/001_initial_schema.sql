-- BirdX Dashboard Schema
-- Apply this migration to your Supabase project

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create profiles table (extends auth.users)
CREATE TABLE public.profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create tracked_urls table
CREATE TABLE public.tracked_urls (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE NOT NULL,
    url TEXT NOT NULL,
    name TEXT,
    active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create scrape_results table
CREATE TABLE public.scrape_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    url_id UUID REFERENCES public.tracked_urls(id) ON DELETE CASCADE,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE NOT NULL,
    url TEXT NOT NULL,
    title TEXT,
    content TEXT,
    summary TEXT,
    viral_score INTEGER,
    category TEXT,
    status TEXT DEFAULT 'success',
    error_message TEXT,
    scraped_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes
CREATE INDEX idx_tracked_urls_user_id ON public.tracked_urls(user_id);
CREATE INDEX idx_scrape_results_user_id ON public.scrape_results(user_id);
CREATE INDEX idx_scrape_results_url_id ON public.scrape_results(url_id);
CREATE INDEX idx_scrape_results_scraped_at ON public.scrape_results(scraped_at DESC);

-- Enable RLS
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.tracked_urls ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.scrape_results ENABLE ROW LEVEL SECURITY;

-- RLS Policies for profiles
CREATE POLICY "Users can view their own profile" ON public.profiles
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update their own profile" ON public.profiles
    FOR UPDATE USING (auth.uid() = id);

CREATE POLICY "Insert own profile" ON public.profiles
    FOR INSERT WITH CHECK (auth.uid() = id);

-- RLS Policies for tracked_urls
CREATE POLICY "Users can view own tracked URLs" ON public.tracked_urls
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own tracked URLs" ON public.tracked_urls
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own tracked URLs" ON public.tracked_urls
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can delete own tracked URLs" ON public.tracked_urls
    FOR DELETE USING (auth.uid() = user_id);

-- RLS Policies for scrape_results
CREATE POLICY "Users can view own scrape results" ON public.scrape_results
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own scrape results" ON public.scrape_results
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can delete own scrape results" ON public.scrape_results
    FOR DELETE USING (auth.uid() = user_id);

-- Create function to handle new user signup
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.profiles (id, email)
    VALUES (NEW.id, NEW.email);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Create trigger for new user signup
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();
