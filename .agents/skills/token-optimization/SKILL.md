---
name: token-optimization
description: Optimizes LLM and Claude API calls using prompt caching techniques to save at least 40% on input tokens. Use this skill when asked to optimize tokens, implement prompt caching, or reduce AI costs.
---

# Token Optimization Skill (Prompt Caching)

This skill teaches the agent how to structure API calls to large language models (like Claude) to optimize token usage using prompt caching. When correctly applied, prompt caching can save between 40% and 90% of input token costs for repetitive tasks.

## Core Rules for Token Optimization

When generating code that interacts with the Claude API (or other LLMs that support prompt caching), you must apply the following structural rules:

1. **Threshold Requirement:** 
   - Caching is only effective for large contexts. The cached content must be **>1024 tokens** (for Claude 3.5 Sonnet) or **>2048 tokens** (for Haiku).
   - If the context is smaller than this, caching will not trigger.

2. **Static Content First:**
   - All static content (system prompts, large context documents, codebases, tool definitions, and few-shot examples) MUST be placed at the **very beginning** of the prompt.
   - Do not interleave static and dynamic content.

3. **Cache Breakpoints:**
   - You must insert a cache control block at the end of the static content.
   - For Anthropic's API, use: `"cache_control": {"type": "ephemeral"}` on the specific message or system block you want to cache.
   - You can have up to 4 cache breakpoints in a single request.

4. **Dynamic Content Last:**
   - The user's specific query, dynamic variables, and non-repeating instructions MUST be placed at the **very end** of the prompt, after the cached content.

## Implementation Example (Python)

If a user asks you to write code to optimize their token usage using prompt caching, use this pattern:

```python
from anthropic import Anthropic
import os

client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

def optimized_api_call(user_query, massive_context_document):
    # The large, unchanging document is placed in the system prompt.
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": f"Here is the knowledge base:\n\n<kb>\n{massive_context_document}\n</kb>",
                # 🛑 CRITICAL: This enables caching for the massive context block
                "cache_control": {"type": "ephemeral"}
            }
        ],
        messages=[
            {
                # Dynamic user content goes LAST
                "role": "user",
                "content": user_query
            }
        ]
    )
    return response.content[0].text
```

## How to use this skill
If the user asks you to "optimize tokens", review their prompt construction or API call implementation. Restructure their messages array or system prompt to push all large, static documents to the top, append a `cache_control` block, and ensure the dynamic user request is at the bottom.
