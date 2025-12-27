import os
import sys
import asyncio
import logging
import json
from datetime import datetime
from mcp.server.stdio import stdio_server

import uvicorn

from src.app import create_server, DATA_GENERATOR_CONFIG_PATH


class TolokaFormatter(logging.Formatter):
    """Custom formatter for Toloka-compatible text logging.
    
    Format: %(asctime)s %(levelname)s [%(thread)d] [%(req_id)s] [%(grpc_req_id)s] [%(req_source)s] [%(user_login)s] [%(user_id)s] [%(name)s] %(message)s
    """
    
    def format(self, record):
        # Timestamp: YYYY-MM-DD HH:MM:SS,mmm
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S,%f")[:-3]
        
        level = record.levelname
        
        thread_id = record.thread
        
        # Context fields (use getattr for optional fields)
        req_id = getattr(record, "req_id", "")
        grpc_req_id = getattr(record, "grpc_req_id", "")
        req_source = getattr(record, "req_source", "")
        user_login = getattr(record, "user_login", "")
        user_id = getattr(record, "user_id", "")
        
        logger_name = record.name
        
        message = record.getMessage()
        
        log_line = f"{timestamp} {level} [{thread_id}] [{req_id}] [{grpc_req_id}] [{req_source}] [{user_login}] [{user_id}] [{logger_name}] {message}"
        
        if record.exc_info:
            exc_text = self.formatException(record.exc_info)
            # Limit exception to avoid huge logs
            exc_lines = exc_text.split('\n')[:20]
            log_line += "\n" + "\n".join(exc_lines)
            if len(exc_text.split('\n')) > 20:
                log_line += "\n... (traceback truncated)"
            
        return log_line


def setup_logging():
    """Setup text logging to file and console for Toloka/Elasticsearch compatibility."""
    log_dir = os.environ.get("LOG_DIR", "/var/log/tlk")
    
    try:
        os.makedirs(log_dir, exist_ok=True)
    except Exception as e:
        print(f"Warning: Could not create log directory {log_dir}: {e}")
        print("Logs will only be written to console")
        log_dir = None
    
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Remove any existing handlers to avoid conflicts
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    toloka_formatter = TolokaFormatter()
    console_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    if log_dir:
        try:
            file_handler = logging.FileHandler(f"{log_dir}/toloka.log")
            file_handler.setLevel(logging.INFO)
            file_handler.setFormatter(toloka_formatter)
            root_logger.addHandler(file_handler)
            
            error_handler = logging.FileHandler(f"{log_dir}/errors.log")
            error_handler.setLevel(logging.ERROR)
            error_handler.setFormatter(toloka_formatter)
            root_logger.addHandler(error_handler)
        except Exception as e:
            print(f"Warning: Could not setup file logging: {e}")
    
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)
    
    # Reduce noise from some loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    
    if log_dir:
        logging.info(f"Text logging configured: {log_dir}/toloka.log, {log_dir}/errors.log")
    else:
        logging.info("Console-only logging configured")


def main():
    """HTTP server entry point.

    Uses MCP_ENVIRONMENT environment variable for config overrides.
    """
    environment = os.environ.get("MCP_ENVIRONMENT")
    if environment:
        print(f"Using MCP environment: {environment}")
        
    setup_logging()

    _, app = create_server(
        data_generator_config_path=DATA_GENERATOR_CONFIG_PATH,
        environment=environment,
    )

    port = 8080
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            logging.warning("Invalid port number. Using default port 8080.")

    logging.info(f"Starting server on port {port}")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info",
    )


def main_stdio():
    """Stdio entry point for MCP server.

    Supports parameters:
    - --domain: Domain name for multi-domain servers
    - --mcp-environment: Environment name for config overrides (e.g., 'thinkingbox')

    Environment variables (as fallback):
    - MCP_DOMAIN: Domain name
    - MCP_ENVIRONMENT: Environment name

    Examples:
        main_stdio --domain external_retail_v3
        main_stdio --domain internal_retail_v1 --mcp-environment thinkingbox
    """
    # Setup JSON logging first
    setup_logging()
    
    import argparse
    parser = argparse.ArgumentParser(description='MCP Server Stdio Interface')
    parser.add_argument('--domain', type=str, help='Domain name for multi-domain servers')
    parser.add_argument(
        '--mcp-environment',
        type=str,
        help='Environment name for config overrides (e.g., thinkingbox)'
    )
    args = parser.parse_args()

    # Set MCP_DOMAIN from CLI argument or environment variable
    if args.domain:
        os.environ["MCP_DOMAIN"] = args.domain
        logging.info(f"Using domain: {args.domain}")
    

    # Get environment from CLI argument or environment variable
    environment = args.mcp_environment or os.environ.get("MCP_ENVIRONMENT")
    if environment:
        print(f"Using MCP environment: {environment}", file=sys.stderr)

    mcp_server, _ = create_server(
        enable_sandbox_mcp_tools=True,
        environment=environment,
    )

    async def _run_stdio():
        async with stdio_server() as (read_stream, write_stream):
            await mcp_server.run(
                read_stream,
                write_stream,
                mcp_server.create_initialization_options()
            )

    asyncio.run(_run_stdio())


if __name__ == "__main__":
    main()
