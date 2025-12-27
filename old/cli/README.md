# CLI MCP Client - Test Case Runner

A command-line tool for running test cases with LLM models (Anthropic Claude and OpenAI GPT) connected to MCP (Model Context Protocol) mock servers.

## Features

- 🤖 **Dual LLM Support**: Works with both Anthropic Claude and OpenAI GPT models
- 🔧 **MCP Integration**: Connects to MCP mock servers to provide tools to LLMs
- 📋 **Test Case Runner**: Load test cases from JSON files and execute them
- 📝 **Conversation Transcripts**: Print detailed conversation logs showing LLM responses and tool calls
- 🎨 **Rich Output**: Beautiful terminal output with colors and formatting
- ⚙️ **Configurable**: Support for environment variables and command-line options

## Installation

The CLI client requires Python 3.10+ and uses `uv` for dependency management.

```bash
cd cli/
uv sync
```

## Configuration

### Environment Variables

Create a `.env` file in the cli directory or set these environment variables:

```bash
# Required for Anthropic models
ANTHROPIC_API_KEY=your-anthropic-api-key

# Required for OpenAI models  
OPENAI_API_KEY=your-openai-api-key

# Required for MCP server authentication
JWT_API_TOKEN=your-jwt-token
```

### MCP Server Setup

Before running the CLI client, you need to start an MCP server. Use the provided wrapper script:

```bash
# From the project root directory
./scripts/run-wrapper.sh external_teleco_agent
```

This will start the teleco agent MCP server on `http://localhost:8080/mcp/`.

## Usage

### Basic Usage

```bash
# Run a single test case with Claude
uv run cli_mcp_client --model anthropic --test-case ../external_teleco_agent/test_cases/TC-001.json

# Run a single test case with GPT-4
uv run cli_mcp_client --model openai --test-case ../external_teleco_agent/test_cases/TC-001.json

# Run all test cases in a directory
uv run cli_mcp_client --model anthropic --test-cases-dir ../external_teleco_agent/test_cases/
```

### Advanced Options

```bash
# Specify custom server URL
uv run cli_mcp_client --model anthropic --test-case ../external_teleco_agent/test_cases/TC-001.json --server http://localhost:8080/mcp/

# Enable verbose output for detailed logs
uv run cli_mcp_client --model anthropic --test-case ../external_teleco_agent/test_cases/TC-001.json --verbose

# Provide API keys via command line
uv run cli_mcp_client --model anthropic --test-case ../external_teleco_agent/test_cases/TC-001.json --anthropic-api-key your-key
```

### Complete Example

```bash
# 1. Start the MCP server (in one terminal)
./scripts/run-wrapper.sh external_teleco_agent

# 2. Run the CLI client (in another terminal)
cd cli/
uv run cli_mcp_client \
  --model anthropic \
  --test-case ../external_teleco_agent/test_cases/TC-001.json \
  --verbose
```

## Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--model` | LLM model to use (`anthropic` or `openai`) | Required |
| `--test-case` | Path to a single test case JSON file | None |
| `--test-cases-dir` | Directory containing test case JSON files | None |
| `--server` | MCP server endpoint URL | `http://localhost:8080/mcp/` |
| `--anthropic-api-key` | Anthropic API key | From `ANTHROPIC_API_KEY` env var |
| `--openai-api-key` | OpenAI API key | From `OPENAI_API_KEY` env var |
| `--jwt-token` | JWT token for MCP server | From `JWT_API_TOKEN` env var |
| `--verbose` | Enable verbose output | False |

## Test Case Format

Test cases should be JSON files with the following structure:

```json
{
  "test_case_id": "TC-001",
  "user_prompt": "Show me my current bill and data usage for this month",
  "expected_high_level_answer": "Current bill is $89.45 with 12.3GB of 20GB data used. Payment due March 15th.",
  "metadata": {
    "audience": "External",
    "category": "Account Management"
  },
  "tool_interactions": [
    {
      "tool": "Get_Billing_CurrentInvoice",
      "parameters": {
        "account_id": "ACME001",
        "billing_cycle": "current"
      },
      "response": {
        "invoice_id": "INV-2024-0301-ACME001",
        "amount_due": 89.45,
        "due_date": "2024-03-15"
      }
    }
  ]
}
```

Required fields:
- `test_case_id`: Unique identifier
- `user_prompt`: The question/request to send to the LLM

Optional fields:
- `expected_high_level_answer`: Expected response (for reference only)
- `metadata`: Additional test case information
- `tool_interactions`: Expected tool calls (for reference only)

## Output Format

The CLI client provides rich, formatted output showing:

1. **Test Case Information**: ID, metadata, and user prompt
2. **MCP Connection**: Server connection status and available tools  
3. **Conversation Flow**: Complete transcript including:
   - User messages
   - LLM responses (with model name)
   - Tool calls with arguments
   - Tool results
   - Iteration counts

### Example Output

```
================================================================================
Test Case: TC-001
Metadata: {'audience': 'External', 'category': 'Account Management'}
================================================================================

📧 Connected to MCP server
🔧 Available tools: 12

👤 User:
╭─ User Prompt ─────────────────────────────────────────────────────────────╮
│ Show me my current bill and data usage for this month                     │
╰───────────────────────────────────────────────────────────────────────────╯

🤖 Assistant (Anthropic):
╭─ Response ────────────────────────────────────────────────────────────────╮
│ I'll help you check your current bill and data usage. Let me retrieve     │
│ that information for you.                                                 │
╰───────────────────────────────────────────────────────────────────────────╯

🔧 Tool Calls:

  Calling tool: Get_Billing_CurrentInvoice
  Arguments: {"account_id": "ACME001", "billing_cycle": "current"}
  ✅ Tool result:
  {"invoice_id": "INV-2024-0301-ACME001", "amount_due": 89.45, "due_date": "2024-03-15", ...}

Conversation completed in 2 iteration(s)
```

## Troubleshooting

### Common Issues

1. **JWT Token Error**: Make sure your `JWT_API_TOKEN` environment variable is set correctly
2. **MCP Server Connection Failed**: Ensure the MCP server is running on the specified URL
3. **API Key Missing**: Set the appropriate API key environment variable for your chosen model
4. **No Test Cases Found**: Check that your directory contains `TC-*.json` files

### Debug Mode

Use the `--verbose` flag to get detailed debugging information:

```bash
uv run cli_mcp_client --model anthropic --test-case ../external_teleco_agent/test_cases/TC-001.json --verbose
```

This will show:
- Detailed tool arguments and responses
- API call information
- Full error traces
- MCP protocol details

## Development

### Project Structure

```
cli/
├── src/
│   ├── __init__.py
│   ├── main.py           # CLI entry point
│   ├── config.py         # Configuration management
│   ├── client.py         # Main test runner
│   ├── llm_clients.py    # LLM API clients
│   ├── mcp_client.py     # MCP client wrapper
│   └── test_case_loader.py # Test case loading
├── pyproject.toml        # Project dependencies
└── README.md             # This file
```

### Adding New Features

The CLI client is modular and extensible:

- **New LLM Models**: Add to `llm_clients.py`
- **New Output Formats**: Modify `client.py`
- **Configuration Options**: Update `config.py` and `main.py`
- **Test Case Formats**: Extend `test_case_loader.py` 