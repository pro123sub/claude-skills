import os
from anthropic import Anthropic
import time

def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Please set ANTHROPIC_API_KEY environment variable to test caching.")
        return

    client = Anthropic(api_key=api_key)

    print("Generating large context (needs to be >1024 tokens for caching to work)...")
    # Generate a large string to exceed the 1024 token minimum for Sonnet 3.5
    paragraph = "This is a dummy paragraph that is meant to take up token space. We need to ensure that the context size is well above the 1024 token threshold required by Anthropic's Claude 3.5 Sonnet model for prompt caching to take effect. By repeating this text many times, we can synthetically create a large context document. "
    large_context = paragraph * 100 # ~5000+ words, easily over 1024 tokens

    print("Sending first request (Cache Creation Expected)...")
    start_time = time.time()
    response1 = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=100,
        system=[
            {
                "type": "text",
                "text": f"Analyze the following context:\n\n<context>\n{large_context}\n</context>",
                "cache_control": {"type": "ephemeral"}
            }
        ],
        messages=[{"role": "user", "content": "What is the main topic of the context?"}]
    )
    print(f"Request 1 took {time.time() - start_time:.2f} seconds.")
    print("Token Usage for Request 1:")
    print(f"  Total Input Tokens: {response1.usage.input_tokens}")
    print(f"  Cache Creation Input Tokens: {getattr(response1.usage, 'cache_creation_input_tokens', 0)}")
    print(f"  Cache Read Input Tokens: {getattr(response1.usage, 'cache_read_input_tokens', 0)}")
    print(f"  Output Tokens: {response1.usage.output_tokens}\n")

    print("Sending second request with same context (Cache Read Expected)...")
    start_time = time.time()
    response2 = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=100,
        system=[
            {
                "type": "text",
                "text": f"Analyze the following context:\n\n<context>\n{large_context}\n</context>",
                "cache_control": {"type": "ephemeral"}
            }
        ],
        messages=[{"role": "user", "content": "Summarize the context in one sentence."}]
    )
    print(f"Request 2 took {time.time() - start_time:.2f} seconds.")
    print("Token Usage for Request 2:")
    print(f"  Total Input Tokens: {response2.usage.input_tokens}")
    print(f"  Cache Creation Input Tokens: {getattr(response2.usage, 'cache_creation_input_tokens', 0)}")
    print(f"  Cache Read Input Tokens: {getattr(response2.usage, 'cache_read_input_tokens', 0)}")
    print(f"  Output Tokens: {response2.usage.output_tokens}\n")

    cache_read = getattr(response2.usage, 'cache_read_input_tokens', 0)
    if cache_read > 0:
        print(f"✅ SUCCESS: Token caching is working! You saved {cache_read} input tokens on the second request.")
        print(f"This means you are reducing token consumption and saving costs by {(cache_read / (response2.usage.input_tokens + cache_read) * 100):.1f}% for the context tokens.")
    else:
        print("❌ WARNING: Token caching did not trigger. Ensure the context is large enough and the system prompt matches exactly.")

if __name__ == "__main__":
    main()
