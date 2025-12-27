"""Shared pytest fixtures for mcp-tools-library tests."""

import logging
import tempfile
import time
import pytest
import requests
from testcontainers.core.container import DockerContainer

try:
    import docker
    DOCKER_AVAILABLE = True
except ImportError:
    DOCKER_AVAILABLE = False
    docker = None  # type: ignore

# Configure logging for tests
logger = logging.getLogger(__name__)


@pytest.fixture(scope="session")
def typesense_container():
    """Start Typesense container using testcontainers with random port."""
    # Use random port - testcontainers will map container's 8108 to a random host port
    container = None
    try:
        logger.info("Starting Typesense container...")
        # Typesense container configuration
        data_dir = tempfile.mkdtemp(prefix="typesense-data-")
        container = (
            DockerContainer("typesense/typesense:29.0")
            .with_volume_mapping(data_dir, "/data", mode="rw")
            .with_exposed_ports("8108")  # Container listens on 8108, host gets random port
            .with_command("--data-dir=/data --api-key=xyz --enable-cors")
        )
        
        logger.info("Starting Docker container...")
        container.start()
        logger.info("Docker container started")
        
        # Get container ID for debugging - try different methods
        container_id = None
        docker_container = None
        if DOCKER_AVAILABLE:
            try:
                # Try to get container ID from testcontainers internal attribute
                if hasattr(container, '_container'):
                    container_id = container._container.id
                elif hasattr(container, 'get_container_id'):
                    container_id = container.get_container_id()
                else:
                    # Try to find container by image name
                    docker_client = docker.from_env()  # type: ignore
                    containers = docker_client.containers.list(
                        filters={"ancestor": "typesense/typesense:29.0", "status": "running"}
                    )
                    if containers:
                        container_id = containers[0].id
                        docker_container = containers[0]
                
                if container_id:
                    logger.info(f"Container ID: {container_id}")
                    if not docker_container:
                        docker_client = docker.from_env()  # type: ignore
                        docker_container = docker_client.containers.get(container_id)
                    
                    status = docker_container.status
                    logger.info(f"Container status: {status}")
                    
                    # Get container logs
                    logs = docker_container.logs(tail=50).decode('utf-8', errors='replace')
                    logger.info(f"Container logs (last 50 lines):\n{logs}")
                    
                    # Check if container is running
                    if status != "running":
                        logger.error(f"Container is not running! Status: {status}")
                        # Try to get more logs
                        all_logs = docker_container.logs().decode('utf-8', errors='replace')
                        logger.error(f"Full container logs:\n{all_logs}")
            except Exception as e:
                logger.warning(f"Could not check container status/logs via Docker API: {e}")
                logger.debug(f"Exception details: {e}", exc_info=True)
        
        # Wait for container to be ready and get port
        logger.info("Waiting for container to initialize (3 seconds)...")
        time.sleep(3)  # Give container time to start
        
        host = container.get_container_host_ip()
        logger.info(f"Container host IP: {host}")
        
        # Get the dynamically assigned host port (random, not 8108)
        # Retry if port mapping is not immediately available
        port = None
        for attempt in range(15):  # Increased attempts like in other test
            try:
                port = container.get_exposed_port("8108")
                logger.info(f"Got exposed port on attempt {attempt + 1}: {port}")
                break
            except Exception as e:
                logger.warning(f"Failed to get exposed port on attempt {attempt + 1}: {e}")
                # Check container status again if Docker API available
                if DOCKER_AVAILABLE and attempt % 3 == 0 and container_id:
                    try:
                        docker_client = docker.from_env()  # type: ignore
                        docker_container = docker_client.containers.get(container_id)
                        status = docker_container.status
                        logger.info(f"Container status on attempt {attempt + 1}: {status}")
                        if status != "running":
                            recent_logs = docker_container.logs(tail=20).decode('utf-8', errors='replace')
                            logger.error(f"Container not running! Recent logs:\n{recent_logs}")
                    except Exception as e:
                        logger.debug(f"Could not check container status: {e}")
                if attempt < 14:
                    time.sleep(1)
        
        if port is None:
            logger.error("Could not get exposed port after 15 attempts")
            # Try to get final container logs
            if DOCKER_AVAILABLE and container_id:
                try:
                    docker_client = docker.from_env()  # type: ignore
                    docker_container = docker_client.containers.get(container_id)
                    final_logs = docker_container.logs().decode('utf-8', errors='replace')
                    logger.error(f"Final container logs:\n{final_logs}")
                except Exception as e:
                    logger.debug(f"Could not get final logs: {e}")
            if container:
                container.stop()
            raise RuntimeError("Could not get exposed port for Typesense container - Docker may not be available")
        
        logger.info(f"Container configuration: host={host}, port={port}")
        
        # Wait for Typesense service to be ready
        logger.info("Waiting for Typesense service to be ready (8 seconds)...")
        time.sleep(8)  # Give Typesense time to fully initialize
        
        # Try to verify Typesense is accessible - retry with exponential backoff
        health_url = f"http://{host}:{port}/health"
        health_ready = False
        for health_attempt in range(5):
            try:
                logger.info(f"Checking Typesense health at {health_url} (attempt {health_attempt + 1}/5)...")
                response = requests.get(health_url, timeout=5)
                if response.status_code == 200:
                    logger.info(f"Health check response: status={response.status_code}, body={response.text[:200]}")
                    health_ready = True
                    break
                else:
                    logger.warning(f"Health check returned status {response.status_code}, retrying...")
            except Exception as e:
                logger.warning(f"Health check failed (attempt {health_attempt + 1}/5): {e}")
            
            if health_attempt < 4:
                time.sleep(2)  # Wait before retry
        
        if not health_ready:
            logger.warning("Typesense health check did not pass, but continuing anyway...")
        else:
            # Additional wait after health check to ensure Typesense is fully ready for operations
            logger.info("Health check passed, waiting additional 5 seconds for Typesense to be fully ready...")
            time.sleep(5)
        
        logger.info(f"Typesense container ready: host={host}, port={port}")
        yield {
            "host": host,
            "port": int(port),  # This is the random host port
        }
        
    except Exception as e:
        logger.error(f"Exception in typesense_container fixture: {e}", exc_info=True)
        if container:
            try:
                logger.info("Stopping container due to error...")
                container.stop()
            except Exception as stop_error:
                logger.error(f"Error stopping container: {stop_error}")
        raise RuntimeError(f"Failed to start Typesense container: {e}") from e
    finally:
        if container:
            try:
                logger.info("Stopping container in finally block...")
                container.stop()
                logger.info("Container stopped")
            except Exception as e:
                logger.error(f"Error stopping container in finally: {e}")

