#!/usr/bin/env python3
"""
01 - Prompt Chaining Pattern
Chain prompts together to break complex tasks into sequential steps.

LEARNING OBJECTIVES:
- Understand how to break complex tasks into sequential LLM calls
- Learn to pass outputs from one prompt as input to the next
- Master the art of decomposing multi-step workflows
- Build pipelines where each step refines or transforms the previous output

SUMMARY:
Prompt chaining is a fundamental pattern where you break a complex task into
multiple sequential steps, with each step using the output of the previous step
as input. This allows you to build sophisticated workflows by composing simple
LLM calls. Each step can focus on a specific transformation: extraction,
summarization, formatting, or analysis.

PRACTICAL USE CASES:
- Automated RFP writer that extracts requirements from client brief → summarizes
  key needs → generates full proposal draft with cover letter and deliverables
- FAQ summarizer that extracts answers from docs → reformats → writes
  human-friendly version
- Content pipeline: extract data → structure it → format for different platforms
- Document processor: parse text → extract entities → generate structured reports

This demonstrates:
1. Extract information from text
2. Transform it into structured format
"""

import sys
import os
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_provider import get_llm

# Load environment variables
load_dotenv()

def main():
    print("🔗 Prompt Chaining Pattern")
    print("=" * 40)
    
    # Get LLM (provider-agnostic via litellm)
    llm = get_llm()
    print(f"Using: {llm.provider} / {llm.model}")
    
    # Input text
    text = "The laptop has an Intel i7 processor, 16GB RAM, and 512GB SSD."
    print(f"Input: {text}")
    
    # Step 1: Extract specifications
    print("\nStep 1: Extracting specs...")
    extract_prompt = f"Extract the technical specifications from: {text}"
    specs = llm.generate(extract_prompt).content
    print(f"Extracted: {specs}")
    
    # Step 2: Format as JSON
    print("\nStep 2: Formatting as JSON...")
    json_prompt = f"Convert these specs to JSON: {specs}"
    result = llm.generate(json_prompt).content
    print(f"JSON: {result}")
    
    print(f"\n{'='*60}")
    print("✅ Prompt Chaining Pattern Summary")
    print(f"{'='*60}")
    print("✅ Demonstrated breaking complex tasks into sequential steps")
    print("✅ Showed how to pass outputs from one prompt as input to the next")
    print("✅ Built a pipeline that extracts and transforms data")
    print("✅ Provider-agnostic - works with any LLM via litellm")

if __name__ == "__main__":
    main()