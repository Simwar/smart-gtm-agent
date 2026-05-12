---
description: "Fork of Arindam200/awesome-ai-apps — AI-powered Go-To-Market strategy assistant that researches companies, analyzes competitors, and generates GTM playbooks."
tags: ["gtm", "market-research", "strategy", "competitive-analysis"]
authors:
  - name: Simon Guerrier
    account: simwar
repository: github:Simwar/smart-gtm-agent
capabilities:
  - "Company research and profiling"
  - "Competitive landscape analysis"
  - "GTM playbook generation (ICP, messaging, pricing, channels)"
  - "Distribution and channel strategy"
integrations:
  - "anthropic"
  - "tavily"
---

Smart GTM Agent is your AI-powered growth co-pilot. Give it a company URL and it produces structured market intelligence, go-to-market playbooks, and channel distribution strategies — all grounded in real web data via Tavily. Based on the original [smart_gtm_agent](https://github.com/Arindam200/awesome-ai-apps/tree/main/advance_ai_agents/smart_gtm_agent) by Arindam200.

## Required API keys

### Tavily (`TAVILY_API_KEY`)
Used for both website crawling and competitor research.
1. Sign up at [app.tavily.com](https://app.tavily.com)
2. Copy your API key from the dashboard
3. Paste it into the `TAVILY_API_KEY` input when deploying

Free tier: 1,000 searches/month.

## Example prompts
- "Research https://acme.com"
- "Build a GTM playbook for https://acme.com"
- "What distribution channels should https://acme.com focus on?"
