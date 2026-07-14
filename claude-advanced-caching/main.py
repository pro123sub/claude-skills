import os
import time
from dotenv import load_dotenv
from anthropic import Anthropic

# Load environment variables (ensure .env exists with ANTHROPIC_API_KEY)
load_dotenv()

# Initialize the Anthropic client
api_key = os.environ.get("ANTHROPIC_API_KEY")
if not api_key:
    print("❌ ERROR: ANTHROPIC_API_KEY not found. Please copy .env.example to .env and add your key.")
    exit(1)

client = Anthropic(api_key=api_key)

def load_knowledge_base():
    """Load the massive context document."""
    file_path = os.path.join(os.path.dirname(__file__), "knowledge_base.txt")
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

def run_cached_query(client: Anthropic, knowledge_base: str, user_query: str, request_name: str):
    """
    Demonstrates a full-scale cache structure using 2 Breakpoints.
    Breakpoint 1: The system instructions.
    Breakpoint 2: The massive knowledge base context.
    """
    print(f"\n[{request_name}] Sending query to Claude 3.5 Sonnet...")
    start_time = time.time()
    
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=256,
        system=[
            # --- CACHE BREAKPOINT 1: Persona and Instructions ---
            {
                "type": "text",
                "text": "You are a highly efficient operational efficiency expert. Your goal is to optimize systems based strictly on the provided knowledge base. Keep your answers concise.",
                # We could place a cache_control here, but we'll combine it with the knowledge base for simplicity, 
                # or we can place it here to demonstrate multiple breakpoints.
                "cache_control": {"type": "ephemeral"}
            },
            # --- CACHE BREAKPOINT 2: The Massive Knowledge Base ---
            {
                "type": "text",
                "text": f"Here is the knowledge base you must consult:\n\n<knowledge_base>\n{knowledge_base}\n</knowledge_base>",
                "cache_control": {"type": "ephemeral"}
            }
        ],
        # Tool definition caching can also be placed here (Breakpoint 3). For this script, we skip tools.
        messages=[
            {
                "role": "user",
                "content": user_query
            }
        ]
    )
    
    elapsed = time.time() - start_time
    print(f"[{request_name}] Response received in {elapsed:.2f}s:")
    print(f"Response: {response.content[0].text}\n")
    
    # Extract usage metrics
    input_tokens = response.usage.input_tokens
    cache_creation = getattr(response.usage, 'cache_creation_input_tokens', 0)
    cache_read = getattr(response.usage, 'cache_read_input_tokens', 0)
    output_tokens = response.usage.output_tokens
    
    print("📊 Token Usage Metrics:")
    print(f"  Total Input Tokens:   {input_tokens}")
    print(f"  Cache Creation:       {cache_creation} (Paid at cache creation rate)")
    print(f"  Cache Read:           {cache_read} (Paid at 90% discount!)")
    print(f"  Output Tokens:        {output_tokens}")
    
    return {
        "elapsed": elapsed,
        "cache_creation": cache_creation,
        "cache_read": cache_read
    }

if __name__ == "__main__":
    kb_content = load_knowledge_base()
    
    # We multiply the KB to ensure it's easily >1024 tokens.
    # In a real project, this would be a massive codebase or 50-page PDF.
    massive_kb = kb_content * 5 
    
    print("🚀 Initializing Claude Advanced Caching Boilerplate...\n")
    
    # Request 1: Cache Miss (Creates the cache)
    metrics_1 = run_cached_query(
        client, 
        massive_kb, 
        "What is the definition of operational efficiency according to Section 1?", 
        "Request 1 (Cache Miss Expected)"
    )
    
    time.sleep(2) # Brief pause to ensure backend cache commits
    
    # Request 2: Cache Hit (Reads the cache)
    metrics_2 = run_cached_query(
        client, 
        massive_kb, 
        "What happens if the context is exactly 1023 tokens according to Section 2?", 
        "Request 2 (Cache Hit Expected)"
    )
    
    # Final Summary
    print("\n=======================================================")
    print("🏆 OPTIMIZATION RESULTS 🏆")
    print("=======================================================")
    if metrics_2["cache_read"] > 0:
        print(f"✅ Success! You cached {metrics_2['cache_read']} tokens.")
        print(f"⚡ Speedup: Request 2 was {(metrics_1['elapsed'] / metrics_2['elapsed']):.1f}x faster!")
        print("💰 Cost Savings: ~90% reduction on input tokens for the second request.")
    else:
        print("❌ Warning: Caching did not trigger. Check if your context is >1024 tokens.")
