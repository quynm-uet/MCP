import logging
import os
import sys

import uvicorn
from dotenv import load_dotenv

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


def main():
    """Run the FastAPI server."""
    port = 8080
    host = "0.0.0.0"
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            logger.info("Invalid port number. Using default port 8080.")

    logger.info(f"Starting Manufacturing MCP Dual Server on {host}:{port}")

    load_dotenv()
    if not os.environ.get("JWT_SECRET_KEY"):
        logger.info("JWT_SECRET_KEY is not set")
        return 1

    uvicorn.run(
        "src.app:app",
        host=host,
        port=port,
        log_level="info",
    )


if __name__ == "__main__":
    main()
