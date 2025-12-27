# TBox Runner

A module for integrating MCP (Model Control Protocol) servers with the Microsoft Thinking Box framework for automated agent testing and evaluation.

## Structure

```
tbox_runner/
├── src/
│   └── tbox_runner/
│       ├── main.py           # Main entry point for tbox-runner command
│       ├── cli_tools.py      # CLI utilities (JWT, stats, results)
│       └── retry_handler.py  # Retry logic for handling 400 errors
├── adhoc_dataset/            # Thinking Box configuration
│   ├── agent/
│   │   └── think.yaml        # Agent system prompt
│   ├── scenario/
│   │   └── adhoc_test_case_scenario.yaml  # Scenario config
│   └── test_case/
│       └── adhoc_test_case.py  # Test case implementation
├── config/                   # API configuration examples
│   ├── toloka_mlhub_example.yaml
│   └── ms_llm_proxy_example.yaml
├── example_test_case.json    # Example test case configurations
├── pyproject.toml           # Project dependencies and CLI scripts
└── README.md
```

## Architecture and Purpose

TBox Runner provides a bridge between MCP servers and the Thinking Box evaluation framework. The architecture works as follows:

1. **MCP Server Input**: Takes an MCP server name as input (server must exist in `mcp_servers/` directory)
2. **Thinking Box MCP Server**: Starts the `tb mcp-start` command which proxies to your specified MCP server
3. **Agent Evaluation**: Runs `tb infer` to execute agent evaluation scenarios
4. **Test Execution**: Evaluates agent performance against defined test cases, rubrics, and golden standards

The tool enables automated testing of MCP servers by:
- Loading available tools from the target MCP server
- Creating test scenarios with specific prompts and user contexts
- Applying data patches to modify the initial server database state
- Comparing agent tool usage against golden test cases
- Evaluating agent performance using rubric-based criteria
- Generating detailed evaluation reports with statistics

## Installation

This module depends on the `thinkingbox` package from GitHub. To install:

```bash
cd tbox_runner
uv pip install -e .
```

## Prerequisites

### MCP Server Requirements

Your MCP server must be located in the `mcp_servers/` directory and have:
- A `pyproject.toml` file with a stdio entry point named `{server_name}_stdio`
- A server should contain `instruction.txt` with system instruction for the prompt.
- Example: for server `external_retail_server`, the entry point should be `external_retail_server_stdio`

### API Configuration

#### MLHub API Key

