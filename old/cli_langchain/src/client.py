"""Main test runner that orchestrates LLM and MCP interactions using LangChain."""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.language_models.chat_models import BaseChatModel

from .config import Config
from .llm_clients import create_llm_client
from .mcp_client import LangChainMCPClient
from .test_case_loader import TestCase, TestCaseLoader

console = Console(force_terminal=True)


class LangChainMCPTestRunner:
    """Main test runner for CLI MCP Client using LangChain."""
    
    def __init__(self, config: Config):
        self.config = config
        self.llm: BaseChatModel = create_llm_client(config)
    
    def _load_system_prompt(self, test_case_path: Optional[Path] = None) -> str:
        """Load system prompt from instruction.txt if it exists, otherwise use default."""
        if self.config.verbose:
            console.print(f"[dim]🔍 Looking for system prompt override...[/dim]")
        
        # Look for instruction.txt in the agent directory (same directory as the test case)
        if test_case_path:
            if self.config.verbose:
                console.print(f"[dim]   Test case path: {test_case_path}[/dim]")
            
            # Extract the agent directory from the test case path
            # e.g., external_teleco_agent/test_cases/TC-001.json -> external_teleco_agent
            # e.g., ../external_teleco_agent/test_cases/TC-006.json -> external_teleco_agent
            path_parts = test_case_path.parts
            agent_dir = None
            
            # Skip ".." parts and find the agent directory
            for part in path_parts:
                if part != ".." and part != "." and not part.endswith(".json") and "test_cases" not in part:
                    agent_dir = part
                    break
            if agent_dir:
                # Build the correct path from the CLI directory to the agent directory
                instruction_file = Path("..") / agent_dir / "instruction.txt"
                if self.config.verbose:
                    console.print(f"[dim]   Checking agent directory: {instruction_file}[/dim]")
                
                if instruction_file.exists():
                    if self.config.verbose:
                        console.print(f"[dim]   Found instruction.txt in agent directory![/dim]")
                    try:
                        with open(instruction_file, 'r', encoding='utf-8') as f:
                            content = f.read().strip()
                            if content:
                                console.print(f"[green]📄 Loaded system prompt from {instruction_file}[/green]")
                                return content
                    except Exception as e:
                        console.print(f"[yellow]⚠️  Failed to load {instruction_file}: {e}[/yellow]")
                else:
                    if self.config.verbose:
                        console.print(f"[dim]   No instruction.txt found in agent directory[/dim]")
        
        # Default system prompt
        if self.config.verbose:
            console.print(f"[dim]   Using default system prompt[/dim]")
        return (
            "You are a helpful assistant with access to various tools. "
            "Use the available tools to help answer user questions. "
            "When calling tools, make sure to provide all required parameters."
        )
    
    async def run_test_case(self, test_case_path: Path) -> None:
        """Run a single test case and print the conversation transcript."""
        # Load the test case
        test_case = TestCaseLoader.load_test_case(test_case_path)
        
        console.print(f"\n{'='*80}")
        console.print(f"[bold blue]Test Case: {test_case.test_case_id}[/bold blue]")
        if test_case.metadata:
            console.print(f"[dim]Metadata: {test_case.metadata}[/dim]")
        console.print(f"{'='*80}")
        
        # Connect to MCP server
        async with LangChainMCPClient(self.config) as mcp_client:
            # Print available tools
            tools = mcp_client.get_tools()
            console.print(f"\n[green]📧 Connected to MCP server[/green]")
            console.print(f"[green]🔧 Available tools: {len(tools)}[/green]")
            
            if self.config.verbose:
                for tool in tools:
                    console.print(f"  • {tool.name}: {tool.description}")
            
            # Start the conversation
            await self._run_conversation(test_case, mcp_client, tools, test_case_path)
    
    async def _run_conversation(
        self, 
        test_case: TestCase, 
        mcp_client: LangChainMCPClient, 
        tools: List[Any],
        test_case_path: Path
    ) -> None:
        """Run the conversation between user, LLM, and tools using LangChain."""
        
        # Initialize conversation with system message
        system_prompt = self._load_system_prompt(test_case_path)
        messages = [SystemMessage(content=system_prompt)]
        
        # Add the user prompt
        console.print(f"\n[bold cyan]👤 User:[/bold cyan]")
        console.print(Panel(test_case.user_prompt, title="User Prompt", border_style="cyan"))
        
        messages.append(HumanMessage(content=test_case.user_prompt))
        
        # Create LLM with tools
        llm_with_tools = self.llm.bind_tools(tools) if tools else self.llm
        
        # Start the conversation loop
        max_iterations = 10  # Prevent infinite loops
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            
            if self.config.verbose:
                console.print(f"\n[dim]--- Iteration {iteration} ---[/dim]")
            
            # Get LLM response
            ai_message = await llm_with_tools.ainvoke(messages)
            
            # Print LLM response
            console.print(f"\n[bold green]🤖 Assistant ({self.config.model.title()}):[/bold green]")
            if ai_message.content:
                console.print(Panel(str(ai_message.content), title="Response", border_style="green"))
            
            # Add LLM response to conversation
            messages.append(ai_message)
            
            # Check if LLM wants to call tools
            if hasattr(ai_message, 'tool_calls') and ai_message.tool_calls:
                console.print(f"\n[bold yellow]🔧 Tool Calls:[/bold yellow]")
                
                # Process each tool call
                for tool_call in ai_message.tool_calls:
                    await self._handle_tool_call(tool_call, mcp_client, messages)
            else:
                # No tool calls - check if interactive mode is enabled
                if self.config.interactive:
                    # Ask user if they want to continue the conversation
                    try:
                        user_input = input("\n💬 Continue conversation? (Enter message or press Enter to quit): ").strip()
                        if user_input:
                            console.print(f"\n[bold cyan]👤 User:[/bold cyan]")
                            console.print(Panel(user_input, title="User Input", border_style="cyan"))
                            messages.append(HumanMessage(content=user_input))
                            continue  # Continue the conversation loop
                    except (KeyboardInterrupt, EOFError):
                        console.print("\n[yellow]Conversation ended by user[/yellow]")
                        break
                
                # No tool calls and not interactive (or user chose to quit), conversation is complete
                break
        
        if iteration >= max_iterations:
            console.print(f"\n[yellow]⚠️  Conversation terminated after {max_iterations} iterations[/yellow]")
        
        console.print(f"\n[dim]Conversation completed in {iteration} iteration(s)[/dim]")
    
    async def _handle_tool_call(
        self, 
        tool_call: Dict[str, Any], 
        mcp_client: LangChainMCPClient, 
        messages: List[Any]
    ) -> None:
        """Handle a single tool call."""
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        tool_id = tool_call["id"]
        
        # Print tool call details
        console.print(f"\n  [yellow]Calling tool:[/yellow] [bold]{tool_name}[/bold]")
        
        if self.config.verbose:
            # Pretty print the arguments
            args_json = json.dumps(tool_args, indent=2)
            syntax = Syntax(args_json, "json", theme="github-dark", line_numbers=False)
            console.print(Panel(syntax, title="Arguments", border_style="yellow"))
        else:
            console.print(f"  [dim]Arguments: {tool_args}[/dim]")
        
        # Call the tool
        try:
            tool_result = await mcp_client.call_tool(tool_name, tool_args)
            
            # Print tool result
            console.print(f"  [green]✅ Tool result:[/green]")
            if self.config.verbose:
                result_json = json.dumps(tool_result, indent=2)
                syntax = Syntax(result_json, "json", theme="github-dark", line_numbers=False)
                console.print(Panel(syntax, title="Tool Result", border_style="green"))
            else:
                # Truncate long results for readability
                result_str = str(tool_result)
                if len(result_str) > 200:
                    result_str = result_str[:200] + "..."
                console.print(f"  [dim]{result_str}[/dim]")
            
            # Add tool result to conversation using LangChain's ToolMessage
            messages.append(ToolMessage(
                content=json.dumps(tool_result),
                tool_call_id=tool_id
            ))
        
        except Exception as e:
            console.print(f"  [red]❌ Tool call failed: {e}[/red]")
            
            # Add error to conversation using LangChain's ToolMessage
            messages.append(ToolMessage(
                content=json.dumps({"error": str(e)}),
                tool_call_id=tool_id
            ))


# For backward compatibility, alias the old class name
MCPTestRunner = LangChainMCPTestRunner 