## Deploy

Docker

```
docker build . -t tlkprodregistry.azurecr.io/external-retail-mock-tool:latest -t tlkprodregistry.azurecr.io/external-retail-mock-tool:main-0.0.1
```

run locally

```
docker run -p 8080:8080 tlkprodregistry.azurecr.io/external-retail-mock-tool:latest
```

Push docker image:

```bash
az login
az acr login --name tlkprodregistry
docker push tlkprodregistry.azurecr.io/external-retail-mock-tool:latest
docker push tlkprodregistry.azurecr.io/external-retail-mock-tool:main-0.0.1
```

```bash
ktl cloud deploy ./ops/prod/production-external-mock-mcp.aspec.groovy
```