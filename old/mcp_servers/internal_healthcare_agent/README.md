# Internal Healthcare Agent Mock Tools Server

A mock tools server for internal healthcare operations, providing realistic healthcare tool responses for testing and development.

## Features

- **9 Healthcare Tools** across Epic, Surescripts, Facets, AuthHub, and GRC systems
- **Clinical Operations**: Provider schedules, appointment slots, lab results, medication adherence, care plans
- **Revenue Cycle**: Claims status, authorizations, incident reporting
- **Session Isolation**: Concurrent testing with isolated data
- **JWT Authentication**: Secure access with healthcare data controls

## Healthcare Tools

### Epic Integration
- `Get_Epic_ProviderSchedule` - Retrieve provider appointment schedules
- `Search_Epic_AppointmentSlots` - Find available appointment slots  
- `Get_Epic_LabResults` - Retrieve laboratory test results
- `Update_Epic_CarePlan` - Update patient care plans

### Surescripts Integration
- `Get_Surescripts_MedicationAdherence` - Get medication adherence data

### Facets Integration
- `Get_Facets_ClaimStatus` - Check insurance claim status
- `Create_Facets_Authorization` - Create insurance authorizations

### AuthHub Integration
- `Get_AuthHub_Authorization` - Get authorization details

### GRC Integration
- `Create_GRC_Incident` - Create governance/risk/compliance incidents

## Quick Start

1. **Install Dependencies**:
   ```bash
   uv pip install -r requirements.txt
   ```

2. **Set Environment Variables**:
   ```bash
   export JWT_SECRET_KEY="your-secret-key"
   ```

3. **Run the Server**:
   ```bash
   uv run internal_healthcare_agent
   ```

4. **Test the Server**:
   ```bash
   curl http://localhost:8080/health
   ```

## Testing

Run integration tests to validate all healthcare workflows:

```bash
# Run all test cases (TC-001 through TC-006)
python -m pytest tests/test_integration.py -v
```

## Deploy

Docker

```
docker build . -t tlkprodregistry.azurecr.io/internal-healthcare-mock-tool:latest -t tlkprodregistry.azurecr.io/internal-healthcare-mock-tool:main-0.0.1
```

run locally

```
docker run -p 8080:8080 -e "JWT_SECRET_KEY=$(cat .jwt-secret-key)" tlkprodregistry.azurecr.io/internal-healthcare-mock-tool:latest
```

Push docker image:

```bash
az login
az acr login --name tlkprodregistry
docker push tlkprodregistry.azurecr.io/internal-healthcare-mock-tool:latest
docker push tlkprodregistry.azurecr.io/internal-healthcare-mock-tool:main-0.0.1
```

Deploy to kubernetes:

```bash
ktl cloud deploy ./ops/prod/production-external-mock-mcp.aspec.groovy
```