1. **Generate API Key**: Follow the instructions at [MLHub x OpenAI SDK](https://www.notion.so/toloka-ai/MLHub-x-OpenAI-SDK-1d849d0688568042bdcece78b6f72e3f#1d849d0688568042bdcece78b6f72e3f) to generate your MLHub API key.

2. **Create Configuration File**: Create a `toloka_mlhub.yaml` file in the `config/` directory (see [example](config/toloka_mlhub_example.yaml)) with your API key.

#### MS LLM Proxy (Optional)

For using MS LLM Proxy instead of MLHub, create a `ms_llm_proxy.yaml` file in the `config/` directory (see [example](config/ms_llm_proxy_example.yaml)).

## Configuration

### Input Test Case File

Create a JSON test case file with the following parameters (see `example_test_case.json`):

```json
{
    "server_name": "external_retail_v3",
    "config_path": "config/toloka_mlhub.yaml",
    "output_path": "output.jsonl",
    "mcp_server_logs_path": "mcp_server.logs",
    "repeat": 1,
    "mcp_servers_dir": "../mcp_servers",
    "adhoc_dataset_dir": "adhoc_dataset",
    "test_case_prompt": "Your test case instructions...",
    "test_case_user_context": "Context for the user simulation...",
    "data_patch": {},
    "golden_test_case": {
        "tool_interactions": []
    },
    "rubrics": {
        "success_criterion": {
            "criteria_text": "Description of success criterion",
            "reward": 5
        },
        "failure_criterion": {
            "criteria_text": "Description of failure criterion",
            "reward": -5
        }
    }
}
```

### Configuration Parameters

- **`server_name`**: Name of the MCP server directory in `mcp_servers/`
- **`config_path`**: Path to your MLHub or MS LLM Proxy configuration YAML file
- **`output_path`**: Where to write the evaluation results (default: `output.jsonl`)
- **`mcp_server_logs_path`**: Where to write MCP server logs (default: `mcp_server.logs`)
- **`repeat`**: Number of times to repeat the test (default: `1`)
- **`mcp_servers_dir`**: Path to the MCP servers directory (default: `../mcp_servers`)
- **`adhoc_dataset_dir`**: Path to the adhoc dataset directory (default: `adhoc_dataset`)
- **`test_case_prompt`**: Instructions for the agent to execute during testing
- **`test_case_user_context`**: Context description for user simulation
- **`data_patch`**: Dictionary containing database modifications to apply before test execution
  - Keys are table names, values are arrays of records
  - Applied before test execution to modify initial database state
- **`golden_test_case`**: Expected tool interactions for evaluation comparison
  - Contains `tool_interactions` array with tool names and parameters
- **`rubrics`**: Evaluation criteria for agent performance (optional)
  - Each rubric has a `criteria_text` description and a `reward` value
  - Used to automatically evaluate agent success/failure
  - Results are parsed from `<RESULTS key="rubrics">...</RESULTS>` blocks
- **`enable_user_llm`**: Boolean flag to enable/disable user LLM simulation (optional, default: `true`)
  - Set to `false` for autonomous scenarios (scheduled tasks, triggers, etc.)
  - When disabled, the agent operates without user interaction simulation

### Adhoc Dataset Structure

The `adhoc_dataset/` directory contains configuration files for the Thinking Box framework:

- **`agent/think.yaml`**: System prompt configuration for the agent
  - Contains the base system prompt used for all tests
  - Do not modify technical parts about `<Done>` tag, injection, and builtin_tools
  - For server-specific instructions, use `instruction.txt` file in the MCP server directory
  
- **`scenario/adhoc_test_case_scenario.yaml`**: Scenario configuration
  - Defines the test scenario structure and parameters
  
- **`test_case/adhoc_test_case.py`**: Test case implementation
  - Python code that defines the test case execution logic and rubric evaluation 

## Usage

### Running Tests Locally

```bash
# Standard test with user simulation (default)
uv run tbox-runner example_test_case.json

# Autonomous test without user simulation
uv run tbox-runner example_autonomous_test_case.json
```

### Command Line Options

```bash
tbox-runner --help
tbox-runner --verbose example_test_case.json  # Enable verbose logging
```

### Running Tests via GitHub Actions

TBox Runner can be executed via GitHub Actions workflow for automated testing in CI/CD pipelines.

#### Workflow Configuration

The workflow is defined in `.github/workflows/run-tbox-runner.yml` and accepts two inputs:
- **`external_id`**: External identifier for the workflow run (for tracking purposes)
- **`input_json`**: JSON string containing test parameters

#### Triggering the Workflow

Use the provided script to trigger a workflow run:

```bash
# Run on main branch (default)
./scripts/tbox-runner/run-workflow.sh

# Run on a specific branch
./scripts/tbox-runner/run-workflow.sh --branch prestable/my-feature

# Trigger without opening browser
./scripts/tbox-runner/run-workflow.sh --no-web
```

The script:
1. Generates a unique external ID for the run
2. Reads input parameters from `scripts/tbox-runner/input_example_internal.json`
3. Triggers the GitHub Actions workflow
4. You can find this running workflow in https://github.com/toloka-partners/project-m-copilot-mock-tools/actions/workflows/run-tbox-runner.yml

#### Workflow Execution

The workflow automatically:
1. Sets up Python 3.11 and required dependencies
2. Installs `mcp_core`, `mcp-tools-library`, and `tbox_runner` packages
3. Generates API keys (MLHub or MS LLM Proxy based on configuration)
4. Starts Typesense server for vector search functionality
5. Installs and configures the specified MCP server
6. Executes the test case using `tbox-runner`
7. Generates output files: `output.json`, `stats.json`, and `results.json`
8. Uploads results to Azure Blob Storage
9. Creates workflow artifacts for download
10. Generates a comprehensive execution summary

#### Input JSON Parameters

Configure your test by modifying `scripts/tbox-runner/input_example_internal.json`:

```json
{
  "monday_subitem_id": "your-monday-subitem-id",
  "project_id": "your-project-id",
  "server_name": "external_retail_v3",
  "config": "toloka_mlhub",
  "repeat": 1,
  "enable_user_llm": true,
  "test_case_prompt": "Your test instructions...",
  "test_case_user_context": "User context for simulation...",
  "data_patch": {},
  "golden_test_case": {"tool_interactions": []},
  "rubrics": {
    "success_criterion": {
      "criteria_text": "Description",
      "reward": 5
    }
  }
}
```

#### Workflow Outputs

After execution, the workflow provides:
- **Azure Blob Storage URL**: Publicly accessible URL to `output.json`
- **GitHub Artifacts**: Downloadable files including output, stats, results, and MCP server logs
- **Execution Summary**: Detailed summary with configuration, results, and rubric evaluations

### Automatic Retry for Intermittent 400 Errors

**The workflow includes automatic retry logic** to handle intermittent 400 errors from the upstream LLM proxy (reasoning backend issue):

**How it works:**
1. **Initial run**: Executes the desired number of repetitions (e.g., 10 trajectories)
2. **Analysis**: Checks how many runs succeeded without 400 errors
3. **Retry rounds**: If needed, runs additional rounds (up to 5 total rounds)
   - Each retry round **always runs 10 trajectories**
4. **Merge**: After each round, merges all successful runs from all rounds
5. **Continue**: Repeats until reaching target number of successful runs (e.g., 10)

**Example scenario:**
```
Round 1: 10 trajectories → 2 successful, 8 failed (400 errors)
  ↓ merge: 2 successful total
  
Round 2: 10 trajectories → 4 successful, 6 failed
  ↓ merge: 2 + 4 = 6 successful total
  
Round 3: 10 trajectories → 5 successful, 5 failed  
  ↓ merge: 6 + 5 = 11 successful total
  ✅ Stop: Take first 10 successful trajectories
```

**Benefits:**
- ✅ Automatically handles intermittent 400 errors
- ✅ Guarantees target number of successful trajectories
- ✅ Simple strategy: always run same number of trajectories per round
- ✅ No manual intervention required
- ✅ Transparent logging of all retry attempts

**Implementation:**
- Uses `tbox-retry-analyze` to detect 400 errors and count successful runs
- Uses `tbox-retry-merge` to combine successful runs from multiple rounds
- Integrated into `run-tbox-runner.yml` workflow

### GitHub Artifacts

- **`output.jsonl`**: Main evaluation report in JSONL format (one JSON object per line)
  - Contains detailed test results, agent interactions, and tool usage
  - Each line represents one test run with complete execution data
  
- **`output_run_metadata.yaml`**: Metadata about the test execution
  - Test configuration, timestamps, and run parameters
  
- **`mcp_server.logs`**: Complete logs from the MCP server execution
  
- **`results.json`**: Structured results with rubric evaluations
  - Contains parsed rubric results from test output
  - Includes metadata and evaluation scores

### Autonomous vs. Interactive Modes

**Interactive Mode (default):**
- Set `"enable_user_llm": true` in your test case JSON
- Agent can ask for clarification when uncertain
- User LLM simulates user responses based on `test_case_user_context`
- Suitable for testing user-facing conversational scenarios

**Autonomous Mode:**
- Set `"enable_user_llm": false` in your test case JSON
- Agent operates independently without user interaction
- Suitable for scheduled tasks, event handlers, batch processing
- `test_case_user_context` can be empty or omitted
- Examples: email processing, order fulfillment, scheduled reports

See `example_autonomous_test_case.json` for an autonomous scenario example.


## Development

The module uses `uv` for dependency management. The `thinkingbox` dependency is installed via SSH from the GitHub repository.

### Dependencies

- **thinkingbox**: Core thinking box framework from https://github.com/toloka-partners/ms-thinking-box (branch: `toloka-proxy-mcp`)
- **mcp_core**: Shared MCP server utilities from the monorepo
- **external_retail_server_v3**: MCP server dependency
- **PyYAML**: YAML configuration parsing
- **PyJWT**: JWT token generation for authentication
- **fastmcp**: MCP client library
