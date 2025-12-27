FROM --platform=linux/amd64 python:3.11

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

COPY . /app

WORKDIR /app

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

RUN useradd -ms /bin/bash mcpuser
RUN chown -R mcpuser:mcpuser /app
RUN mkdir -p /var/log/tqms/ && chown -R mcpuser:mcpuser /var/log/tqms/
RUN mkdir -p /home/mcpuser/.cache && chown -R mcpuser:mcpuser /home/mcpuser

USER mcpuser

CMD ["python", "src/dual_server.py"]