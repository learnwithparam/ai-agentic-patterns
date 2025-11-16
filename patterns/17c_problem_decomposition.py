#!/usr/bin/env python3
"""
17c - Problem Decomposition Pattern
Break complex problems into smaller, manageable sub-problems.

LEARNING OBJECTIVES:
- Learn to analyze and decompose complex problems systematically
- Understand how to identify sub-problems and dependencies
- Master planning solution order and execution sequence
- Build systems that tackle complex problems by solving simpler parts
- Learn to combine solutions from sub-problems into final answers

SUMMARY:
Problem decomposition enables your AI system to tackle complex problems by
breaking them into smaller, more manageable sub-problems. Instead of trying to
solve everything at once, the system analyzes the problem, identifies its
components, determines dependencies, and creates a plan to solve each part
systematically. This makes it possible to handle problems that would be too
complex to solve in a single step, and allows for better reasoning and
verification at each stage.

PRACTICAL USE CASES:
- Startup advisor AI that breaks "launch a product" into market research, MVP,
  and growth phases
- Homework helper that splits a multi-step word problem before solving
- Project planning system that decomposes large projects into tasks and
  milestones
- Research assistant that breaks complex research questions into sub-questions

This demonstrates:
1. Analyze complex problems
2. Break into smaller components
3. Identify sub-problems
4. Plan solution order
"""

import sys
import os
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_provider import get_llm

# Load environment variables
load_dotenv()

def problem_decomposition(problem, llm):
    """Break down complex problems into smaller parts."""
    prompt = f"""
    Break down this complex problem into smaller, manageable parts:
    
    Problem: {problem}
    
    Decompose it into:
    1. What are the main components?
    2. What are the sub-problems?
    3. What is the order of solving them?
    4. How do the parts connect?
    
    Provide a structured breakdown.
    """
    
    return llm.generate(prompt).content

def main():
    print("🔧 Problem Decomposition Pattern")
    print("=" * 40)
    
    # Get LLM
    llm = get_llm()
    print(f"Using: {llm.provider} / {llm.model}")
    
    # Test problems
    test_problems = [
        "Design a system for managing a library's book inventory",
        "Create a web application for online shopping",
        "Build a machine learning model to predict house prices"
    ]
    
    for i, problem in enumerate(test_problems):
        print(f"\n--- Test {i + 1}: {problem[:50]}... ---")
        
        result = problem_decomposition(problem, llm)
        print(f"Decomposition: {result[:300]}...")
        print("-" * 40)
    
    print(f"\n{'='*60}")
    print("✅ Problem Decomposition Pattern Summary")
    print(f"{'='*60}")
    print("✅ Demonstrated breaking complex problems into smaller parts")
    print("✅ Showed how to identify sub-problems and plan solution order")
    print("✅ Built a system that tackles complex problems systematically")
    print("✅ Provider-agnostic - works with any LLM via litellm")

if __name__ == "__main__":
    main()
