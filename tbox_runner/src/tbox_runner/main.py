"""Main entry point for TBox Runner."""

import argparse
import asyncio
import json
import logging
import os
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path
import time
from typing import Dict, List, Optional, Any, TextIO

import yaml
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Mapping from server_name to MCP_DOMAIN for multi-domain servers
SERVER_NAME_TO_DOMAIN = {
    "external_retail_server_v3": "external_retail_v3",
    "external_retail_v3": "external_retail_v3",
    "internal_retail_server_v1": "internal_retail_v1",
    "internal_retail_v1": "internal_retail_v1",
    "consulting_v1": "consulting_v1",
    "sandbox_auto_insurance_v1": "sandbox_auto_insurance_v1",
    "sandbox_food_store_v1": "sandbox_food_store_v1",
    "sandbox_neobank_support_v1": "sandbox_neobank_support_v1",
    "sandbox_telecom_support_v1": "sandbox_telecom_support_v1",
    "external_booking_v1": "external_booking_v1",
    "orch_consulting_v1": "orch_consulting_v1",
}

# Mapping from server_name to actual server directory for domain aliases
SERVER_NAME_TO_DIRECTORY = {
    "external_retail_v3": "external_retail_server_v3",
    "internal_retail_v1": "external_retail_server_v3",
    "consulting_v1": "external_retail_server_v3",
    "sandbox_auto_insurance_v1": "external_retail_server_v3",
    "sandbox_food_store_v1": "external_retail_server_v3",
    "sandbox_neobank_support_v1": "external_retail_server_v3",
    "sandbox_telecom_support_v1": "external_retail_server_v3",
    "external_booking_v1": "external_retail_server_v3",
    "orch_consulting_v1": "external_retail_server_v3",
}


