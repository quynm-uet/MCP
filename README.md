# project-m-copilot-mock-tools

Set of Tools Servers to be used in Copilot Studio Agents.

## How to start developing
- Copy .env.example to .env and fill the secrets
- Run server ./scripts/run-server.sh

## Tests
Run tests
```bash
./scripts/run-all-tests.sh
```

Run tools only tests
```bash
./scripts/run-all-tests.sh tools
```

## Typesense
We use typesense ([docs](https://www.notion.so/toloka-ai/Typesense-2a649d06885680988c6dfbae59c2dadd)) to index documents. This allows agents to find these documents using natural language.

### Run typesense
```bash
./scripts/run-typesense.sh
```

## Release

### Build MCP server and push to registry
```bash
./scripts/build.sh
# By default builds and pushes to registry

./scripts/build.sh --skip-push
# Build locally without pushing
```

### Deploy to k8s
```bash
./scripts/deploy.sh
```
