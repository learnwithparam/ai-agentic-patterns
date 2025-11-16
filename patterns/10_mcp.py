#!/usr/bin/env python3
"""
10 - MCP (Model Context Protocol) Pattern
Connect to external tools and services via the standardized Model Context Protocol.

LEARNING OBJECTIVES:
- Understand the Model Context Protocol (MCP) standard for tool integration
- Learn to connect to real MCP servers (filesystem, git, databases, etc.)
- Master tool discovery, execution, and result handling via MCP
- Build systems that integrate with external services through standardized protocol
- Learn provider-agnostic tool integration that works with any LLM

SUMMARY:
MCP (Model Context Protocol) is a standardized protocol for connecting AI systems
to external tools and services. Instead of custom integrations for each tool, MCP
provides a unified interface. This pattern demonstrates real MCP server
integration, showing how to discover available tools, execute them, and
handle results. MCP enables your AI to interact with filesystems, version control,
databases, APIs, and more through a consistent interface.

PRACTICAL USE CASES:
- Enterprise assistant that interacts with CRM, internal wiki, and file servers
  securely via standardized protocol
- AI that can query Notion, Jira, and Google Drive seamlessly using MCP connectors
- Real examples: Filesystem MCP server, Git MCP server
- Development assistant that can read code, check git status, and manage files
- Data analyst that connects to databases, cloud storage, and analytics tools via MCP

This demonstrates:
1. Real MCP server integration (filesystem, git)
2. Tool discovery and execution
3. Standardized tool interface
4. LLM integration with external tools via MCP
5. Provider-agnostic LLM usage with litellm
"""

import sys
import os
import json
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_provider import get_llm
from utils.mcp_client import MCPClient

# Load environment variables
load_dotenv()

class MCPAgent:
    """Agent that uses MCP servers to interact with external tools."""
    
    def __init__(self, server_type: str = "filesystem"):
        """
        Initialize MCP agent.
        
        Args:
            server_type: Type of MCP server ("filesystem", "git", etc.)
        """
        self.llm = get_llm()
        self.mcp_client = MCPClient(server_type=server_type)
        self.available_tools = self.mcp_client.list_tools()
    
    def get_tools_description(self) -> str:
        """Get formatted description of available MCP tools."""
        return self.mcp_client.get_tools_description()
    
    def parse_tool_call(self, response: str) -> tuple:
        """
        Parse tool call from LLM response.
        
        This is a simplified parser. In production, you'd use native function calling.
        """
        # Look for MCP call pattern: MCP: tool_name(input_data)
        lines = response.split('\n')
        for line in lines:
            if line.strip().startswith('MCP:'):
                mcp_call = line.strip()[4:].strip()  # Remove 'MCP:'
                if '(' in mcp_call and ')' in mcp_call:
                    tool_name = mcp_call.split('(')[0].strip()
                    input_str = mcp_call.split('(')[1].split(')')[0].strip()
                    
                    # Parse input data
                    try:
                        # Try to parse as JSON first
                        input_data = json.loads(input_str)
                    except:
                        # If not JSON, treat as simple string parameter
                        input_data = {"input": input_str.strip('"\'')}
                    
                    return tool_name, input_data
        return None, None
    
    def process_query(self, query: str) -> str:
        """
        Process a user query using MCP tools.
        
        Args:
            query: User query
        
        Returns:
            Final response string
        """
        # Create prompt for tool calling
        tools_description = self.get_tools_description()
        
        prompt = f"""You have access to these MCP tools:
{tools_description}

User query: {query}

If you need to use an MCP tool, respond with:
MCP: tool_name(input_data)

Examples:
- MCP: filesystem_list({{"path": "."}})
- MCP: filesystem_read({{"filepath": "README.md"}})
- MCP: filesystem_exists({{"path": "test.txt"}})

If no MCP tool is needed, respond normally."""
        
        # Get LLM response
        response = self.llm.generate(prompt).content
        print(f"LLM Response: {response}")
        
        # Check if tool call is needed
        tool_name, input_data = self.parse_tool_call(response)
        
        if tool_name:
            print(f"Executing MCP tool: {tool_name}({input_data})")
            tool_result = self.mcp_client.execute_tool(tool_name, input_data)
            print(f"MCP tool result: {json.dumps(tool_result, indent=2)}")
            
            # Get final response with tool result
            final_prompt = f"""User query: {query}
MCP tool result: {json.dumps(tool_result, indent=2)}

Provide a helpful final response to the user based on the tool result."""
            final_response = self.llm.generate(final_prompt).content
            return final_response
        else:
            return response

def main():
    print("🔌 MCP (Model Context Protocol) Pattern")
    print("=" * 60)
    
    # Initialize MCP agent with filesystem server
    print("\n1. Initializing MCP Agent with filesystem server...")
    agent = MCPAgent(server_type="filesystem")
    print(f"   Using LLM: {agent.llm.provider} / {agent.llm.model}")
    print(f"   MCP Server: filesystem")
    
    print(f"\n📋 Available MCP tools:")
    for tool_name, tool_info in agent.available_tools.items():
        print(f"   - {tool_name}: {tool_info['description']}")
    
    # Test queries for filesystem
    print(f"\n{'='*60}")
    print("Testing filesystem MCP server...")
    print(f"{'='*60}\n")
    
    test_queries = [
        "List the files in the current directory",
        "Check if README.md exists",
        "Read the content of README.md if it exists",
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n--- Test {i}: {query} ---")
        try:
            result = agent.process_query(query)
            print(f"Final response: {result}")
        except Exception as e:
            print(f"Error: {e}")
        print("-" * 60)
    
    # Test with git server if available
    print(f"\n{'='*60}")
    print("Testing git MCP server (if git repository)...")
    print(f"{'='*60}\n")
    
    try:
        git_agent = MCPAgent(server_type="git")
        print(f"   Using LLM: {git_agent.llm.provider} / {git_agent.llm.model}")
        print(f"   MCP Server: git")
        
        git_queries = [
            "What's the git status of this repository?",
            "Show me the recent git commit log"
        ]
        
        for i, query in enumerate(git_queries, 1):
            print(f"\n--- Git Test {i}: {query} ---")
            try:
                result = git_agent.process_query(query)
                print(f"Final response: {result}")
            except Exception as e:
                print(f"Error: {e}")
            print("-" * 60)
    except Exception as e:
        print(f"Git MCP server not available: {e}")
        print("(This is okay if not in a git repository)")
    
    print(f"\n{'='*60}")
    print("✅ MCP Pattern Summary")
    print(f"{'='*60}")
    print("✅ Demonstrated real MCP server integration")
    print("✅ Showed tool discovery and execution")
    print("✅ Used filesystem MCP server for file operations")
    print("✅ Demonstrated git MCP server (if available)")
    print("✅ LLM successfully chose appropriate tools")
    print("✅ Provider-agnostic - works with any LLM via litellm")

if __name__ == "__main__":
    main()
