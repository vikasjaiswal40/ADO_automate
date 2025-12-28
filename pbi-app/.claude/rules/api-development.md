---
paths: backend/**/*.py
---

# FastAPI Development Guidelines

## Endpoint Design

- **Use clear, RESTful URL patterns** following REST conventions
- **Group related endpoints** with consistent prefixes (e.g., `/api/ado/`, `/api/ai/`)
- **Use appropriate HTTP methods** (GET for retrieval, POST for creation, etc.)
- **Include meaningful status codes** (200, 201, 400, 404, 500)

### URL Structure Examples
```python
# Good
GET /api/ado/connection-test
GET /api/ado/work-item-types
POST /api/pbi/create
POST /api/ai/generate-options

# Avoid
GET /test-connection
GET /types
POST /create
```

## Request/Response Models

- **Use Pydantic models** for all request and response data
- **Define response_model** parameter in FastAPI decorators
- **Validate all input data** with appropriate Pydantic field constraints
- **Use consistent naming** across all models

### Model Design Pattern
```python
class PBICreationRequest(BaseModel):
    """Request model for PBI creation."""
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=10)
    work_item_type: str = Field(default="Issue")
    priority: int = Field(default=2, ge=1, le=4)

class PBICreationResponse(BaseModel):
    """Response model for PBI creation."""
    success: bool
    message: str
    work_item_id: Optional[int] = None
    work_item_url: Optional[str] = None
```

## Dependency Injection

- **Use FastAPI Depends()** for service injection
- **Create factory functions** for service instances
- **Keep dependencies pure** (no side effects in dependency functions)
- **Handle configuration** in dependency injection

### Dependency Pattern
```python
def get_ado_service() -> AzureDevOpsService:
    """Dependency to get Azure DevOps service instance."""
    return AzureDevOpsService(
        organization_url=config.ado.ado_organization_url,
        project=config.ado.ado_project,
        pat_token=config.ado.ado_pat_token.get_secret_value()
    )

@app.post("/api/pbi/create")
async def create_pbi(
    pbi: PBIModel,
    ado_service: AzureDevOpsService = Depends(get_ado_service)
):
    # Implementation
```

## Error Handling

- **Use HTTPException** for API errors with proper status codes
- **Provide helpful error messages** for debugging
- **Log errors** with context information
- **Handle external service errors** gracefully

### Error Handling Pattern
```python
@app.post("/api/pbi/create")
async def create_pbi(pbi: PBIModel, ado_service = Depends(get_ado_service)):
    try:
        result = ado_service.create_pbi(pbi)
        if not result.success:
            raise HTTPException(status_code=400, detail=result.message)
        return result
    except HTTPException:
        raise  # Re-raise HTTP exceptions
    except Exception as e:
        logger.error(f"Error creating PBI: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
```

## CORS and Security

- **Configure CORS appropriately** for the environment
- **Use specific origins** in production (not *)
- **Validate all input data** to prevent injection attacks
- **Never expose internal errors** in API responses

### Security Best Practices
```python
# Development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

# Production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)
```

## API Documentation

- **Use meaningful endpoint descriptions** in docstrings
- **Document all parameters** and their purposes
- **Include example responses** for complex endpoints
- **Tag endpoints** for logical grouping in OpenAPI docs

### Documentation Example
```python
@app.post(
    "/api/ai/generate-options",
    response_model=PBIGenerationResponse,
    tags=["AI Services"],
    summary="Generate multiple PBI options using AI",
    description="Generate 1-5 PBI options based on user requirements using Azure AI Foundry"
)
async def generate_pbi_options(
    request: PBIGenerationRequest,
    num_options: int = Query(default=3, ge=1, le=5, description="Number of options to generate"),
    ai_service: AzureAIFoundryService = Depends(get_ai_service)
):
    """Generate multiple PBI options using Azure AI Foundry.

    This endpoint analyzes the user's requirements and generates multiple
    PBI options with different approaches and complexity levels.
    """
```

## Async/Await Best Practices

- **Use async def** for all endpoint handlers
- **Use await** for I/O operations (HTTP calls, database operations)
- **Don't mix sync and async** code without proper handling
- **Use asyncio.gather()** for concurrent operations when appropriate

## Response Patterns

- **Return consistent response structures** across similar endpoints
- **Include metadata** in responses (timestamps, request IDs, etc.)
- **Use HTTP status codes appropriately**
  - 200: Successful retrieval
  - 201: Successful creation
  - 400: Client error (validation, bad request)
  - 404: Resource not found
  - 500: Server error

## Query Parameters

- **Use Query()** for complex query parameter validation
- **Provide defaults** for optional parameters
- **Document parameter purposes** clearly
- **Validate parameter ranges** where appropriate

```python
@app.get("/api/pbi/list")
async def list_pbis(
    top: int = Query(default=50, ge=1, le=200, description="Maximum number of items to return"),
    skip: int = Query(default=0, ge=0, description="Number of items to skip"),
    work_item_type: Optional[str] = Query(default=None, description="Filter by work item type")
):
    # Implementation
```