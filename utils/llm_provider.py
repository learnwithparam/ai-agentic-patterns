#!/usr/bin/env python3
"""
Unified LLM Provider using litellm - Provider-Agnostic Interface

This module provides a unified interface to 100+ LLM providers through litellm.
Switching providers requires only changing the LITELLM_MODEL environment variable.
No business logic changes needed.

Supported providers include:
- Ollama: ollama/llama3.2, ollama/mistral, ollama/qwen2.5
- OpenAI: openai/gpt-4, openai/gpt-3.5-turbo
- Mistral: mistral/mistral-small, mistral/mistral-large
- Fireworks: fireworks/llama-v3p1-8b-instruct
- Gemini: gemini/gemini-1.5-flash, gemini/gemini-1.5-pro
- And 100+ more via litellm
"""

import os
import requests
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

try:
    import litellm
    from litellm import completion
except ImportError:
    raise ImportError(
        "litellm is required. Install it with: pip install litellm"
    )

@dataclass
class LLMResponse:
    """Simple response format - maintains backward compatibility."""
    content: str
    model: str
    provider: str

class SimpleLLM:
    """
    Unified LLM interface using litellm.
    
    This class provides a provider-agnostic interface to any LLM supported by litellm.
    Business logic remains unchanged regardless of which provider is used.
    """
    
    def __init__(self, provider=None, model=None):
        """
        Initialize LLM instance.
        
        Args:
            provider: Optional provider name (for backward compatibility)
            model: Optional model identifier. If not provided, uses LITELLM_MODEL env var
                   or auto-detects from available API keys.
        
        Model format examples:
            - ollama/llama3.2
            - openai/gpt-4
            - gemini/gemini-1.5-flash
        """
        raw_model = model or self._get_model()
        self.model = self._normalize_model(raw_model)
        self.provider = provider or self._extract_provider_from_model(self.model)
        
        # Set litellm configuration
        self._configure_litellm()
    
    def _normalize_model(self, model: str) -> str:
        """
        Normalize model string to ensure it has the correct provider prefix.
        Handles cases where users provide model paths without provider prefix.
        """
        if not model:
            return model
        
        # Handle Fireworks models with full path format
        # Examples:
        # - accounts/fireworks/models/qwen3-235b-a22b-instruct-2507
        # - fireworks/accounts/fireworks/models/qwen3-235b-a22b-instruct-2507
        # Extract just the model name and use fireworks_ai/ format
        if "accounts/fireworks/models/" in model:
            # Extract model name from path
            parts = model.split("/")
            # Find the index of "models" and get the next part (model name)
            try:
                models_idx = parts.index("models")
                if models_idx + 1 < len(parts):
                    model_name = parts[models_idx + 1]
                    # Use fireworks_ai/ format (litellm's preferred format)
                    return f"fireworks_ai/{model_name}"
            except ValueError:
                pass
        
        # If model already has a provider prefix (contains /), return as-is
        if "/" in model:
            return model
        
        # If no prefix and no slash, might be a bare model name
        # Return as-is and let litellm handle it
        return model
    
    def _get_model(self) -> str:
        """Get model identifier from environment or auto-detect."""
        # First check LITELLM_MODEL environment variable
        model = os.getenv("LITELLM_MODEL")
        if model:
            return model
        
        # Auto-detect from API keys (backward compatibility)
        if os.getenv("OPENAI_API_KEY"):
            return "openai/gpt-3.5-turbo"
        elif os.getenv("GOOGLE_API_KEY"):
            return "gemini/gemini-1.5-flash"
        elif os.getenv("ANTHROPIC_API_KEY"):
            return "anthropic/claude-3-sonnet-20240229"
        elif os.getenv("FIREWORKS_API_KEY"):
            return "fireworks/accounts/fireworks/models/llama-v3p1-8b-instruct"
        elif os.getenv("MISTRAL_API_KEY"):
            return "mistral/mistral-small-latest"
        elif self._check_ollama():
            return "ollama/llama3.2"
        else:
            # Default to Ollama if available, otherwise raise error
            if self._check_ollama():
                return "ollama/llama3.2"
            raise ValueError(
                "No LLM provider configured! Set LITELLM_MODEL environment variable "
                "(e.g., 'ollama/llama3.2', 'openai/gpt-4', 'gemini/gemini-1.5-flash') "
                "or set provider-specific API keys."
            )
    
    def _extract_provider_from_model(self, model: str) -> str:
        """Extract provider name from model identifier."""
        if "/" in model:
            return model.split("/")[0]
        return "unknown"
    
    def _check_ollama(self) -> bool:
        """Check if Ollama is running locally."""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def _configure_litellm(self):
        """Configure litellm settings."""
        # Set default timeout
        litellm.set_verbose = os.getenv("LITELLM_VERBOSE", "false").lower() == "true"
        
        # Configure Ollama base URL if using Ollama
        if self.model.startswith("ollama/"):
            litellm.api_base = os.getenv("OLLAMA_API_BASE", "http://localhost:11434")
    
    def generate(
        self, 
        prompt: str, 
        temperature: float = 0,
        messages: Optional[List[Dict[str, str]]] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_choice: Optional[str] = None
    ) -> LLMResponse:
        """
        Generate a response using litellm.
        
        Args:
            prompt: Text prompt (converted to messages format if messages not provided)
            temperature: Sampling temperature (0-2)
            messages: Optional list of message dicts (role, content)
            tools: Optional list of function/tool definitions for function calling
            tool_choice: Optional tool choice mode ("auto", "none", or specific tool)
        
        Returns:
            LLMResponse with content, model, and provider
        """
        try:
            # Prepare messages
            if messages is None:
                messages = [{"role": "user", "content": prompt}]
            
            # Prepare completion parameters
            completion_params = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
            }
            
            # Add tools if provided (for function calling)
            if tools:
                completion_params["tools"] = tools
                if tool_choice:
                    completion_params["tool_choice"] = tool_choice
            
            # Call litellm
            response = completion(**completion_params)
            
            # Extract content from response
            # litellm returns different formats depending on provider
            if hasattr(response, 'choices') and len(response.choices) > 0:
                choice = response.choices[0]
                
                # Check for function calls
                if hasattr(choice.message, 'tool_calls') and choice.message.tool_calls:
                    # Return function call information
                    tool_calls = choice.message.tool_calls
                    content = f"Function calls: {tool_calls}"
                else:
                    # Regular text response
                    content = choice.message.content
            else:
                # Fallback for different response formats
                content = str(response)
            
            return LLMResponse(
                content=content if content else "",
                model=self.model,
                provider=self.provider
            )
            
        except Exception as e:
            raise Exception(f"Error with {self.provider} ({self.model}): {e}")
    
    def generate_with_tools(
        self,
        prompt: str,
        tools: List[Dict[str, Any]],
        temperature: float = 0,
        tool_choice: str = "auto"
    ) -> LLMResponse:
        """
        Generate response with function calling support.
        
        Args:
            prompt: Text prompt
            tools: List of tool/function definitions
            temperature: Sampling temperature
            tool_choice: Tool choice mode ("auto", "none", or specific tool)
        
        Returns:
            LLMResponse (may contain function calls in content)
        """
        return self.generate(
            prompt=prompt,
            temperature=temperature,
            tools=tools,
            tool_choice=tool_choice
        )

# Simple function to get LLM - maintains backward compatibility
def get_llm(provider=None, model=None):
    """
    Get a unified LLM instance using litellm.
    
    Args:
        provider: Optional provider name (for backward compatibility)
        model: Optional model identifier (e.g., 'ollama/llama3.2', 'openai/gpt-4')
    
    Returns:
        SimpleLLM instance
    
    Example:
        # Use environment variable LITELLM_MODEL
        llm = get_llm()
        
        # Or specify model directly
        llm = get_llm(model="ollama/llama3.2")
    """
    return SimpleLLM(provider, model)

# Test
if __name__ == "__main__":
    try:
        llm = get_llm()
        print(f"Using: {llm.provider} / {llm.model}")
        response = llm.generate("Hello! Say 'Hello, World!' in your response.")
        print(f"Response: {response.content}")
    except Exception as e:
        print(f"Error: {e}")
        print("\nTo fix:")
        print("1. Set LITELLM_MODEL environment variable (e.g., 'ollama/llama3.2')")
        print("2. Or set provider-specific API keys (OPENAI_API_KEY, GOOGLE_API_KEY, etc.)")
        print("3. Or run Ollama locally: ollama serve")
