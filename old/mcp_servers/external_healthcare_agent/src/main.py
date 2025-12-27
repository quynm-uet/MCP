import os
import sys

import uvicorn
from dotenv import load_dotenv

from src.app import app


def main():
    """Run the FastAPI server."""
    port = 8080  # Default port
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("Invalid port number. Using default port 8080.")

    load_dotenv()
    if not os.environ.get("JWT_SECRET_KEY"):
        print("JWT_SECRET_KEY is not set")
        return 1

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="debug",
    )


if __name__ == "__main__":
    main()
