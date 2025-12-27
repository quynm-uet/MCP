# External Manufacturing Agent

This is a service that handles external manufacturing operations.

### Setup

```bash
uv venv
uv pip install .
uv pip install browser-use
uv pip install pre-commit
pre-commit install
```

## Environment Variables

The following environment variables are required:

- `JWT_SECRET_KEY`: Secret key for JWT token generation and validation

You can set environment variables in two ways:

1. Using a `.env` file:
```bash
# Create a .env file
echo "JWT_SECRET_KEY=your-secret-key-here" > .env
```

2. Passing them directly to docker run:
```bash
docker run -p 8080:8080 -p 50051:50051 \
  -e JWT_SECRET_KEY=your-secret-key-here \
  external-manufacturing-agent
```

## Usage

Build and run the Docker container:

```bash
docker build -t external-manufacturing-agent .
docker run -p 8080:8080 -p 50051:50051 external-manufacturing-agent
``` 