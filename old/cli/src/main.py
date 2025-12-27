#!/usr/bin/env python3
"""
CLI MCP Client - Test Case Runner
Run test cases with LLM models connected to MCP mock servers
"""

import asyncio
import os
from pathlib import Path
from typing import Optional

import click
from dotenv import load_dotenv
from rich.console import Console

from .client import MCPTestRunner
from .config import Config

# Load environment variables
load_dotenv()

console = Console(force_terminal=True)


@click.command()
@click.option(
    "--model",
    type=click.Choice(["anthropic", "openai"], case_sensitive=False),
    required=True,
    help="LLM model to use (anthropic or openai)",
)
@click.option(
    "--test-case",
    type=click.Path(exists=True, path_type=Path),
    help="Path to a single test case JSON file",
)
@click.option(
    "--test-cases-dir",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="Directory containing test case JSON files",
)
@click.option(
    "--server",
    default="http://localhost:8080/mcp/",
    help="MCP server endpoint URL",
)
@click.option(
    "--anthropic-api-key",
    envvar="ANTHROPIC_API_KEY",
    help="Anthropic API key (or set ANTHROPIC_API_KEY env var)",
)
@click.option(
    "--openai-api-key",
    envvar="OPENAI_API_KEY",
    help="OpenAI API key (or set OPENAI_API_KEY env var)",
)
@click.option(
    "--jwt-token",
    envvar="JWT_API_TOKEN",
    help="JWT token for MCP server authentication (or set JWT_API_TOKEN env var)",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    help="Enable verbose output",
)
@click.option(
    "--interactive",
    "-i",
    is_flag=True,
    help="Enable interactive mode - allows user to continue conversation after test case",
)
def main(
    model: str,
    test_case: Optional[Path],
    test_cases_dir: Optional[Path],
    server: str,
    anthropic_api_key: Optional[str],
    openai_api_key: Optional[str],
    jwt_token: Optional[str],
    verbose: bool,
    interactive: bool,
) -> None:
    """CLI MCP Client - Run test cases with LLM models connected to MCP servers."""
    
    # Validate input arguments
    if not test_case and not test_cases_dir:
        console.print("❌ [red]Error: Must specify either --test-case or --test-cases-dir[/red]")
        raise click.Abort()
    
    if test_case and test_cases_dir:
        console.print("❌ [red]Error: Cannot specify both --test-case and --test-cases-dir[/red]")
        raise click.Abort()
    
    # Validate API keys
    if model.lower() == "anthropic" and not anthropic_api_key:
        console.print("❌ [red]Error: Anthropic API key required (--anthropic-api-key or ANTHROPIC_API_KEY env var)[/red]")
        raise click.Abort()
    
    if model.lower() == "openai" and not openai_api_key:
        console.print("❌ [red]Error: OpenAI API key required (--openai-api-key or OPENAI_API_KEY env var)[/red]")
        raise click.Abort()
    
    if not jwt_token:
        console.print("❌ [red]Error: JWT token required for MCP server (--jwt-token or JWT_API_TOKEN env var)[/red]")
        raise click.Abort()
    
    # Create configuration
    config = Config(
        model=model.lower(),
        server_url=server,
        anthropic_api_key=anthropic_api_key,
        openai_api_key=openai_api_key,
        jwt_token=jwt_token,
        verbose=verbose,
        interactive=interactive,
    )
    
    # Determine test cases to run
    test_cases = []
    if test_case:
        test_cases = [test_case]
    elif test_cases_dir:
        # Find all TC-*.json files in the directory
        test_cases = sorted(test_cases_dir.glob("TC-*.json"))
        if not test_cases:
            console.print(f"❌ [red]Error: No TC-*.json files found in {test_cases_dir}[/red]")
            raise click.Abort()
    
    console.print(f"🚀 [blue]Starting CLI MCP Client[/blue]")
    console.print(f"   Model: [green]{model}[/green]")
    console.print(f"   Server: [green]{server}[/green]")
    console.print(f"   Test cases: [green]{len(test_cases)}[/green]")
    
    # Run the test cases
    asyncio.run(run_test_cases(config, test_cases))


async def run_test_cases(config: Config, test_cases: list[Path]) -> None:
    """Run all test cases with the specified configuration."""
    runner = MCPTestRunner(config)
    
    try:
        for i, test_case_path in enumerate(test_cases, 1):
            console.print(f"\n📋 [bold]Running test case {i}/{len(test_cases)}: {test_case_path.name}[/bold]")
            
            try:
                await runner.run_test_case(test_case_path)
            except Exception as e:
                console.print(f"❌ [red]Error running test case {test_case_path.name}: {e}[/red]")
                if config.verbose:
                    import traceback
                    console.print(f"[red]{traceback.format_exc()}[/red]")
                continue
    
    except KeyboardInterrupt:
        console.print("\n⚠️  [yellow]Interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"❌ [red]Fatal error: {e}[/red]")
        if config.verbose:
            import traceback
            console.print(f"[red]{traceback.format_exc()}[/red]")


if __name__ == "__main__":
    main() 