class TBoxTestCase:
    """Configuration class for TBox Runner supporting JSON input."""
    
    def __init__(self, 
                 server_name: str,
                 config_path: str,
                 test_case_prompt: str,
                 test_case_user_context: str,
                 mcp_servers_dir: str,
                 adhoc_dataset_dir: str,
                 output_path: str = "output.jsonl",
                 mcp_server_logs_path: str = "mcp_server.logs",
                 data_patch: Optional[Dict] = None,
                 golden_test_case: Optional[Dict] = None,
                 rubrics: Optional[Dict] = None,
                 repeat: int = 1,
                 enable_user_llm: bool = True):
        self.server_name = server_name
        self.config_path = config_path
        self.test_case_prompt = test_case_prompt
        self.test_case_user_context = test_case_user_context
        self.mcp_servers_dir = mcp_servers_dir
        self.adhoc_dataset_dir = adhoc_dataset_dir
        self.output_path = output_path
        self.mcp_server_logs_path = mcp_server_logs_path
        self.data_patch = data_patch or {}
        self.golden_test_case = golden_test_case or {}
        self.rubrics = rubrics or {}
        self.repeat = repeat
        self.enable_user_llm = enable_user_llm
        self.domain = SERVER_NAME_TO_DOMAIN[server_name]
    
    @classmethod
    def from_json_file(cls, json_file_path: str) -> 'TBoxTestCase':
        """Load configuration from JSON file."""
        try:
            with open(json_file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except FileNotFoundError:
            raise ValueError(f"JSON configuration file not found: {json_file_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in configuration file {json_file_path}: {e}")
        
        # Resolve paths relative to the JSON file location
        json_file_path_abs = Path(json_file_path).resolve()
        json_file_dir = json_file_path_abs.parent
        
        # Resolve all paths to absolute paths relative to JSON file location
        path_fields = ['config_path', 'mcp_servers_dir', 'adhoc_dataset_dir', 'output_path', 'mcp_server_logs_path']
        
        # Apply defaults for optional fields
        defaults = {
            'mcp_servers_dir': '../mcp_servers',
            'adhoc_dataset_dir': 'adhoc_dataset', 
            'output_path': 'output.jsonl',
            'mcp_server_logs_path': 'mcp_server.logs',
            'repeat': 1,
            'enable_user_llm': True
        }
        
        # Apply defaults for all fields first
        for field, default_value in defaults.items():
            if field not in data:
                data[field] = default_value
        
        for field in path_fields:
            # Convert to absolute path if it exists and is not already absolute
            if field in data:
                path_value = data[field]
                logger.info(f"Processing {field}: {path_value} (is_absolute: {Path(path_value).is_absolute()})")
                if not Path(path_value).is_absolute():
                    resolved_path = str(json_file_dir / path_value)
                    logger.info(f"Resolved {field}: {path_value} -> {resolved_path}")
                    data[field] = resolved_path
        
        return cls.from_dict(data)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TBoxTestCase':
        """Create configuration from dictionary."""
        # Validate required fields
        if 'server_name' not in data:
            raise ValueError("'server_name' is required in JSON configuration")
        
        return cls(
            server_name=data['server_name'],
            config_path=data['config_path'],
            test_case_prompt=data['test_case_prompt'],
            test_case_user_context=data['test_case_user_context'],
            mcp_servers_dir=data['mcp_servers_dir'],
            adhoc_dataset_dir=data['adhoc_dataset_dir'],
            output_path=data['output_path'],
            mcp_server_logs_path=data['mcp_server_logs_path'],
            data_patch=data.get('data_patch', {}),
            golden_test_case=data.get('golden_test_case', {}),
            rubrics=data.get('rubrics', {}),
            repeat=data.get('repeat', 1),
            enable_user_llm=data.get('enable_user_llm', True)
        )
    
    def validate(self) -> None:
        """Validate the configuration."""
        if not self.server_name:
            raise ValueError("server_name cannot be empty")
        
        if not isinstance(self.server_name, str):
            raise ValueError("server_name must be a string")
        
        if not isinstance(self.config_path, str):
            raise ValueError("config_path must be a string")
        
        if not isinstance(self.mcp_servers_dir, str):
            raise ValueError("mcp_servers_dir must be a string")
        
        if not isinstance(self.adhoc_dataset_dir, str):
            raise ValueError("adhoc_dataset_dir must be a string")
        
        if not isinstance(self.output_path, str):
            raise ValueError("output_path must be a string")
            
        if not isinstance(self.mcp_server_logs_path, str):
            raise ValueError("mcp_server_logs_path must be a string")
        
        # Ensure all paths are absolute
        path_fields = {
            'config_path': self.config_path,
            'mcp_servers_dir': self.mcp_servers_dir,
            'adhoc_dataset_dir': self.adhoc_dataset_dir,
            'output_path': self.output_path,
            'mcp_server_logs_path': self.mcp_server_logs_path
        }
        
        for field_name, path_value in path_fields.items():
            if not Path(path_value).is_absolute():
                raise ValueError(f"{field_name} must be an absolute path, got: {path_value}")
        
        if not isinstance(self.data_patch, dict):
            raise ValueError("data_patch must be a dictionary")
        
        if not isinstance(self.golden_test_case, dict):
            raise ValueError("golden_test_case must be a dictionary")
        
        if not isinstance(self.rubrics, dict):
            raise ValueError("rubrics must be a dictionary")
        
        if not isinstance(self.repeat, int):
            raise ValueError("repeat must be an integer")
        
        if self.repeat < 1 or self.repeat > 100:
            raise ValueError("repeat must be between 1 and 100")
        
        if not isinstance(self.enable_user_llm, bool):
            raise ValueError("enable_user_llm must be a boolean")


class TBoxRunner:
    """TBox Runner for MCP server integration with ThinkingBox."""
    
    def __init__(self, test_case: TBoxTestCase):
        self.test_case = test_case
        self.server_name = test_case.server_name
        self.config_path = test_case.config_path
        self.background_process: Optional[subprocess.Popen] = None
        self.log_file_handle: Optional[TextIO] = None
        self.mcp_servers_dir = Path(test_case.mcp_servers_dir)
        self.adhoc_dataset_dir = Path(test_case.adhoc_dataset_dir)
        self.temp_dir: Optional[Path] = None
        self.modified_config_path: Optional[Path] = None
        
    def get_actual_server_directory(self) -> str:
        """Get the actual server directory name, resolving domain aliases."""
        return SERVER_NAME_TO_DIRECTORY.get(self.server_name, self.server_name)
    
    def validate_server_name(self) -> bool:
        """Validate that the server name corresponds to an existing MCP server directory."""
        actual_server_dir_name = self.get_actual_server_directory()
        server_dir = self.mcp_servers_dir / actual_server_dir_name
        if not server_dir.exists():
            logger.error(f"Server directory not found: {server_dir}")
            return False
        
        # Check if pyproject.toml exists and has the stdio entry point
        pyproject_file = server_dir / "pyproject.toml"
        if not pyproject_file.exists():
            logger.error(f"pyproject.toml not found in {server_dir}")
            return False
            
        return True
        
    async def get_tools_from_stdio_server(self) -> List[dict]:
        """Connect to MCP stdio server and get list of available tools."""
        actual_server_dir_name = self.get_actual_server_directory()
        server_dir = self.mcp_servers_dir / actual_server_dir_name
        
        # Use standard stdio command
        stdio_command = "main_stdio"
        
        # Determine MCP_DOMAIN from server_name for multi-domain servers
        # Pass domain as CLI argument instead of env variable (tb mcp-start doesn't forward env)
        stdio_args = []
        mcp_domain = SERVER_NAME_TO_DOMAIN.get(self.server_name)
        if mcp_domain:
            stdio_args = ["--domain", mcp_domain]
            logger.info(f"Using domain argument: --domain {mcp_domain} for server {self.server_name}")
        
        # Always use thinkingbox environment for tbox_runner
        stdio_args.extend(["--mcp-environment", "thinkingbox"])
        logger.info("Using MCP environment: thinkingbox")
        
        logger.info(f"Connecting to MCP stdio server: {stdio_command} {' '.join(stdio_args)} in {server_dir}")
        
        # Prepare environment variables
        env = os.environ.copy()
        if "TYPESENSE_API_KEY" in os.environ:
            logger.info(f"Passing TYPESENSE_API_KEY to MCP server (key preview: {os.environ['TYPESENSE_API_KEY'][:10]}...)")
        else:
            logger.warning("TYPESENSE_API_KEY not found in environment variables")
        
        # Create server parameters for stdio connection using the command from PATH
        server_params = StdioServerParameters(
            command=stdio_command,
            args=stdio_args,
            cwd=server_dir,
            env=env
        )
        
        try:
            async with stdio_client(server_params) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    
                    # Get tools list
                    tools_response = await session.list_tools()
                    tools = []
                    
                    for tool in tools_response.tools:
                        if tool.name == "__init_sandbox" or tool.name == "__get_sandbox_state":
                            continue
                        tools.append({
                            "name": tool.name,
                            "description": tool.description,
                            "inputSchema": tool.inputSchema
                        })
                    
                    logger.info(f"Found {len(tools)} tools from MCP server")
                    return tools
                    
        except Exception as e:
            logger.error(f"Failed to connect to MCP stdio server: {e}")
            raise
    
    def get_agent_instructions(self) -> str:
        """Read agent instructions from instruction.md file in server directory."""
        actual_server_dir_name = self.get_actual_server_directory()
        server_dir = self.mcp_servers_dir / actual_server_dir_name
        instruction_file = server_dir / "src" / "domains" / self.test_case.domain / "instruction.md"
        
        if instruction_file.exists():
            with open(instruction_file, 'r', encoding='utf-8') as f:
                instructions = f.read().strip()
            logger.info(f"Loaded agent instructions from {instruction_file}")
            return instructions
        else:
            logger.info(f"No instruction.md found in {instruction_file}")
            return ""
    
    def create_temp_adhoc_dataset(self, tools: List[dict], agent_instructions: str = "",
                                  data_patch: Optional[Dict] = None, test_case_prompt: str = "",
                                  test_case_user_context: str = "", golden_test_case: Optional[Dict] = None,
                                  rubrics: Optional[Dict] = None) -> Path:
        """Create temporary dataset directory with modified files."""
        if data_patch is None:
            data_patch = {}
        if golden_test_case is None:
            golden_test_case = {}
        if rubrics is None:
            rubrics = {}
            
        # Create temporary directory
        self.temp_dir = Path(tempfile.mkdtemp(prefix="tbox_adhoc_"))
        logger.info(f"Created temporary directory: {self.temp_dir}")
        
        # Copy adhoc_dataset to temp directory
        shutil.copytree(self.adhoc_dataset_dir, self.temp_dir / "adhoc_dataset")
        logger.info(f"Copied adhoc_dataset to: {self.temp_dir / 'adhoc_dataset'}")
        
        # Modify adhoc_test_case_scenario.yaml
        scenario_file = self.temp_dir / "adhoc_dataset" / "scenario" / "adhoc_test_case_scenario.yaml"
        self._update_scenario_file(scenario_file, tools, agent_instructions, data_patch, golden_test_case, rubrics)
        
        # Modify adhoc_test_case.py
        test_case_file = self.temp_dir / "adhoc_dataset" / "test_case" / "adhoc_test_case.py"
        self._update_test_case_file(test_case_file, test_case_prompt, test_case_user_context, rubrics)
        
        return self.temp_dir / "adhoc_dataset"
    
    def _update_scenario_file(self, scenario_file: Path, tools: List[dict],
                              agent_instructions: str, data_patch: Dict, golden_test_case: Dict,
                              rubrics: Dict) -> None:
        """Update the scenario YAML file with tools list and parameters."""
        # Read current scenario file
        with open(scenario_file, 'r') as f:
            scenario_data = yaml.safe_load(f)
        
        # Format tools list
        tools_list = []
        for tool in tools:
            tools_list.append({"name": tool["name"]})
        
        # Update scenario data
        scenario_data["tools"] = tools_list
        scenario_data["bot_instructions"] = agent_instructions
        
        # Update data_patch, golden_test_case, and rubrics
        if "world_state" not in scenario_data:
            scenario_data["world_state"] = {}
        if "toloka_proxy" not in scenario_data["world_state"]:
            scenario_data["world_state"]["toloka_proxy"] = {}
        scenario_data["world_state"]["toloka_proxy"]["data_patch"] = data_patch
        scenario_data["world_state"]["toloka_proxy"]["golden_test_case"] = golden_test_case
        scenario_data["world_state"]["toloka_proxy"]["rubrics"] = rubrics
        
        # Write updated scenario file
        with open(scenario_file, 'w') as f:
            yaml.dump(scenario_data, f, default_flow_style=False, sort_keys=False)
        
        logger.info(f"Updated scenario file with {len(tools)} tools and {len(rubrics)} rubrics")
    
    def _update_test_case_file(self, test_case_file: Path, test_case_prompt: str,
                               test_case_user_context: str, rubrics: Dict) -> None:
        """Update the test case Python file with prompt, user context, and rubrics."""
        # Read current test case file
        with open(test_case_file, 'r') as f:
            content = f.read()

        # For YAML multiline strings, we need to properly format the content
        # YAML multiline blocks with | expect unquoted text content
        def format_yaml_multiline(text: str) -> str:
            """Format text for YAML multiline block with proper indentation."""
            if not text:
                return ""
            # Split into lines and indent each line with the same level as the YAML structure
            lines = text.split('\n')
            # For YAML multiline blocks, the content after | should be indented consistently
            # The first line can be on the same line as | or on the next line
            # All content lines should have the same base indentation
            formatted_lines = []
            for i, line in enumerate(lines):
                if i == 0:
                    # First line - no extra indentation needed
                    formatted_lines.append(line)
                else:
                    # Subsequent lines - maintain the same base indentation as the first line
                    # Add 8 spaces to match the indentation level of the YAML structure
                    if line.strip():  # Only indent non-empty lines
                        formatted_lines.append('        ' + line)
                    else:
                        formatted_lines.append('')  # Keep empty lines empty
            return '\n'.join(formatted_lines)
        
        # Format the strings for YAML multiline blocks
        formatted_prompt = format_yaml_multiline(test_case_prompt)
        formatted_context = format_yaml_multiline(test_case_user_context)

        # Replace placeholders with properly formatted YAML content
        content = content.replace("${TEST_CASE_PROMPT}", formatted_prompt)
        content = content.replace("${TEST_CASE_USER_CONTEXT}", formatted_context)
        
        # Write updated test case file
        with open(test_case_file, 'w') as f:
            f.write(content)
        
        logger.info("Updated test case file with prompt and user context")
    
    def create_modified_config(self) -> Path:
        """Create a modified config file with user_model removed if enable_user_llm is False."""
        if self.test_case.enable_user_llm:
            # User LLM is enabled, return original config path
            return Path(self.config_path)
        
        # Read original config
        with open(self.config_path, 'r') as f:
            config_data = yaml.safe_load(f)
        
        # Remove user_model section
        if 'user_model' in config_data:
            del config_data['user_model']
            logger.info("Removed user_model from config (enable_user_llm=False)")
        
        # Create temporary config file
        if self.temp_dir is None:
            # If temp_dir doesn't exist yet, create a temporary file in system temp
            import tempfile
            fd, temp_config_path = tempfile.mkstemp(suffix='.yaml', prefix='tbox_config_')
            os.close(fd)
            self.modified_config_path = Path(temp_config_path)
        else:
            self.modified_config_path = self.temp_dir / "modified_config.yaml"
        
        # Write modified config
        with open(self.modified_config_path, 'w') as f:
            yaml.dump(config_data, f, default_flow_style=False, sort_keys=False)
        
        logger.info(f"Created modified config at: {self.modified_config_path}")
        return self.modified_config_path
    
    def cleanup_temp_dir(self) -> None:
        """Print temporary directory path instead of cleaning it up."""
        if self.temp_dir and self.temp_dir.exists():
            logger.info(f"Temporary directory preserved at: {self.temp_dir}")
            print(f"\n{'='*80}")
            print(f"Temporary directory path: {self.temp_dir}")
            print(f"{'='*80}\n")
        
        # Clean up modified config if it exists and is outside temp_dir
        if self.modified_config_path and self.modified_config_path.exists():
            if self.temp_dir is None or not str(self.modified_config_path).startswith(str(self.temp_dir)):
                try:
                    self.modified_config_path.unlink()
                    logger.info(f"Cleaned up modified config: {self.modified_config_path}")
                except Exception as e:
                    logger.warning(f"Failed to clean up modified config: {e}")
            self.modified_config_path = None
            
    def start_background_process(self) -> None:
        """Start the tb mcp-start background process."""
        env = os.environ.copy()
        
        # Use standard stdio command with domain argument
        # tb mcp-start doesn't forward env variables, so we pass domain as CLI argument
        mcp_domain = SERVER_NAME_TO_DOMAIN.get(self.server_name)
        if mcp_domain:
            stdio_command = f"main_stdio --domain {mcp_domain} --mcp-environment thinkingbox"
            logger.info(f"Using stdio command with domain: {stdio_command}")
        else:
            stdio_command = "main_stdio --mcp-environment thinkingbox"
        logger.info("Using MCP environment: thinkingbox")
        
        env["TOLOKA_PROXIED_SERVER"] = stdio_command
        
        # Ensure Typesense API key is passed to the subprocess
        if "TYPESENSE_API_KEY" in os.environ:
            env["TYPESENSE_API_KEY"] = os.environ["TYPESENSE_API_KEY"]
            logger.info(f"Typesense API key configured: {env['TYPESENSE_API_KEY'][:10]}...")
        else:
            logger.warning("TYPESENSE_API_KEY not found in environment")
        
        logger.info(f"Starting background process with TOLOKA_PROXIED_SERVER={env['TOLOKA_PROXIED_SERVER']}")
        
        # Create log file path
        log_file_path = Path(self.test_case.mcp_server_logs_path)
        logger.info(f"Background process logs will be written to: {log_file_path}")
        
        try:
            # Open log file for writing (keep handle open)
            self.log_file_handle = open(log_file_path, 'w')
            self.background_process = subprocess.Popen(
                ["tb", "mcp-start"],
                env=env,
                stdout=self.log_file_handle,
                stderr=subprocess.STDOUT  # Redirect stderr to stdout so both go to the same log file
            )
            time.sleep(2)
            logger.info(f"Background process started with PID: {self.background_process.pid}")
        except Exception as e:
            # Close log file handle if we opened it but failed to start the process
            if self.log_file_handle:
                try:
                    self.log_file_handle.close()
                except Exception:
                    pass
                self.log_file_handle = None
            logger.error(f"Failed to start background process: {e}")
            raise
            
    def clean_up(self) -> None:
        """Stop the background process if it's running."""
        if self.background_process:
            logger.info(f"Stopping background process (PID: {self.background_process.pid})")
            try:
                self.background_process.terminate()
                self.background_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                logger.warning("Background process didn't terminate gracefully, killing it")
                self.background_process.kill()
                self.background_process.wait()
            except Exception as e:
                logger.error(f"Error stopping background process: {e}")
            finally:
                self.background_process = None
        
        # Close log file handle if open
        if self.log_file_handle:
            try:
                self.log_file_handle.close()
                logger.info("Closed MCP server log file")
            except Exception as e:
                logger.error(f"Error closing log file: {e}")
            finally:
                self.log_file_handle = None
        
        # Clean up temp directory
        self.cleanup_temp_dir()
                
    def run_thinkingbox_cli(self, dataset_path: str, config_path: str) -> int:
        """Execute the tb infer command with specified parameters and stream output."""
        output_path = self.test_case.output_path
        
        cmd = [
            "tb", "infer",
            "--verbose",
            "-c", config_path,
            "--dataset", dataset_path,
            "--agent", "think",
            "--name", "adhoc_test_case.py:test_adhoc_test_case",
            "--dump", "tools,testcontext,userllm",
            "--output", output_path
        ]
        
        # Only add --repeat if value is greater than 1
        if self.test_case.repeat > 1:
            cmd.extend(["--repeat", str(self.test_case.repeat)])
        
        logger.info(f"Running tb infer: {' '.join(cmd)}")
        
        try:
            # Start the process without capturing output - stream it to stdout/stderr
            process = subprocess.Popen(
                cmd, 
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1  # Line buffered
            )
            
            # Stream output line by line
            while True:
                if process.stdout:
                    output = process.stdout.readline()
                    if output == '' and process.poll() is not None:
                        break
                    if output:
                        print(output.strip())  # Print to stdout (streams to user)
                else:
                    break
                    
            # Wait for process to complete
            return_code = process.wait()
            
            if return_code == 0:
                logger.info("tb infer completed successfully")
                logger.info(f"Output written to: {output_path}")
            else:
                logger.error(f"tb infer failed with return code {return_code}")
                
            return return_code
            
        except Exception as e:
            logger.error(f"Failed to run tb infer: {e}")
            return 1
            
    async def run(self) -> int:
        """Run the complete TBox Runner workflow."""
        try:
            # Validate configuration
            self.test_case.validate()
            
            # Validate server name
            if not self.validate_server_name():
                return 1
                
            # Get tools from MCP stdio server
            tools = await self.get_tools_from_stdio_server()
            logger.info(f"Successfully retrieved {len(tools)} tools")
            
            agent_instructions = self.get_agent_instructions()
            
            # Create temporary dataset with tools and parameters
            temp_dataset_path = self.create_temp_adhoc_dataset(
                tools=tools,
                agent_instructions=agent_instructions,
                data_patch=self.test_case.data_patch,
                test_case_prompt=self.test_case.test_case_prompt,
                test_case_user_context=self.test_case.test_case_user_context,
                golden_test_case=self.test_case.golden_test_case,
                rubrics=self.test_case.rubrics
            )
            
            # Start background process
            self.start_background_process()
            
            # Create modified config if user_llm is disabled
            config_to_use = self.create_modified_config()
            
            # Run thinkingbox-cli with temp dataset and modified config
            result = self.run_thinkingbox_cli(str(temp_dataset_path), str(config_to_use))
            
            return result
            
        except Exception as e:
            logger.error(f"TBox Runner failed: {e}")
            return 1
        finally:
            # Ensure background process is stopped and temp dir cleaned up
            self.clean_up()


def main():
    """Main entry point for the TBox Runner CLI."""
    parser = argparse.ArgumentParser(description="TBox Runner - Thinking Box Integration")
    parser.add_argument(
        "--version", 
        action="version", 
        version="%(prog)s 0.1.0"
    )
    
    parser.add_argument(
        "json_test_case",
        type=str,
        help="Path to JSON test case file"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    # Set up logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        logger.info(f"Loading test case from JSON file: {args.json_test_case}")
        test_case = TBoxTestCase.from_json_file(args.json_test_case)
        
        # Create TBox Runner
        runner = TBoxRunner(test_case)
        
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return 1
    
    def signal_handler(signum, frame):
        """Handle shutdown signals gracefully."""
        logger.info(f"Received signal {signum}, shutting down...")
        runner.clean_up()
        sys.exit(0)
        
    # Set up signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        return asyncio.run(runner.run())
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        runner.clean_up()
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        runner.clean_up()
        return 1


if __name__ == "__main__":
    sys.exit(main())
