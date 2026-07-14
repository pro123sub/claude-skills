# Claude Advanced Caching Boilerplate

Welcome to the **Claude Advanced Caching Boilerplate**! 🚀

This repository demonstrates how to build highly optimized agentic workflows using [Anthropic's Prompt Caching](https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching). When properly implemented, prompt caching can reduce your token costs by up to 90% and significantly decrease latency for repetitive tasks.

## Why Prompt Caching?
When you send a massive context (like a codebase, PDF, or complex tool schemas) to Claude multiple times, you are normally charged the full input token price each time.
By adding `"cache_control": {"type": "ephemeral"}` at strategic breakpoints, Anthropic will cache that static content for 5 minutes. Subsequent queries within that window will read from the cache, costing ~10% of the normal price and completing much faster!

## What this repo demonstrates
Anthropic allows up to **4 cache breakpoints** in a single API call. This boilerplate uses 3 breakpoints to cache:
1. **The System Prompt:** Core instructions that define the agent's persona.
2. **The Knowledge Base:** A massive external document loaded into the context window.
3. **The Tools:** Complex JSON schemas defining the tools the agent is allowed to use.

## Getting Started

### 1. Prerequisites
Ensure you have Python installed. We recommend using [`uv`](https://github.com/astral-sh/uv) for lightning-fast execution, but standard `pip` works too.

### 2. Set your API Key
Copy the example environment file and insert your API key:
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 3. Run the Boilerplate
Using `uv`:
```bash
uv run main.py
```

Using standard `pip`:
```bash
pip install -r requirements.txt # or pip install anthropic python-dotenv
python main.py
```

## How to Read the Output
The script makes two identical requests to Claude. 
- **Request 1:** You will see `cache_creation_input_tokens` equal to your total large context size. You pay the cache creation rate.
- **Request 2:** You will see `cache_read_input_tokens` equal to your context size. **You just saved 90% on this query!**
