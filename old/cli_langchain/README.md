# CLI MCP Client with LangChain

A CLI tool for running test cases with multiple LLM providers connected to MCP (Model Context Protocol) mock servers, powered by LangChain.

## Features

- **Multi-Provider Support**: Anthropic, OpenAI, and Google Gemini
- **LangChain Integration**: Standardized LLM interface and tool calling
- **MCP Support**: Uses LangChain's MCP adapters for tool integration
- **Interactive Mode**: Continue conversations after test case completion
- **Rich Output**: Beautiful terminal output with syntax highlighting

## Installation

```bash
cd cli_langchain
uv pip install -r requirements.txt
# or if you have uv installed
uv pip sync
```

## Usage

### Basic Usage

```bash
# Anthropic (Claude)
cli_mcp_client --model anthropic --test-case ../external_teleco_agent/test_cases/TC-001.json

# OpenAI (GPT)
cli_mcp_client --model openai --test-case ../external_teleco_agent/test_cases/TC-001.json

# Google Gemini
cli_mcp_client --model gemini --test-case ../external_teleco_agent/test_cases/TC-001.json
```

### Advanced Usage

```bash
# Specify custom model names
cli_mcp_client --model anthropic --model-name claude-3-5-sonnet-20241022 --test-case test.json

# Custom server endpoint
cli_mcp_client --model openai --server http://localhost:8080/mcp/ --test-case test.json

# Interactive mode with verbose output
cli_mcp_client --model gemini --interactive --verbose --test-case test.json

# Custom temperature and max tokens
cli_mcp_client --model gemini --temperature 0.7 --max-tokens 2000 --test-case test.json

# Run all test cases in a directory
cli_mcp_client --model anthropic --test-cases-dir ../external_teleco_agent/test_cases/
```

## Environment Variables

Set your API keys as environment variables:

```bash
export ANTHROPIC_API_KEY="your-anthropic-key"
export OPENAI_API_KEY="your-openai-key"
export GOOGLE_API_KEY="your-google-key"
export JWT_API_TOKEN="your-mcp-jwt-token"
```

## Supported Providers

### Anthropic
- **Default Model**: `claude-3-5-sonnet-20241022`
- **API Key**: `ANTHROPIC_API_KEY`
- **Example Models**: `claude-3-5-sonnet-20241022`, `claude-3-haiku-20240307`

### OpenAI
- **Default Model**: `gpt-4o`
- **API Key**: `OPENAI_API_KEY`
- **Example Models**: `gpt-4o`, `gpt-4-turbo`, `gpt-3.5-turbo`

### Google Gemini
- **Default Model**: `gemini-pro`
- **API Key**: `GOOGLE_API_KEY`
- **Example Models**: `gemini-pro`, `gemini-pro-vision`



## Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `--model` | LLM provider (anthropic, openai, gemini) | Required |
| `--model-name` | Specific model name | Provider default |
| `--server` | MCP server endpoint URL | `http://localhost:8080/mcp/` |
| `--max-tokens` | Maximum tokens for LLM response | 4000 |
| `--temperature` | Temperature for LLM sampling | 0.1 |
| `--base-url` | Custom API base URL (for xAI, etc.) | Provider default |
| `--verbose` | Enable verbose output | False |
| `--interactive` | Enable interactive mode | False |

## Examples

### Run with Anthropic Claude
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
export JWT_API_TOKEN="eyJ..."

cli_mcp_client \
  --model anthropic \
  --model-name claude-3-5-sonnet-20241022 \
  --test-case ../external_teleco_agent/test_cases/TC-001.json \
  --verbose
```

### Run with OpenAI GPT-4
```bash
export OPENAI_API_KEY="sk-..."
export JWT_API_TOKEN="eyJ..."

cli_mcp_client \
  --model openai \
  --model-name gpt-4o \
  --test-case ../external_teleco_agent/test_cases/TC-001.json \
  --interactive
```

### Run with Google Gemini
```bash
export GOOGLE_API_KEY="AI..."
export JWT_API_TOKEN="eyJ..."

cli_mcp_client \
  --model gemini \
  --test-cases-dir ../external_teleco_agent/test_cases/ \
  --temperature 0.3
```



## Architecture

The CLI uses LangChain's standardized interfaces:

- **LangChain Chat Models**: Unified interface for all providers
- **LangChain MCP Adapters**: Standardized tool integration
- **LangChain Messages**: Consistent message handling
- **LangChain Tool Calling**: Unified tool execution

## MCP Integration

The tool uses LangChain's `langchain-mcp-adapters` package to connect to MCP servers:

- Automatic tool discovery and registration
- Standardized tool calling interface
- Support for multiple transport types
- Error handling and retries

## Development

The project structure:

```
cli_langchain/
├── src/
│   ├── __init__.py
│   ├── main.py          # CLI interface
│   ├── config.py        # Configuration management
│   ├── client.py        # Main test runner
│   ├── llm_clients.py   # LangChain LLM factory
│   ├── mcp_client.py    # LangChain MCP client
│   └── test_case_loader.py  # Test case loading
├── pyproject.toml       # Dependencies
└── README.md           # This file
```

## Migration from Custom Implementation

This version replaces custom LLM clients with LangChain's standardized interfaces:

- **Before**: Custom Anthropic/OpenAI clients
- **After**: LangChain chat models with unified interface
- **Before**: Custom MCP client
- **After**: LangChain MCP adapters
- **Before**: Manual message conversion
- **After**: LangChain message types

The CLI interface remains backward compatible while adding support for new providers. 