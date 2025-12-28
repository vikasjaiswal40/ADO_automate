---
paths: "backend/**/*.py"
---

# Azure Integration Best Practices

## Azure DevOps Integration

### Authentication and Security

- **Use Personal Access Tokens (PAT)** for Azure DevOps authentication
- **Store PAT tokens securely** using Pydantic SecretStr
- **Set minimal required permissions** on PAT tokens
- **Implement token rotation** for production environments
- **Never log sensitive token information**

### Required PAT Permissions
```
Work Items:
- Read & write work items
- Read work item area and iteration paths

Project and team:
- Read projects and teams
```

### Connection Management
```python
class AzureDevOpsService:
    def __init__(self, organization_url: str, project: str, pat_token: str):
        self.organization_url = organization_url.rstrip('/')
        self.project = project
        self.pat_token = pat_token
        self.api_version = "7.1"

        # Create authorization header
        auth_string = f":{pat_token}"
        encoded_auth = base64.b64encode(auth_string.encode()).decode()
        self.headers = {
            "Authorization": f"Basic {encoded_auth}",
            "Content-Type": "application/json-patch+json",
        }

    def test_connection(self) -> bool:
        """Test Azure DevOps connection with minimal API call."""
        try:
            url = f"{self.organization_url}/_apis/projects/{self.project}"
            response = requests.get(url, headers=self.headers, params={"api-version": self.api_version})
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Azure DevOps connection test failed: {e}")
            return False
```

### Work Item Operations

- **Use JSON Patch format** for work item creation and updates
- **Validate field mappings** before creating work items
- **Handle work item type variations** across different project templates
- **Implement retry logic** for transient failures

### Work Item Creation Pattern
```python
def create_pbi(self, pbi: PBIModel) -> ADOResponse:
    """Create a Product Backlog Item in Azure DevOps."""
    try:
        # Build JSON Patch document
        patch_document = [
            {"op": "add", "path": "/fields/System.Title", "value": pbi.title},
            {"op": "add", "path": "/fields/System.Description", "value": pbi.description}
        ]

        # Add optional fields if provided
        if pbi.acceptance_criteria:
            patch_document.append({
                "op": "add",
                "path": "/fields/Microsoft.VSTS.Common.AcceptanceCriteria",
                "value": pbi.acceptance_criteria
            })

        if pbi.priority:
            patch_document.append({
                "op": "add",
                "path": "/fields/Microsoft.VSTS.Common.Priority",
                "value": pbi.priority
            })

        # Create work item
        url = f"{self.organization_url}/{self.project}/_apis/wit/workitems/${pbi.work_item_type}"
        response = requests.post(
            url,
            json=patch_document,
            headers=self.headers,
            params={"api-version": self.api_version}
        )

        if response.status_code == 200:
            data = response.json()
            return ADOResponse(
                success=True,
                message="Work item created successfully",
                work_item_id=data["id"],
                work_item_url=data["_links"]["html"]["href"]
            )
        else:
            return ADOResponse(
                success=False,
                message=f"Failed to create work item: {response.text}"
            )

    except Exception as e:
        logger.error(f"Error creating work item: {e}")
        return ADOResponse(
            success=False,
            message=f"Error creating work item: {str(e)}"
        )
```

### WIQL Query Best Practices

- **Use WIQL (Work Item Query Language)** for complex queries
- **Limit query results** with TOP clause
- **Use specific field selections** to reduce payload size
- **Cache query results** when appropriate

