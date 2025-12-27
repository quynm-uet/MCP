FROM --platform=linux/amd64 python:3.12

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
    uv==0.7.9

COPY . /app

WORKDIR /app

RUN uv venv
RUN uv pip install --no-cache-dir .

RUN useradd -ms /bin/bash mcpuser
RUN chown -R mcpuser:mcpuser /app
RUN mkdir -p /var/log/tqms/ && chown -R mcpuser:mcpuser /var/log/tqms/
RUN mkdir -p /home/mcpuser/.cache && chown -R mcpuser:mcpuser /home/mcpuser

USER mcpuser

CMD ["uv", "run", "--no-dev", "external_manufacturing_agent_refactoring"]
