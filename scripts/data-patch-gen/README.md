# Data Patch Generator

This script starts the external_retail_server and generates a data patch based on a natural language query.

## Prerequisites

- `jq` - JSON processor (install with `brew install jq` on macOS)
- `curl` - HTTP client (usually pre-installed)
- `uv` - Python package manager
- Either `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` environment variable set

## Usage

### Basic Usage

```bash
./scripts/data-patch-gen/run.sh
```

This will:
1. Start the external_retail_server on port 8080
2. Read the query from `./scripts/data-patch-gen/query.txt`
3. Generate a data patch based on the query
4. Save the result to `./scripts/data-patch-gen/output.json`
5. Stop the server

### Custom Options

```bash
# Use a different port
./scripts/data-patch-gen/run.sh --port 9090

# Use a custom query file
./scripts/data-patch-gen/run.sh --query-file my_query.txt

# Use a custom output file
./scripts/data-patch-gen/run.sh --output my_output.json

# Combine options
./scripts/data-patch-gen/run.sh --port 9090 --query-file my_query.txt --output my_output.json
```

### Help

```bash
./scripts/data-patch-gen/run.sh --help
```

## Query File Format

The query file should contain a natural language description of the data you want to generate. For example:

```
Add 3 new products with different categories and prices
```

or

```
Create a new customer with 2 orders, one completed and one pending
```

## Output

The script generates a JSON file containing the data patch, which can be used with the sandbox API:

```json
{
  "data_patch": {
    "products": [
      {
        "id": "PROD-2-000001",
        "name": "Example Product",
        ...
      }
    ]
  }
}
```

## Environment Variables

### Required (at least one)

- `ANTHROPIC_API_KEY` - Anthropic API key for Claude
- `OPENAI_API_KEY` - OpenAI API key for GPT

### Optional

- `JWT_SECRET_KEY` - JWT secret for the server (default: "dev-secret-key")
- `PORT` - Override the default port (same as `--port` option)

## Example

```bash
# Set API key
export ANTHROPIC_API_KEY="your-key-here"

# Create a query file
echo "Add 5 new products in electronics category" > scripts/data-patch-gen/query.txt

# Run the script
./scripts/data-patch-gen/run.sh

# Check the output
cat scripts/data-patch-gen/output.json | jq .
```

## Troubleshooting

### Server fails to start

- Check the server logs at `/tmp/data-patch-gen-server.log`
- Make sure port 8080 (or your chosen port) is not already in use
- Verify that `uv` is installed and working

### API key not set

```
Error: Either ANTHROPIC_API_KEY or OPENAI_API_KEY must be set for data generation
```

Solution: Set one of the required API keys:
```bash
export ANTHROPIC_API_KEY="your-key-here"
# or
export OPENAI_API_KEY="your-key-here"
```

### Server already running

If you see "Server is already running", the script will use the existing server instance. To force a restart:

```bash
# Stop any existing server
kill $(cat /tmp/data-patch-gen-server.pid)
rm /tmp/data-patch-gen-server.pid

# Run the script again
./scripts/data-patch-gen/run.sh
```

## Files

- `run.sh` - Main script
- `query.txt` - Default query file (you can edit this)
- `output.json` - Generated data patch (created by the script)
- `README.md` - This file

