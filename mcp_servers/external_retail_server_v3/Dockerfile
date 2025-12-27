FROM --platform=linux/amd64 python:3.10

EXPOSE 8080
EXPOSE 50051

RUN apt-get update -qq \
    && apt-get install -y \
    less \
    curl \
    host \
    vim \
    antiword \
    && rm -rf /var/lib/apt/lists/*

RUN python -m pip install --no-cache-dir --break-system-packages \
    uv==0.7.3

# Copy mcp_core, mcp-tools-library and server code (build context should be from project root)
COPY mcp_core /app/mcp_core
COPY mcp-tools-library /app/mcp-tools-library
COPY mcp_servers/external_retail_server_v3 /app

WORKDIR /app

# Accept Azure DevOps token as build argument
ARG AZURE_DEVOPS_TOKEN

# Update the mcp_core and mcp_tools_library paths in pyproject.toml for Docker environment
RUN sed -i 's|path = "../../mcp_core"|path = "./mcp_core"|g' pyproject.toml && \
    sed -i 's|path = "../../mcp-tools-library"|path = "./mcp-tools-library"|g' pyproject.toml

RUN uv venv

# Install dependencies with Azure DevOps authentication
RUN UV_INDEX_TOLOKA_AZURE_USERNAME=azure \
    UV_INDEX_TOLOKA_AZURE_PASSWORD=${AZURE_DEVOPS_TOKEN} \
    uv pip install --no-cache-dir .

RUN useradd -ms /bin/bash mcpuser
RUN chown -R mcpuser:mcpuser /app
RUN mkdir -p /var/log/tlk/ && chown -R mcpuser:mcpuser /var/log/
RUN mkdir -p /home/mcpuser/.cache && chown -R mcpuser:mcpuser /home/mcpuser

USER mcpuser

# Set default JWT secret for development/testing
ENV JWT_SECRET_KEY="dev-secret-key-change-in-production"

# Activate virtual environment and run the server
CMD [".venv/bin/python", "-m", "src.main"]

