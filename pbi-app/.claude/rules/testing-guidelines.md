# Testing Guidelines and Best Practices

## Test Structure and Organization

- **Create tests directory** with clear structure: `tests/`
- **Mirror source structure** in test directory organization
- **Use descriptive test file names** with `test_` prefix
- **Group related tests** in the same file

### Recommended Test Structure
```
tests/
├── __init__.py
├── conftest.py              # Shared fixtures
├── test_config.py           # Configuration testing
├── test_ado_service.py      # Azure DevOps service tests
├── test_azure_ai_service.py # Azure AI service tests
├── test_api_endpoints.py    # FastAPI endpoint tests
├── test_models.py           # Pydantic model tests
└── integration/             # Integration tests
    ├── __init__.py
    ├── test_end_to_end.py
    └── test_external_apis.py
```

## Testing Framework Setup

- **Use pytest** as the primary testing framework
- **Use pytest-asyncio** for testing async code
- **Use httpx** for testing FastAPI endpoints
- **Mock external services** with unittest.mock or pytest-mock

### Essential Test Dependencies
```python
# Add to requirements.txt or test-requirements.txt
pytest >= 7.0.0
pytest-asyncio >= 0.20.0
pytest-cov >= 4.0.0
httpx >= 0.24.0
pytest-mock >= 3.10.0
respx >= 0.20.0  # For mocking HTTP requests
```

## Unit Testing Patterns

### Service Layer Testing
```python
# test_ado_service.py
import pytest
from unittest.mock import Mock, patch
from backend.ado_service import AzureDevOpsService, PBIModel

@pytest.fixture
def ado_service():
    """Create AzureDevOpsService instance for testing."""
    return AzureDevOpsService(
        organization_url="https://dev.azure.com/testorg",
        project="TestProject",
        pat_token="test_token"
    )

@pytest.fixture
def sample_pbi():
    """Create sample PBI for testing."""
    return PBIModel(
        title="Test PBI",
        description="Test description for PBI",
        work_item_type="Issue",
        priority=2
    )

@patch('backend.ado_service.requests.post')
def test_create_pbi_success(mock_post, ado_service, sample_pbi):
    """Test successful PBI creation."""
    # Arrange
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "id": 123,
        "_links": {"html": {"href": "https://dev.azure.com/testorg/TestProject/_workitems/edit/123"}}
    }
    mock_post.return_value = mock_response

    # Act
    result = ado_service.create_pbi(sample_pbi)

    # Assert
    assert result.success is True
    assert result.work_item_id == 123
    assert "123" in result.work_item_url
    mock_post.assert_called_once()

@patch('backend.ado_service.requests.post')
def test_create_pbi_failure(mock_post, ado_service, sample_pbi):
    """Test PBI creation failure handling."""
    # Arrange
    mock_post.side_effect = Exception("Connection error")

    # Act
    result = ado_service.create_pbi(sample_pbi)

    # Assert
    assert result.success is False
    assert "error" in result.message.lower()
```

### API Endpoint Testing
```python
# test_api_endpoints.py
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
from backend.main import app

@pytest.fixture
def client():
    """Create test client for FastAPI app."""
    return TestClient(app)

@patch('backend.main.get_ado_service')
def test_health_endpoint(mock_get_ado_service, client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

@patch('backend.main.get_ado_service')
def test_create_pbi_endpoint(mock_get_ado_service, client):
    """Test PBI creation endpoint."""
    # Arrange
    mock_service = Mock()
    mock_service.create_pbi.return_value = Mock(
        success=True,
        message="PBI created successfully",
        work_item_id=123,
        work_item_url="https://dev.azure.com/test"
    )
    mock_get_ado_service.return_value = mock_service

    pbi_data = {
        "title": "Test PBI",
        "description": "Test description for the PBI",
        "work_item_type": "Issue",
        "priority": 2
    }

    # Act
    response = client.post("/api/pbi/create", json=pbi_data)

    # Assert
    assert response.status_code == 200
    result = response.json()
    assert result["success"] is True
    assert result["work_item_id"] == 123

@patch('backend.main.get_ado_service')
def test_create_pbi_validation_error(mock_get_ado_service, client):
    """Test PBI creation with invalid data."""
    # Arrange - missing required fields
    invalid_data = {
        "description": "Test description"
        # Missing title
    }

    # Act
    response = client.post("/api/pbi/create", json=invalid_data)

    # Assert
    assert response.status_code == 422  # Validation error
```

### Pydantic Model Testing
```python
# test_models.py
import pytest
from pydantic import ValidationError
from backend.ado_service import PBIModel

def test_pbi_model_valid_data():
    """Test PBIModel with valid data."""
    pbi = PBIModel(
        title="Valid PBI",
        description="A valid PBI description",
        work_item_type="Issue",
        priority=2
    )
    assert pbi.title == "Valid PBI"
    assert pbi.priority == 2
    assert pbi.tags == []  # Default value

def test_pbi_model_missing_required_fields():
    """Test PBIModel validation with missing required fields."""
    with pytest.raises(ValidationError) as exc_info:
        PBIModel(description="Missing title")

    errors = exc_info.value.errors()
    assert any(error["loc"] == ("title",) for error in errors)

def test_pbi_model_invalid_priority():
    """Test PBIModel with invalid priority value."""
    with pytest.raises(ValidationError):
        PBIModel(
            title="Test PBI",
            description="Test description",
            priority=0  # Invalid priority
        )
```

