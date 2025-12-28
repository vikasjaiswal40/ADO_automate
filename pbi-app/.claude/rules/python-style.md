# Python Code Style Guidelines

## Code Formatting

- **Use Black for code formatting** with line length 100 characters
- **Use isort for import sorting** with Black-compatible settings
- **Follow PEP 8** guidelines for Python code style
- **Use type hints** for all function parameters and return values

### Example Configuration
```python
# pyproject.toml
[tool.black]
line-length = 100
target-version = ['py312']

[tool.isort]
profile = "black"
line_length = 100
```

## Naming Conventions

- **Classes:** PascalCase (e.g., `AzureDevOpsService`, `PBIModel`)
- **Functions/Variables:** snake_case (e.g., `create_pbi`, `work_item_type`)
- **Constants:** UPPER_SNAKE_CASE (e.g., `BACKEND_URL`, `API_VERSION`)
- **Private methods:** Leading underscore (e.g., `_generate_fallback_options`)
- **Pydantic models:** PascalCase with descriptive names (e.g., `PBIGenerationRequest`)

## Documentation Standards

- **Add docstrings** to all public functions, classes, and modules
- **Use Google-style docstrings** for consistency
- **Include parameter types** and descriptions in docstrings
- **Document exceptions** that can be raised

### Docstring Example
```python
def create_pbi(self, pbi: PBIModel) -> ADOResponse:
    """Create a Product Backlog Item in Azure DevOps.

    Args:
        pbi: The PBI model containing title, description, and other fields

    Returns:
        ADOResponse: Response containing success status and work item details

    Raises:
        HTTPException: If Azure DevOps API call fails
        ValidationError: If PBI model validation fails
    """
```

## Error Handling

- **Use specific exceptions** rather than generic Exception
- **Provide meaningful error messages** for debugging
- **Log errors** with appropriate context and severity levels
- **Handle Azure API errors gracefully** with proper status codes

## Type Safety

- **Use Pydantic models** for all data validation and serialization
- **Import from typing** for complex type annotations
- **Use Optional** for nullable fields explicitly
- **Validate configuration** with Pydantic BaseSettings

## Import Organization

```python
# Standard library imports
import json
import logging
from typing import Dict, List, Optional
from datetime import datetime

# Third-party imports
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Local imports
from config import config
from ado_service import AzureDevOpsService
```

## Function Design

- **Keep functions focused** and single-purpose
- **Use meaningful parameter names** that describe the data
- **Return meaningful responses** using Pydantic models
- **Avoid side effects** where possible
- **Use async/await** for I/O operations in FastAPI endpoints