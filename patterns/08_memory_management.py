#!/usr/bin/env python3
"""
08 - Memory Management Pattern
Manage conversation memory and context to create personalized, context-aware experiences.

LEARNING OBJECTIVES:
- Learn to store and retrieve conversation history effectively
- Understand different memory types: short-term (session) vs long-term (persistent)
- Master context window management and memory summarization
- Build systems that remember user preferences, past interactions, and context
- Learn techniques for efficient memory storage and retrieval

SUMMARY:
Memory management is crucial for building AI systems that feel intelligent and
personalized. Instead of treating each interaction as isolated, the system
remembers past conversations, user preferences, and context. This enables
personalized responses, continuity across sessions, and the ability to build on
previous interactions. Effective memory management balances storing enough context
to be helpful while managing token limits and storage costs.

PRACTICAL USE CASES:
- AI career coach that remembers user's goals, prior feedback, and performance over
  time to offer context-aware coaching
- Customer chatbot that remembers user preferences (size, brand, last order)
- Personal assistant that remembers birthdays, preferences, and past conversations
- Learning platform that tracks student progress and adapts based on memory of
  past lessons

This demonstrates:
1. Store conversation history
2. Retrieve relevant context
3. Manage session state
4. Use memory to improve responses
"""

import sys
import os
from datetime import datetime
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_provider import get_llm

# Load environment variables
load_dotenv()

class ConversationMemory:
    """Simple conversation memory manager."""
    
    def __init__(self):
        self.history = []
        self.user_preferences = {}
        self.session_data = {}
    
    def add_message(self, role, content):
        """Add a message to conversation history."""
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        self.history.append(message)
    
    def get_recent_context(self, limit=5):
        """Get recent conversation context."""
        recent = self.history[-limit:] if len(self.history) > limit else self.history
        return "\n".join([f"{msg['role']}: {msg['content']}" for msg in recent])
    
    def get_user_preferences(self):
        """Get stored user preferences."""
        if not self.user_preferences:
            return "No preferences stored yet."
        return "\n".join([f"{key}: {value}" for key, value in self.user_preferences.items()])
    
    def update_preferences(self, key, value):
        """Update user preferences."""
        self.user_preferences[key] = value
    
    def get_session_summary(self):
        """Get session summary."""
        return {
            "total_messages": len(self.history),
            "user_preferences": len(self.user_preferences),
            "session_start": self.history[0]["timestamp"] if self.history else None
        }

def chat_with_memory(memory, user_input, llm):
    """Chat with memory management."""
    # Add user message to memory
    memory.add_message("user", user_input)
    
    # Get context for LLM
    recent_context = memory.get_recent_context()
    user_preferences = memory.get_user_preferences()
    
    # Create prompt with memory context
    prompt = f"""
    You are a helpful assistant with access to conversation history and user preferences.
    
    Recent conversation:
    {recent_context}
    
    User preferences:
    {user_preferences}
    
    Current user message: {user_input}
    
    Respond naturally, and if the user mentions preferences or personal information, 
    acknowledge that you'll remember it for future conversations.
    """
    
    # Get LLM response
    response = llm.generate(prompt).content
    
    # Add assistant response to memory
    memory.add_message("assistant", response)
    
    return response

def extract_preferences(user_input, llm):
    """Extract user preferences from input."""
    prompt = f"""
    Analyze this user input for any preferences or personal information:
    {user_input}
    
    If you find any preferences (like favorite color, programming language, etc.), 
    respond with: PREFERENCE: key=value
    If no preferences found, respond with: NO_PREFERENCES
    """
    
    response = llm.generate(prompt).content
    
    if "PREFERENCE:" in response:
        pref_line = response.split("PREFERENCE:")[1].strip()
        if "=" in pref_line:
            key, value = pref_line.split("=", 1)
            return key.strip(), value.strip()
    
    return None, None

def main():
    print("🧠 Memory Management Pattern")
    print("=" * 40)
    
    # Get LLM
    llm = get_llm()
    print(f"Using: {llm.provider} / {llm.model}")
    
    # Initialize memory
    memory = ConversationMemory()
    
    # Simulate conversation
    conversation = [
        "Hi! I'm learning Python programming.",
        "What's your favorite programming language?",
        "I prefer Python because it's easy to read.",
        "Can you help me with a Python function?",
        "I like clean, well-documented code.",
        "What's the best way to handle errors in Python?"
    ]
    
    print("Simulating conversation with memory management...")
    
    for i, user_input in enumerate(conversation):
        print(f"\n--- Turn {i + 1} ---")
        print(f"User: {user_input}")
        
        # Extract preferences
        pref_key, pref_value = extract_preferences(user_input, llm)
        if pref_key and pref_value:
            memory.update_preferences(pref_key, pref_value)
            print(f"📝 Stored preference: {pref_key} = {pref_value}")
        
        # Get response with memory
        response = chat_with_memory(memory, user_input, llm)
        print(f"Assistant: {response}")
    
    # Show memory summary
    print(f"\n--- Memory Summary ---")
    summary = memory.get_session_summary()
    print(f"Total messages: {summary['total_messages']}")
    print(f"User preferences: {summary['user_preferences']}")
    print(f"Session start: {summary['session_start']}")
    
    print(f"\nStored preferences:")
    for key, value in memory.user_preferences.items():
        print(f"  {key}: {value}")
    
    print(f"\nRecent context:")
    print(memory.get_recent_context(3))
    
    print(f"\n{'='*60}")
    print("✅ Memory Management Pattern Summary")
    print(f"{'='*60}")
    print("✅ Demonstrated conversation memory and context management")
    print("✅ Showed how to store and retrieve user preferences")
    print("✅ Built a system that remembers past interactions")
    print("✅ Provider-agnostic - works with any LLM via litellm")

if __name__ == "__main__":
    main()
