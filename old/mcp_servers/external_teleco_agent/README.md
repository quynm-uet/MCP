# Teleco Mock Tools Server

[spreadsheet](https://docs.google.com/spreadsheets/d/13O6I__2Ib0uD9-HDXV0JyURHsfEjrtzm0eOP9JlPe-Y/edit?gid=136670300#gid=136670300)

### Running
Run the server (look for your pyproject.toml):

```bash
uv run main
```

Or in docker (build first) and copy 'JWT_SECRET_KEY' to `.jwt-secret-key` file:

```bash
docker run -p 8080:8080 -e "JWT_SECRET_KEY=$(cat .jwt-secret-key)" teleco-mock-tools-server:latest

### Testing with MS Copilot Studio
1. `brew install ngrok`
2. Sign in/Log in [ngrok.com](https://ngrok.com/)
3. Check your Auth Token [here](https://dashboard.ngrok.com/get-started/setup)
4. `ngrok config add-authtoken <Auth Token>`
5. `ngrok http <port>`
6. You will see temporal external url host for service run locally. 
Note that the free version of ngrok regenerates the URL every time the application restarts. 
Additionally, the free version shows a warning in the browser when accessing your service. 
To prevent this warning from interfering with your service's normal operation, 
you need to include the `ngrok-skip-browser-warning` header with any value in your requests.
7. Specify ngrok url in Connector in MS Copilot Studio.

### Data changes

Data stored in-memory and isolated between Agent sessions.


### Testing
```
uv run python tests/test_integration.py
```