"""
Smart GTM Agent — service functions

Adapted from awesome-ai-apps/advance_ai_agents/smart_gtm_agent/app/agents.py
Changes vs original:
  - Swap langchain_nebius / ChatNebius  →  langchain_anthropic / ChatAnthropic
  - Remove SQLite persistence helpers (save_to_db, fetch_*, assemble_cached_combined)
  - Remove create_react_agent agent definitions (moved to agent/main.py)
  - Remove report_agent and generate_full_company_report
  - Remove NEBIUS_KEY env check
  - Swap scrapegraph_py  →  tavily-python (crawl + search)
"""

import os
from typing import Dict, Any, List

from dotenv import load_dotenv
from tavily import TavilyClient
from langchain_anthropic import ChatAnthropic
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise EnvironmentError("TAVILY_API_KEY must be set")

tavily = TavilyClient(api_key=TAVILY_API_KEY)
llm = ChatAnthropic(model="claude-sonnet-4-6")


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=2, max=10))
def run_smartcrawler(url: str) -> str:
    """Crawl a company website with Tavily and return an LLM-summarised report."""
    try:
        print(f"\n[Crawl] Starting for: {url}")
        result = tavily.extract(urls=[url])

        pages = result.get("results", [])
        if not pages:
            return "No content returned for URL."

        print(f"[Crawl] Completed — {len(pages)} page(s) fetched.")
        markdown_content = "\n\n".join(
            p.get("raw_content", "") for p in pages if p.get("raw_content")
        )

        prompt = (
            "You are a precise company research assistant.\n"
            "Summarize the following data into structured company insights.\n"
            "Sections: Overview, Founders, Funding, Industry, Market Size, Competitors.\n\n"
            f"{markdown_content}"
        )
        return llm.invoke(prompt).content

    except Exception as e:
        print(f"[Crawl] Exception: {e}")
        return "Exception during crawling."


def extract_company_name(url: str) -> str:
    """Extract simple company name from URL"""
    import re
    match = re.search(r"https?://(?:www\.)?([^/]+)", url)
    name = match.group(1).replace("-", " ").replace(".com", "") if match else url
    return name.title()


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def tavily_search(query: str, num_results: int = 5) -> list:
    """Tavily search with retry, returns list of result dicts."""
    print(f"\n[Search] Searching for: {query}")
    resp = tavily.search(query=query, max_results=num_results, include_raw_content=False)
    return resp.get("results", [])


def run_searchscraper(company_overview: str) -> str:
    """Fetch competitor data using Tavily search."""
    company_name_match = company_overview.split()[:3]
    company_name = " ".join(company_name_match)

    queries = [
        f"{company_name} competitors direct rivals and similar companies",
        f"{company_name} vs competitors comparison market",
    ]

    all_results = []

    try:
        for query in queries:
            results = tavily_search(query)
            for r in results:
                snippet = f"{r.get('title', '')}: {r.get('content', '')}"
                all_results.append(snippet)

        if not all_results:
            return "No competitor data found."

        combined_data = "\n\n---\n\n".join(all_results)

        prompt = (
            "You are an expert competitive intelligence analyst with deep experience in market research.\n\n"
            "MISSION: Analyze the provided search data and identify ONLY the most direct, relevant competitors.\n"
            "Focus on companies that directly compete for the same customers with similar value propositions.\n\n"
            "STRICT OUTPUT FORMAT:\n\n"
            "# 🏢 Direct Competitors Analysis\n\n"
            "## [Company Name 1]\n"
            "**🎯 Core Focus:** [What they do in 8-10 words]\n"
            "**💰 Business Model:** [Revenue model - SaaS, freemium, etc.]\n"
            "**📊 Market Position:** [Leader/Challenger/Niche - with brief context]\n"
            "**🏢 Company Size:** [Stage + employee range if known]\n"
            "**💵 Funding/Revenue:** [Latest known financial data]\n"
            "**🎯 Target Market:** [Primary customer segments]\n"
            "**⚡ Key Differentiator:** [Main competitive advantage]\n"
            "**🌍 Geographic Reach:** [Primary markets/regions]\n\n"
            "CRITICAL REQUIREMENTS:\n"
            "- Include ONLY 4-6 most relevant direct competitors\n"
            "- Each bullet point: maximum 12 words\n"
            "- Skip indirect competitors or loosely related companies\n"
            "- Use 'Not available' only if truly no data exists\n\n"
            f"COMPANY BEING ANALYZED:\n{company_overview}\n\n"
            f"SEARCH RESULTS TO ANALYZE:\n{combined_data}"
        )

        result = llm.invoke(prompt).content

        if isinstance(result, list):
            result = "\n".join(str(item) for item in result)
        else:
            result = str(result) if result else ""

        if not result or ("##" not in result and "# " not in result):
            return "❌ Unable to extract structured competitor data from search results."

        if "# 🏢 Direct Competitors Analysis" not in result:
            result = "# 🏢 Direct Competitors Analysis\n\n" + result

        return result

    except Exception as e:
        print(f"[Search] Failed: {e}")
        return "Error fetching competitor data."


def company_market_tool(url: str, feature: str = "research") -> str:
    """
    Combine SmartCrawler + SearchScraper to fetch company research and competitor insights.

    Args:
        url (str): Target company URL.
        feature (str, optional): Type of analysis requested (research, gtm, channel). Defaults to "research".

    Returns:
        str: Combined report from SmartCrawler and SearchScraper.
    """
    sc_data = run_smartcrawler(url)
    sc_content = f"## 🕷️ Crawler Data:\n{sc_data}"

    overview_lines = sc_data.splitlines()
    company_overview = " ".join(overview_lines[:2]) if overview_lines else url

    ss_data = run_searchscraper(company_overview)
    ss_content = f"\n## 🔍 Scraper Data:\n{ss_data}"

    return sc_content + ss_content
