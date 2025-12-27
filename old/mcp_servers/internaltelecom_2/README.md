## Deploy

Docker

```
docker build . -t tlkprodregistry.azurecr.io/internal-telecom-two-mock-tool:latest -t tlkprodregistry.azurecr.io/internal-telecom-two-mock-tool:main-0.0.2
```

run locally

```
docker run -p 8080:8080 tlkprodregistry.azurecr.io/internal-telecom-two-mock-tool:latest
```

Push docker image:

```bash
az login
az acr login --name tlkprodregistry
docker push tlkprodregistry.azurecr.io/internal-telecom-two-mock-tool:latest
docker push tlkprodregistry.azurecr.io/internal-telecom-two-mock-tool:main-0.0.2
```

Deploy to kubernetes:

```bash
ktl cloud deploy ../ops/prod/production-external-mock-mcp.aspec.groovy
```