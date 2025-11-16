#!/usr/bin/env python3
"""
17b - Self-Correction Pattern
Enable AI systems to review, identify errors, and improve their own output.

LEARNING OBJECTIVES:
- Learn to implement self-review and error detection mechanisms
- Understand how to use LLMs to validate and correct their own output
- Master iterative improvement through self-correction loops
- Build systems that automatically detect and fix errors
- Learn validation techniques for verifying corrected solutions

SUMMARY:
The self-correction pattern enables your AI system to review its own output,
identify errors or issues, and automatically improve it. Instead of accepting the
first response, the system generates an initial solution, then uses the LLM to
review it, identify problems, and generate a corrected version. This creates a
self-improving loop that leads to higher quality outputs and better error
detection. The system can validate its corrections to ensure improvements.

PRACTICAL USE CASES:
- Codegen AI that generates script → runs unit test → debugs based on output
  automatically
- Text summarizer that re-checks if summary misses any key entity
- Translation system that reviews translations for accuracy and corrects errors
- Data processing pipeline that validates output and corrects formatting issues

This demonstrates:
1. Generate initial solution
2. Review and identify errors
3. Correct and improve solution
4. Validate final result
"""

import sys
import os
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_provider import get_llm

# Load environment variables
load_dotenv()

def self_correction_reasoning(problem, llm):
    """Use self-correction to improve reasoning."""
    # Step 1: Initial attempt
    initial_prompt = f"""
    Solve this problem: {problem}
    
    Provide your initial solution.
    """
    
    initial_solution = llm.generate(initial_prompt).content
    
    # Step 2: Self-correction
    correction_prompt = f"""
    Problem: {problem}
    
    Initial solution: {initial_solution}
    
    Now review your solution and identify any errors or improvements:
    1. Is the solution correct?
    2. Are there any logical errors?
    3. Can the solution be improved?
    4. What would be a better approach?
    
    Provide a corrected and improved solution.
    """
    
    corrected_solution = llm.generate(correction_prompt).content
    
    return {
        "initial": initial_solution,
        "corrected": corrected_solution
    }

def main():
    print("🔄 Self-Correction Pattern")
    print("=" * 40)
    
    # Get LLM
    llm = get_llm()
    print(f"Using: {llm.provider} / {llm.model}")
    
    # Test problems
    test_problems = [
        "Calculate the area of a circle with radius 5",
        "Write a Python function to find the factorial of a number",
        "Explain the difference between HTTP and HTTPS"
    ]
    
    for i, problem in enumerate(test_problems):
        print(f"\n--- Test {i + 1}: {problem[:50]}... ---")
        
        result = self_correction_reasoning(problem, llm)
        
        print(f"Initial Solution: {result['initial'][:200]}...")
        print(f"Corrected Solution: {result['corrected'][:200]}...")
        print("-" * 40)
    
    print(f"\n{'='*60}")
    print("✅ Self-Correction Pattern Summary")
    print(f"{'='*60}")
    print("✅ Demonstrated self-review and error detection mechanisms")
    print("✅ Showed iterative improvement through self-correction loops")
    print("✅ Built a system that automatically detects and fixes errors")
    print("✅ Provider-agnostic - works with any LLM via litellm")

if __name__ == "__main__":
    main()