```python
def get_work_items(self, top: int = 50) -> List[Dict]:
    """Get work items using WIQL query."""
    wiql_query = {
        "query": f"""
            SELECT [System.Id], [System.Title], [System.State], [System.WorkItemType]
            FROM workitems
            WHERE [System.TeamProject] = '{self.project}'
            AND [System.WorkItemType] IN ('Product Backlog Item', 'Issue', 'Task')
            ORDER BY [System.CreatedDate] DESC
        """
    }

    try:
        # Execute WIQL query
        wiql_url = f"{self.organization_url}/{self.project}/_apis/wit/wiql"
        response = requests.post(
            wiql_url,
            json=wiql_query,
            headers=self.headers,
            params={"api-version": self.api_version, "$top": top}
        )

        if response.status_code == 200:
            query_result = response.json()
            work_item_ids = [item["id"] for item in query_result["workItems"]]

            # Get detailed work item information
            if work_item_ids:
                ids_param = ",".join(map(str, work_item_ids))
                details_url = f"{self.organization_url}/_apis/wit/workitems"
                details_response = requests.get(
                    details_url,
                    headers=self.headers,
                    params={
                        "ids": ids_param,
                        "api-version": self.api_version,
                        "$expand": "fields"
                    }
                )

                if details_response.status_code == 200:
                    return details_response.json()["value"]

        return []
    except Exception as e:
        logger.error(f"Error querying work items: {e}")
        return []
```

## Azure AI Foundry Integration

### Authentication

- **Use DefaultAzureCredential** for authentication when possible
- **Support API key authentication** as fallback
- **Handle authentication failures gracefully**
- **Implement credential refresh** for long-running applications

### Service Configuration
```python
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

class AzureAIFoundryService:
    def __init__(self, api_key: Optional[str] = None, endpoint: Optional[str] = None,
                 api_version: str = "2024-02-15-preview", model: str = "gpt-4",
                 application: str = "pbi-creation-tool"):
        self.api_key = api_key
        self.endpoint = endpoint
        self.api_version = api_version
        self.model = model
        self.application = application
        self._client = None

    def _get_client(self) -> Optional[AIProjectClient]:
        """Get or create Azure AI Projects client."""
        if self._client is None:
            try:
                if self.endpoint:
                    # Use DefaultAzureCredential for authentication
                    credential = DefaultAzureCredential()
                    self._client = AIProjectClient(
                        endpoint=self.endpoint,
                        credential=credential,
                        api_version=self.api_version
                    )
                else:
                    logger.warning("No Azure AI endpoint configured")
                    return None
            except Exception as e:
                logger.error(f"Failed to create Azure AI client: {e}")
                return None
        return self._client
```

### AI Generation with Fallback

- **Implement comprehensive fallback** when AI service is unavailable
- **Use structured prompts** for consistent AI output
- **Validate AI responses** before returning to user
- **Handle rate limiting** and quota exceeded errors

```python
def generate_pbi_options(self, request: PBIGenerationRequest, num_options: int = 3) -> PBIGenerationResponse:
    """Generate multiple PBI options using Azure AI Foundry."""
    try:
        client = self._get_client()
        if not client:
            logger.info("Azure AI client unavailable, using fallback generation")
            return self._generate_fallback_options(request, num_options)

        # Structured prompt for AI
        system_prompt = """You are an expert product manager and technical analyst.
        Generate well-structured Product Backlog Items based on user requirements."""

        user_prompt = f"""
        Generate {num_options} different PBI options for the following requirement:

        Description: {request.description}
        Priority: {request.priority}
        Complexity: {request.complexity}
        Work Item Type: {request.work_item_type}

        Project Context: {request.project_context or "General software development"}

        For each option, provide:
        1. A clear, concise title
        2. Detailed description
        3. Comprehensive acceptance criteria
        4. Effort estimate (story points)
        5. Relevant tags
        6. Priority level (1-4)
        7. Brief reasoning for the approach
        """

        # Call Azure AI Foundry
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=2000
        )

        # Parse and validate AI response
        ai_content = response.choices[0].message.content
        options = self._parse_ai_response(ai_content, num_options)

        return PBIGenerationResponse(
            options=options,
            success=True,
            message=f"Generated {len(options)} PBI options using Azure AI"
        )

    except Exception as e:
        logger.warning(f"Azure AI generation failed: {e}, falling back to template generation")
        return self._generate_fallback_options(request, num_options)
```

### Error Handling and Resilience

