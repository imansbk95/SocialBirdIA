"""
BirdX - AI-powered web scraper for viral trend detection.

LLM analysis logic using two-pass Groq API calls.
"""

import json
import time

from groq import Groq

from config.settings import ANALYSIS_MODEL, FILTER_MODEL, GROQ_API_KEY

client = Groq(api_key=GROQ_API_KEY)

_FILTER_PROMPT = (
    "You are a viral content scout. Given a web page's title and a short content excerpt, "
    "decide whether the topic has meaningful viral potential.\n\n"
    "Respond ONLY with a valid JSON object in this exact format:\n"
    '{"viral": true/false, "reason": "one sentence"}'
)

_ANALYSIS_PROMPT = (
    "You are a viral content analyst. Given a web page's content, you must:\n"
    "1. Identify the viral topic potential of the content.\n"
    "2. Summarize the topic in 2-3 sentences.\n"
    "3. Assign a viral score from 1 to 10 (10 being most viral).\n"
    "4. Identify the topic category (e.g. Tech, Lifestyle, Science, Entertainment).\n\n"
    "Respond ONLY with a valid JSON object in this exact format:\n"
    '{"summary": "...", "viral_score": <int 1-10>, "category": "..."}'
)


def _call_groq(model: str, prompt: str, retries: int = 3) -> tuple[str, dict]:
    """Call Groq API and return content along with token usage.

    Returns:
        Tuple of (content, usage_dict) where usage_dict contains:
        - prompt_tokens
        - completion_tokens
        - total_tokens
    """
    for attempt in range(retries):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1000,
            )
            content = response.choices[0].message.content
            usage = response.usage
            token_info = {
                "prompt_tokens": usage.prompt_tokens if usage else 0,
                "completion_tokens": usage.completion_tokens if usage else 0,
                "total_tokens": usage.total_tokens if usage else 0,
            }
            return content, token_info
        except Exception as e:
            if "429" in str(e) and attempt < retries - 1:
                wait = 2**attempt  # 1s, 2s, 4s
                time.sleep(wait)
            else:
                raise


def filter_relevant(raw_data: list) -> tuple[list[dict], dict]:
    """PASS 1 — llama-3.1-8b-instant. Bulk filter for viral potential. 2s delay between calls.

    Returns:
        Tuple of (filtered_items, token_usage) where token_usage has cumulative token counts.
    """
    relevant = []
    total_tokens = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

    for item in raw_data:
        content_snippet = (item.get("content") or "")[:2000]
        user_message = (
            f"URL: {item.get('url', '')}\n"
            f"Title: {item.get('title', '')}\n\n"
            f"Content:\n{content_snippet}"
        )
        prompt = f"{_FILTER_PROMPT}\n\n{user_message}"

        try:
            raw_reply, token_info = _call_groq(FILTER_MODEL, prompt)
            raw_reply = raw_reply.strip()
            result = json.loads(raw_reply)
            if result.get("viral"):
                relevant.append(item)
            total_tokens["prompt_tokens"] += token_info["prompt_tokens"]
            total_tokens["completion_tokens"] += token_info["completion_tokens"]
            total_tokens["total_tokens"] += token_info["total_tokens"]
        except json.JSONDecodeError:
            print(
                f"[analyzer] Filter JSON parse failed for {item.get('url')} — keeping item."
            )
            relevant.append(item)
        except Exception as exc:
            print(
                f"[analyzer] Filter call failed for {item.get('url')}: {exc} — keeping item."
            )
            relevant.append(item)

        time.sleep(2)

    return relevant, total_tokens


def analyze_trends(filtered_data: list) -> tuple[list[dict], dict]:
    """PASS 2 — llama-3.3-70b-versatile. Summary, viral score, category. 2s delay between calls.

    Returns:
        Tuple of (enriched_items, token_usage) where token_usage has cumulative token counts.
    """
    enriched = []
    total_tokens = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

    for item in filtered_data:
        content_snippet = (item.get("content") or "")[:4000]
        user_message = (
            f"URL: {item.get('url', '')}\n"
            f"Title: {item.get('title', '')}\n\n"
            f"Content:\n{content_snippet}"
        )
        prompt = f"{_ANALYSIS_PROMPT}\n\n{user_message}"

        try:
            raw_reply, token_info = _call_groq(ANALYSIS_MODEL, prompt)
            raw_reply = raw_reply.strip()
            analysis = json.loads(raw_reply)
            total_tokens["prompt_tokens"] += token_info["prompt_tokens"]
            total_tokens["completion_tokens"] += token_info["completion_tokens"]
            total_tokens["total_tokens"] += token_info["total_tokens"]
        except json.JSONDecodeError:
            print(
                f"[analyzer] Analysis JSON parse failed for {item.get('url')} — storing raw reply."
            )
            analysis = {
                "summary": raw_reply,
                "viral_score": None,
                "category": "Unknown",
            }
        except Exception as exc:
            print(f"[analyzer] Analysis call failed for {item.get('url')}: {exc}")
            analysis = {"summary": "", "viral_score": None, "category": "Unknown"}

        enriched.append(
            {
                **item,
                "summary": analysis.get("summary", ""),
                "viral_score": analysis.get("viral_score", 0),
                "category": analysis.get("category", "Unknown"),
            }
        )

        time.sleep(2)

    return enriched, total_tokens
