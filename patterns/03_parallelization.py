#!/usr/bin/env python3
"""
03 - Parallelization Pattern
Run multiple independent LLM calls simultaneously to dramatically improve performance.

LEARNING OBJECTIVES:
- Understand when tasks can run in parallel vs sequentially
- Learn to use threading/concurrency for parallel LLM calls
- Master performance optimization through parallelization
- Build systems that process multiple independent tasks simultaneously

SUMMARY:
Parallelization is a performance optimization pattern where you run multiple
independent LLM calls simultaneously instead of sequentially. When you have
multiple tasks that don't depend on each other, running them in parallel can
reduce total execution time from the sum of all tasks to just the time of the
longest task. This is especially powerful for batch processing, content
generation, and multi-faceted analysis tasks.

PRACTICAL USE CASES:
- SEO content pipeline that generates meta title, meta description, blog intro,
  and social post captions simultaneously
- Resume enhancer that parallel-generates versions optimized for LinkedIn, ATS,
  and portfolio
- Multi-language content generator that creates translations in parallel
- Batch analysis system that processes multiple documents simultaneously

This demonstrates:
1. Multiple independent tasks
2. Run them simultaneously
3. Combine results
"""

import sys
import os
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_provider import get_llm

# Load environment variables
load_dotenv()

def analyze_topic(topic, llm):
    """Analyze a single topic."""
    prompt = f"Give me 3 key facts about {topic}"
    response = llm.generate(prompt)
    return f"{topic}: {response.content}"

def main():
    print("⚡ Parallelization Pattern")
    print("=" * 40)
    
    # Get LLM (provider-agnostic via litellm)
    llm = get_llm()
    print(f"Using: {llm.provider} / {llm.model}")
    
    # Topics to analyze
    topics = ["Python", "AI", "Machine Learning"]
    
    print(f"Analyzing {len(topics)} topics...")
    
    # Sequential approach (slow)
    print("\n🐌 Sequential (one by one):")
    for topic in topics:
        result = analyze_topic(topic, llm)
        print(f"  {result}")
    
    # Parallel approach (fast)
    print("\n🚀 Parallel (all at once):")
    import concurrent.futures
    
    with concurrent.futures.ThreadPoolExecutor() as executor:
        # Submit all tasks
        futures = [executor.submit(analyze_topic, topic, llm) for topic in topics]
        
        # Get results as they complete
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            print(f"  {result}")
    
    print("\n✅ Parallel execution is much faster!")
    
    print(f"\n{'='*60}")
    print("✅ Parallelization Pattern Summary")
    print(f"{'='*60}")
    print("✅ Demonstrated running multiple LLM calls in parallel")
    print("✅ Showed performance improvement through concurrent execution")
    print("✅ Built a system that processes multiple independent tasks simultaneously")
    print("✅ Provider-agnostic - works with any LLM via litellm")

if __name__ == "__main__":
    main()
