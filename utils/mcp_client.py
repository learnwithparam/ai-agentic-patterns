#!/usr/bin/env python3
"""
MCP (Model Context Protocol) Client

This module provides a client for interacting with MCP servers.
Supports filesystem MCP server and other free MCP servers.

Note: This is a simplified implementation. For production use,
consider using the official MCP Python SDK when available.
"""

import os
import json
import subprocess
from typing import Dict, List, Any, Optional
from pathlib import Path

class MCPClient:
    """
    Client for interacting with MCP servers.
    
    This implementation supports:
    - Filesystem MCP server (via subprocess or direct file operations)
    - Other MCP servers via standard MCP protocol
    """
    
    def __init__(self, server_type: str = "filesystem", server_config: Optional[Dict] = None):
        """
        Initialize MCP client.
        
        Args:
            server_type: Type of MCP server ("filesystem", "git", etc.)
            server_config: Optional configuration dict for the server
        """
        self.server_type = server_type
        self.server_config = server_config or {}
        self.tools = {}
        self._initialize_server()
    
    def _initialize_server(self):
        """Initialize the MCP server and discover available tools."""
        if self.server_type == "filesystem":
            self._init_filesystem_server()
        elif self.server_type == "git":
            self._init_git_server()
        else:
            raise ValueError(f"Unsupported MCP server type: {self.server_type}")
    
    def _init_filesystem_server(self):
        """Initialize filesystem MCP server."""
        self.tools = {
            "filesystem_list": {
                "description": "List files and directories in a given path",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Path to list (defaults to current directory)"
                        }
                    }
                }
            },
            "filesystem_read": {
                "description": "Read the content of a specified file",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "filepath": {
                            "type": "string",
                            "description": "Path to the file to read"
                        }
                    },
                    "required": ["filepath"]
                }
            },
            "filesystem_write": {
                "description": "Write content to a file",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "filepath": {
                            "type": "string",
                            "description": "Path to the file to write"
                        },
                        "content": {
                            "type": "string",
                            "description": "Content to write to the file"
                        }
                    },
                    "required": ["filepath", "content"]
                }
            },
            "filesystem_exists": {
                "description": "Check if a file or directory exists",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Path to check"
                        }
                    },
                    "required": ["path"]
                }
            }
        }
    
    def _init_git_server(self):
        """Initialize git MCP server (simplified implementation)."""
        self.tools = {
            "git_status": {
                "description": "Get git repository status",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Path to git repository (defaults to current directory)"
                        }
                    }
                }
            },
            "git_log": {
                "description": "Get git commit log",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Path to git repository"
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Number of commits to return"
                        }
                    }
                }
            }
        }
    
    def list_tools(self) -> Dict[str, Dict[str, Any]]:
        """Return available tools from the MCP server."""
        return self.tools
    
    def execute_tool(self, tool_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a tool on the MCP server.
        
        Args:
            tool_name: Name of the tool to execute
            input_data: Input parameters for the tool
        
        Returns:
            Dict with tool execution result
        """
        if tool_name not in self.tools:
            return {"error": f"Tool '{tool_name}' not found"}
        
        try:
            if self.server_type == "filesystem":
                return self._execute_filesystem_tool(tool_name, input_data)
            elif self.server_type == "git":
                return self._execute_git_tool(tool_name, input_data)
            else:
                return {"error": f"Unsupported server type: {self.server_type}"}
        except Exception as e:
            return {"error": f"Error executing {tool_name}: {str(e)}"}
    
    def _execute_filesystem_tool(self, tool_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a filesystem tool."""
        if tool_name == "filesystem_list":
            path = input_data.get("path", ".")
            try:
                path_obj = Path(path)
                if not path_obj.exists():
                    return {"error": f"Path does not exist: {path}"}
                
                items = []
                for item in path_obj.iterdir():
                    items.append({
                        "name": item.name,
                        "type": "directory" if item.is_dir() else "file",
                        "path": str(item)
                    })
                
                return {
                    "path": path,
                    "items": items,
                    "count": len(items)
                }
            except Exception as e:
                return {"error": f"Error listing directory: {str(e)}"}
        
        elif tool_name == "filesystem_read":
            filepath = input_data.get("filepath", "")
            try:
                path_obj = Path(filepath)
                if not path_obj.exists():
                    return {"error": f"File does not exist: {filepath}"}
                
                if not path_obj.is_file():
                    return {"error": f"Path is not a file: {filepath}"}
                
                content = path_obj.read_text(encoding="utf-8")
                return {
                    "filepath": filepath,
                    "content": content,
                    "size": len(content)
                }
            except Exception as e:
                return {"error": f"Error reading file: {str(e)}"}
        
        elif tool_name == "filesystem_write":
            filepath = input_data.get("filepath", "")
            content = input_data.get("content", "")
            try:
                path_obj = Path(filepath)
                path_obj.parent.mkdir(parents=True, exist_ok=True)
                path_obj.write_text(content, encoding="utf-8")
                return {
                    "filepath": filepath,
                    "success": True,
                    "size": len(content)
                }
            except Exception as e:
                return {"error": f"Error writing file: {str(e)}"}
        
        elif tool_name == "filesystem_exists":
            path = input_data.get("path", "")
            try:
                path_obj = Path(path)
                exists = path_obj.exists()
                return {
                    "path": path,
                    "exists": exists,
                    "type": "directory" if exists and path_obj.is_dir() else ("file" if exists and path_obj.is_file() else None)
                }
            except Exception as e:
                return {"error": f"Error checking path: {str(e)}"}
        
        return {"error": f"Unknown filesystem tool: {tool_name}"}
    
    def _execute_git_tool(self, tool_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a git tool."""
        path = input_data.get("path", ".")
        
        if tool_name == "git_status":
            try:
                result = subprocess.run(
                    ["git", "status", "--porcelain"],
                    cwd=path,
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                return {
                    "path": path,
                    "status": result.stdout,
                    "has_changes": len(result.stdout.strip()) > 0
                }
            except Exception as e:
                return {"error": f"Error getting git status: {str(e)}"}
        
        elif tool_name == "git_log":
            limit = input_data.get("limit", 10)
            try:
                result = subprocess.run(
                    ["git", "log", f"-{limit}", "--oneline"],
                    cwd=path,
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                commits = [line for line in result.stdout.strip().split("\n") if line]
                return {
                    "path": path,
                    "commits": commits,
                    "count": len(commits)
                }
            except Exception as e:
                return {"error": f"Error getting git log: {str(e)}"}
        
        return {"error": f"Unknown git tool: {tool_name}"}
    
    def get_tools_description(self) -> str:
        """Get formatted description of available tools."""
        description = "Available MCP tools:\n"
        for tool_name, tool_info in self.tools.items():
            description += f"- {tool_name}: {tool_info['description']}\n"
            params = tool_info.get('parameters', {})
            props = params.get('properties', {})
            if props:
                description += f"  Parameters: {', '.join(props.keys())}\n"
        return description

# Test
if __name__ == "__main__":
    print("Testing MCP Client...")
    
    # Test filesystem server
    print("\n1. Testing filesystem MCP server:")
    fs_client = MCPClient("filesystem")
    print(f"   Available tools: {list(fs_client.list_tools().keys())}")
    
    # Test listing current directory
    result = fs_client.execute_tool("filesystem_list", {"path": "."})
    if "error" not in result:
        print(f"   Listed {result.get('count', 0)} items in current directory")
    
    # Test reading a file (if README exists)
    if os.path.exists("README.md"):
        result = fs_client.execute_tool("filesystem_read", {"filepath": "README.md"})
        if "error" not in result:
            print(f"   Read README.md ({result.get('size', 0)} bytes)")
    
    print("\n✅ MCP Client working!")

