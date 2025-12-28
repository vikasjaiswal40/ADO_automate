# DevOpsAI Genius - Claude Project Memory

## Project Overview

This is **DevOpsAI Genius** - an enterprise-grade AI-powered Product Backlog Item (PBI) creation tool that integrates with Azure DevOps. The application uses Django for the full-stack implementation with integrated AI services.

### Key Information
- **Tech Stack:** Python 3.12, Django 5.x, Pydantic, Azure DevOps API v7.1, Azure AI Foundry
- **Architecture:** Django Full-Stack with Integrated Services
- **Deployment:** Azure App Service (Gunicorn + WhiteNoise)
- **Main Entry Point:** `frontend_django/manage.py`
- **Port:** 8000 (default)

## Project Structure

```
pbi-app/
├── frontend_django/                 # Main Django Application
│   ├── config/                      # Django project settings
│   │   ├── settings.py              # Enterprise security config
│   │   ├── urls.py                  # Root URL configuration
│   │   └── wsgi.py                  # WSGI entry point
│   │
│   ├── pbi_frontend/                # Main Django app
│   │   ├── views.py                 # View handlers
│   │   ├── urls.py                  # App URL patterns
│   │   ├── services/                # Business logic services
│   │   │   ├── config.py            # Pydantic configuration
│   │   │   ├── ado_service.py       # Azure DevOps integration
│   │   │   ├── azure_ai_service.py  # Azure AI Foundry service
│   │   │   └── work_item_transformer_service.py
│   │   └── templates/pbi_frontend/  # Django templates
│   │
│   └── manage.py                    # Django management
│
├── config/                          # Root-level shared configuration
│   └── agent_roles.py               # AI agent role definitions
│
├── tests/                           # Test suite
│   ├── conftest.py                  # Pytest fixtures
│   ├── unit/                        # Unit tests
│   └── integration/                 # Integration tests
│
├── Docs/                            # Documentation
│   ├── CURRENT_STATE_ANALYSIS.md    # Comprehensive current state doc
│   ├── APPLICATION_FLOW.md          # System architecture
│   └── ...                          # Other documentation
│
├── .env.example                     # Environment template
├── requirements.txt                 # Python dependencies
└── Makefile                         # Build automation
```

## Core Services

### 1. AzureDevOpsService (`pbi_frontend/services/ado_service.py`)
- **Purpose:** Azure DevOps work item management via REST API v7.1
- **Key Methods:** `test_connection()`, `create_pbi()`, `get_work_items()`
- **Authentication:** PAT token with Basic auth

### 2. AzureAIFoundryService (`pbi_frontend/services/azure_ai_service.py`)
- **Purpose:** AI-powered PBI generation using Azure AI Foundry
- **Key Methods:** `is_available()`, `generate_pbi_options()`
- **Authentication:** DefaultAzureCredential or API Key
- **Fallback:** Direct HTTP API when SDK fails

### 3. WorkItemTransformerService (`pbi_frontend/services/work_item_transformer_service.py`)
- **Purpose:** Transform raw user input into refined work items
- **Features:**
  - Role-based prompts (Business Owner, Developer, Tester)
  - Recursive Epic decomposition (generates child PBIs)
  - Gherkin acceptance criteria (Given/When/Then)
- **Key Methods:** `transform_work_item()`

## URL Routes

| Path | View | Auth Required | Purpose |
|------|------|---------------|---------|
| `/` | dashboard | Yes | Main command center |
| `/dashboard/` | dashboard | Yes | Alias for root |
| `/login/` | CustomLoginView | No | User login |
| `/pbi-creation/` | transform | Yes | AI PBI creation |
| `/work-items/` | pbi_list | No | View work items |
| `/api/create-work-item/` | create_work_item | Yes | REST API |
| `/health/` | health | No | Health check |

## Configuration

### Required Environment Variables
```bash
# Azure DevOps
ADO_ORGANIZATION_URL=https://dev.azure.com/your-org/
ADO_PROJECT=YourProject
ADO_PAT_TOKEN=your_pat_token

# Azure AI Foundry
PROJECT_ENDPOINT=https://your-endpoint.services.ai.azure.com/...
PROJECT_API_KEY=your_api_key
AGENT_NAME=your-agent-name

# Django
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=False
```

### Optional Azure AD Credentials
```bash
AZURE_TENANT_ID=your-tenant-id
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-client-secret
```

## Build and Development Commands

```bash
# Development
cd frontend_django && python manage.py runserver

# Production
cd frontend_django && gunicorn config.wsgi:application --workers 4

# Database migrations
cd frontend_django && python manage.py migrate

# Create admin user
cd frontend_django && python manage.py createsuperuser

# Static files
cd frontend_django && python manage.py collectstatic

# Run tests
pytest

# Lint and format
make lint
make format
```

## Key Data Models

### PBIModel (Work Item Creation)
```python
{
    "title": str,              # Required
    "description": str,        # Required
    "work_item_type": str,     # Epic, Feature, Issue, Task, Bug
    "acceptance_criteria": str,
    "priority": int,           # 1=Critical, 2=High, 3=Medium, 4=Low
    "effort": float,           # Story points
    "assigned_to": str,
    "tags": List[str],
    "parent_id": int           # For hierarchy linking
}
```

### WorkItemTransformRequest (AI Transformation)
```python
{
    "work_item_type": str,     # Epic, Feature, PBI, Task, Bug
    "description": str,        # Raw user input
    "persona": str,            # Business Owner, Developer, Tester
    "context": str             # Additional context
}
```

## Security Features (Production)

- HTTPS/SSL redirect
- HSTS (1 year)
- Secure cookies (HttpOnly, Secure, SameSite)
- XSS filter
- Content-type sniffing protection
- CSRF protection on all POST endpoints
- Frame options: DENY
- Password minimum: 10 characters

## Dependencies

### Core
- `django>=5.0.0` - Web framework
- `gunicorn>=21.0.0` - WSGI server
- `whitenoise>=6.6.0` - Static files
- `pydantic>=2.0.0` - Data validation
- `pydantic-settings>=2.0.0` - Configuration

### Azure
- `azure-ai-projects>=2.0.0b1` - AI Foundry SDK
- `azure-identity` - Azure authentication
- `openai>=1.0.0` - OpenAI compatibility

### HTTP
- `requests>=2.30.0` - HTTP client

## Current Status

### Working
- Django full-stack application
- Azure DevOps integration (work item CRUD)
- Azure AI Foundry integration (PBI generation)
- Work item transformer with recursive Epic decomposition
- Authentication and session management
- Health monitoring endpoint

### Known Limitations
- No database models (all data in Azure DevOps)
- SQLite for sessions (use PostgreSQL in production)
- Legacy code in root directories (cleanup needed)
- Makefile references outdated structure

### Technical Debt
- Empty `backend/` and `shared/` directories
- Duplicate config files
- Fallback generation disabled (raises exception)
- ~30% test coverage

## Documentation References

- **Current State Analysis:** `Docs/CURRENT_STATE_ANALYSIS.md`
- **Application Flow:** `Docs/APPLICATION_FLOW.md`
- **Agent Roles:** `Docs/AGENT_ROLES_GUIDE.md`
- **User Personas:** `Docs/USER_PERSONAS_GUIDE.md`

## Quick Debug Commands

```bash
# Test Azure DevOps connection
curl http://localhost:8000/health/

# Check Django logs
tail -f frontend_django/logs/django.log

# Django shell
cd frontend_django && python manage.py shell

# Verbose test run
pytest -v --capture=no
```

---

*Last updated: December 2024 | Version: 2.0.0*