- **Implement exponential backoff** for retries
- **Handle specific Azure error codes** appropriately
- **Provide meaningful error messages** to users
- **Monitor API usage** and quotas

```python
import time
from typing import Callable, TypeVar, Any

T = TypeVar('T')

def retry_with_backoff(
    func: Callable[[], T],
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0
) -> T:
    """Retry function with exponential backoff."""
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise e

            delay = min(base_delay * (2 ** attempt), max_delay)
            logger.warning(f"Attempt {attempt + 1} failed: {e}, retrying in {delay} seconds")
            time.sleep(delay)
```

## Configuration Best Practices

### Environment-Based Configuration

- **Use environment variables** for all external service configuration
- **Provide sensible defaults** where appropriate
- **Validate configuration** at startup
- **Use Pydantic Settings** for type-safe configuration

```python
from pydantic import BaseSettings, Field, validator

class AzureDevOpsConfig(BaseSettings):
    ado_organization_url: str = Field(..., env="ADO_ORGANIZATION_URL")
    ado_project: str = Field(..., env="ADO_PROJECT")
    ado_pat_token: SecretStr = Field(..., env="ADO_PAT_TOKEN")

    @validator('ado_organization_url')
    def validate_organization_url(cls, v):
        if not v.startswith('https://'):
            raise ValueError('Organization URL must use HTTPS')
        return v.rstrip('/')

    class Config:
        env_prefix = "ADO_"

class AzureAIConfig(BaseSettings):
    ai_api_key: Optional[SecretStr] = Field(None, env="AZURE_AI_API_KEY")
    ai_endpoint: Optional[str] = Field(None, env="AZURE_AI_ENDPOINT")
    ai_api_version: str = Field("2024-02-15-preview", env="AZURE_AI_API_VERSION")
    ai_model: str = Field("gpt-4", env="AZURE_AI_MODEL")
    ai_application: str = Field("pbi-creation-tool", env="AZURE_AI_APPLICATION")

    class Config:
        env_prefix = "AZURE_AI_"
```

## Monitoring and Logging

### Azure Integration Monitoring

- **Log all external API calls** with timing information
- **Track success/failure rates** for Azure services
- **Monitor Azure service quotas** and usage
- **Implement health checks** for Azure services

```python
import logging
from functools import wraps
from time import time

def log_azure_api_call(service_name: str):
    """Decorator to log Azure API calls."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time()
            try:
                result = func(*args, **kwargs)
                end_time = time()
                logger.info(
                    f"{service_name} API call successful",
                    extra={
                        "service": service_name,
                        "function": func.__name__,
                        "duration_ms": round((end_time - start_time) * 1000, 2),
                        "success": True
                    }
                )
                return result
            except Exception as e:
                end_time = time()
                logger.error(
                    f"{service_name} API call failed: {e}",
                    extra={
                        "service": service_name,
                        "function": func.__name__,
                        "duration_ms": round((end_time - start_time) * 1000, 2),
                        "success": False,
                        "error": str(e)
                    }
                )
                raise
        return wrapper
    return decorator

# Usage
@log_azure_api_call("Azure DevOps")
def create_pbi(self, pbi: PBIModel) -> ADOResponse:
    # Implementation
    pass
```

### Health Check Implementation

```python
@app.get("/health/azure-services")
async def azure_services_health(
    ado_service: AzureDevOpsService = Depends(get_ado_service),
    ai_service: AzureAIFoundryService = Depends(get_ai_service)
):
    """Health check for Azure services."""
    return {
        "azure_devops": {
            "connected": ado_service.test_connection(),
            "organization": config.ado.ado_organization_url,
            "project": config.ado.ado_project,
            "last_check": datetime.utcnow().isoformat()
        },
        "azure_ai": {
            "available": ai_service.is_available(),
            "endpoint": config.ai.ai_endpoint or "Not configured",
            "model": config.ai.ai_model,
            "last_check": datetime.utcnow().isoformat()
        }
    }
```