## Integration Testing

### External API Testing
```python
# test_external_apis.py
import pytest
import respx
import httpx
from backend.ado_service import AzureDevOpsService

@pytest.mark.asyncio
async def test_azure_devops_connection():
    """Test actual Azure DevOps connection (requires environment variables)."""
    # Skip if no credentials available
    pytest.importorskip("os")
    import os

    if not os.getenv("ADO_PAT_TOKEN"):
        pytest.skip("Azure DevOps credentials not available")

    service = AzureDevOpsService(
        organization_url=os.getenv("ADO_ORGANIZATION_URL"),
        project=os.getenv("ADO_PROJECT"),
        pat_token=os.getenv("ADO_PAT_TOKEN")
    )

    # Test connection
    result = service.test_connection()
    assert result is True

@respx.mock
def test_azure_devops_mock():
    """Test Azure DevOps integration with mocked HTTP responses."""
    # Mock the HTTP response
    respx.get("https://dev.azure.com/testorg/_apis/projects/TestProject").mock(
        return_value=httpx.Response(200, json={"id": "project-id", "name": "TestProject"})
    )

    service = AzureDevOpsService(
        organization_url="https://dev.azure.com/testorg",
        project="TestProject",
        pat_token="test_token"
    )

    result = service.test_connection()
    assert result is True
```

## Test Configuration and Fixtures

### Shared Fixtures (conftest.py)
```python
# conftest.py
import pytest
from unittest.mock import Mock
from backend.ado_service import AzureDevOpsService
from backend.azure_ai_service import AzureAIFoundryService

@pytest.fixture
def mock_ado_service():
    """Create a mocked Azure DevOps service."""
    service = Mock(spec=AzureDevOpsService)
    service.test_connection.return_value = True
    service.get_work_item_types.return_value = ["Issue", "Task", "Bug"]
    return service

@pytest.fixture
def mock_ai_service():
    """Create a mocked Azure AI service."""
    service = Mock(spec=AzureAIFoundryService)
    service.is_available.return_value = True
    return service

@pytest.fixture
def test_config():
    """Provide test configuration."""
    return {
        "ado_organization_url": "https://dev.azure.com/testorg",
        "ado_project": "TestProject",
        "ado_pat_token": "test_token",
        "backend_host": "localhost",
        "backend_port": 8000
    }
```

## Test Coverage and Quality

### Coverage Configuration
```ini
# .coveragerc
[run]
source = backend, frontend
omit =
    */venv/*
    */tests/*
    */conftest.py
    */start_app.py

[report]
exclude_lines =
    pragma: no cover
    def __repr__
    raise AssertionError
    raise NotImplementedError
```

### Running Tests with Coverage
```bash
# Run tests with coverage
pytest --cov=backend --cov=frontend --cov-report=html --cov-report=term-missing

# Target coverage goals
# - Unit tests: 90%+ coverage
# - Integration tests: 70%+ coverage
# - Overall: 80%+ coverage
```

## Mocking Best Practices

### External Service Mocking
```python
# Mock external HTTP calls
@patch('requests.get')
def test_external_api_call(mock_get):
    """Test external API integration."""
    # Configure mock response
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"status": "success"}
    mock_get.return_value = mock_response

    # Test the function
    result = function_that_calls_api()
    assert result is not None

# Mock environment variables
@patch.dict('os.environ', {'TEST_VAR': 'test_value'})
def test_with_env_var():
    """Test with mocked environment variable."""
    import os
    assert os.getenv('TEST_VAR') == 'test_value'
```

## Async Testing

### Testing FastAPI Async Endpoints
```python
import pytest
from httpx import AsyncClient
from backend.main import app

@pytest.mark.asyncio
async def test_async_endpoint():
    """Test async FastAPI endpoint."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/ado/connection-test")
        assert response.status_code == 200
```

## Test Data Management

### Test Fixtures and Factories
```python
# Create reusable test data
@pytest.fixture
def sample_pbi_data():
    """Sample PBI data for testing."""
    return {
        "title": "Test Feature Implementation",
        "description": "Implement a new feature for the application",
        "work_item_type": "Issue",
        "acceptance_criteria": "Given..., When..., Then...",
        "priority": 2,
        "effort": 5.0,
        "tags": ["feature", "backend"]
    }

def create_test_pbi(**overrides):
    """Factory function for creating test PBI instances."""
    defaults = {
        "title": "Default Test PBI",
        "description": "Default test description",
        "work_item_type": "Issue",
        "priority": 2
    }
    defaults.update(overrides)
    return PBIModel(**defaults)
```

## Performance and Load Testing

### Basic Performance Tests
```python
import time
import pytest

def test_api_response_time():
    """Test API response time is acceptable."""
    start_time = time.time()

    # Make API call
    response = client.get("/api/ado/work-item-types")

    end_time = time.time()
    response_time = end_time - start_time

    assert response.status_code == 200
    assert response_time < 2.0  # Should respond within 2 seconds
```

## Test Execution and CI Integration

### Makefile Test Commands
```bash
# Update Makefile to include test commands
test:
	pytest

test-verbose:
	pytest -v

test-coverage:
	pytest --cov=backend --cov=frontend --cov-report=html

test-fast:
	pytest -m "not slow"

test-integration:
	pytest tests/integration/

test-watch:
	pytest-watch
```