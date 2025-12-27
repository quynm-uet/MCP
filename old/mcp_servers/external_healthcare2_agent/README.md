# External Healthcare2 Agent

A mock tools server providing healthcare-specific MCP (Microsoft Copilot Protocol) tools for external healthcare providers. This agent enables integration with patient records, appointment scheduling, lab results, insurance claims, and medication management systems.

## Healthcare Tools Available

- **Get_Patient_Records**: Retrieve comprehensive patient medical records including demographics, medical history, and current conditions
- **Schedule_Appointment**: Schedule patient appointments with external healthcare providers
- **Get_Lab_Results**: Retrieve laboratory test results from external lab systems
- **Submit_Insurance_Claim**: Submit insurance claims for healthcare services
- **Get_Medication_History**: Retrieve comprehensive medication history and current prescriptions

## Running the Server

### Local Development
Run the server locally:

```bash
uv run healthcare2_mock_tools
```

### Docker Deployment
Build and run in Docker (first copy 'JWT_SECRET_KEY' to `.jwt-secret-key` file):

```bash
docker build -t external-healthcare2-agent .
docker run -p 8080:8080 -e "JWT_SECRET_KEY=$(cat .jwt-secret-key)" external-healthcare2-agent
```

## Testing with MS Copilot Studio

1. Install ngrok: `brew install ngrok`
2. Sign in/Log in to [ngrok.com](https://ngrok.com/)
3. Get your Auth Token [here](https://dashboard.ngrok.com/get-started/setup)
4. Configure ngrok: `ngrok config add-authtoken <Auth Token>`
5. Expose local server: `ngrok http 8080`
6. Copy the ngrok URL (note: free version regenerates URL on restart)
7. Add `ngrok-skip-browser-warning` header to bypass browser warning
8. Configure the ngrok URL in MS Copilot Studio Connector

## Healthcare Test Scenarios

The agent includes comprehensive test cases covering:

- **TC-001**: Patient record retrieval for comprehensive medical history
- **TC-002**: Appointment scheduling with external healthcare providers
- **TC-003**: Laboratory results retrieval (HbA1c, CBC, etc.)
- **TC-004**: Insurance claim submission with CPT and ICD-10 codes
- **TC-005**: Medication history including current and discontinued medications

## Data Management

Healthcare data is managed through test case-driven responses:
- Patient records are isolated between sessions
- Realistic healthcare scenarios with proper medical terminology
- HIPAA-compliant data handling patterns
- Support for multiple healthcare workflows

## Authentication

The server uses JWT authentication with RS512 signatures. Set the JWT_SECRET_KEY environment variable with your public key.

## Integration Testing

Run comprehensive integration tests:

```bash
uv run python tests/test_integration.py
```

The tests automatically validate all healthcare tools against the test case scenarios.

## Development

This agent follows the mock server guideline for healthcare-specific external agent development. It provides realistic healthcare data responses for testing and development of healthcare AI applications.