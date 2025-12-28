"""
Configuration module for PBI Application - Enterprise Grade

This module provides centralized configuration management with:
- Environment-based secret management (no hardcoded secrets)
- Validation of required configuration
- Structured logging of configuration status

IMPORTANT: All sensitive values MUST be provided via environment variables.
"""

import os
import logging
from typing import Optional
from pydantic import SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings
from pathlib import Path

logger = logging.getLogger(__name__)

# Determine the base directory for .env file
# When running from frontend_django, we need to go up to pbi-app level
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent


class AzureDevOpsConfig(BaseSettings):
    """Azure DevOps configuration settings.
    
    Required environment variables:
    - ADO_ORGANIZATION_URL: Azure DevOps organization URL
    - ADO_PROJECT: Project name
    - ADO_PAT_TOKEN: Personal Access Token (SECRET)
    """

    organization_url: str = ""
    project: str = ""
    pat_token: SecretStr = SecretStr("")
    
    # Aliases for backward compatibility
    @property
    def ado_organization_url(self) -> str:
        return self.organization_url
    
    @property
    def ado_project(self) -> str:
        return self.project
    
    @property
    def ado_pat_token(self) -> SecretStr:
        return self.pat_token

    model_config = {
        'env_prefix': 'ADO_',
        'env_file': str(BASE_DIR / '.env'),
        'extra': 'ignore'
    }
    
    def is_configured(self) -> bool:
        """Check if ADO is properly configured."""
        return bool(
            self.organization_url and 
            self.project and 
            self.pat_token.get_secret_value()
        )


class AzureAIConfig(BaseSettings):
    """Azure AI Foundry Services configuration settings.
    
    Environment variables (prefixed with AZURE_AI_):
    - AZURE_AI_AI_API_KEY: API key for Azure AI
    - AZURE_AI_AI_ENDPOINT: Endpoint URL
    - AZURE_AI_AI_API_VERSION: API version
    """

    ai_api_key: Optional[SecretStr] = None
    ai_endpoint: Optional[str] = None
    ai_api_version: str = "2025-05-01-preview"
    ai_model: str = "gpt-4"
    ai_application: str = "devopsai-genius"

    model_config = {
        'env_prefix': 'AZURE_AI_',
        'env_file': str(BASE_DIR / '.env'),
        'extra': 'ignore'
    }


class AzureAIProjectsConfig(BaseSettings):
    """Azure AI Projects specific configuration.
    
    Environment variables:
    - PROJECT_ENDPOINT: Azure AI project endpoint
    - PROJECT_API_KEY: Project API key (SECRET)
    - AGENT_NAME: Name of the AI agent to use
    """

    project_endpoint: Optional[str] = None
    project_api_key: Optional[SecretStr] = None
    agent_name: Optional[str] = None

    model_config = {
        'env_file': str(BASE_DIR / '.env'),
        'extra': 'ignore',
    }
    
    def is_configured(self) -> bool:
        """Check if AI Projects is properly configured."""
        return bool(
            self.project_endpoint and 
            self.project_api_key and 
            self.project_api_key.get_secret_value()
        )


class AzureCredentialsConfig(BaseSettings):
    """Azure AD credentials configuration for DefaultAzureCredential.
    
    Environment variables (prefixed with AZURE_):
    - AZURE_TENANT_ID: Azure AD tenant ID
    - AZURE_CLIENT_ID: Application client ID
    - AZURE_CLIENT_SECRET: Client secret (SECRET)
    """

    tenant_id: Optional[str] = None
    client_id: Optional[str] = None
    client_secret: Optional[SecretStr] = None

    model_config = {
        'env_prefix': 'AZURE_',
        'env_file': str(BASE_DIR / '.env'),
        'extra': 'ignore'
    }
    
    def is_configured(self) -> bool:
        """Check if Azure credentials are properly configured."""
        return bool(
            self.tenant_id and 
            self.client_id and 
            self.client_secret and
            self.client_secret.get_secret_value() and
            len(self.client_id) == 36  # Valid GUID length
        )


class AppConfig(BaseSettings):
    """Main application configuration."""

    app_name: str = "DevOpsAI Genius"
    app_version: str = "2.0.0"
    debug: bool = False
    backend_host: str = "localhost"
    backend_port: int = 8000

    model_config = {
        'env_file': str(BASE_DIR / '.env'),
        'extra': 'ignore'
    }


class Config:
    """Configuration container with validation and status reporting."""

    def __init__(self):
        self.app = AppConfig()
        self.ado = AzureDevOpsConfig()
        self.ai = AzureAIConfig()
        self.ai_projects = AzureAIProjectsConfig()
        self.azure_creds = AzureCredentialsConfig()

        # For backwards compatibility
        self.app_name = self.app.app_name
        self.app_version = self.app.app_version
        self.debug = self.app.debug
        self.backend_host = self.app.backend_host
        self.backend_port = self.app.backend_port
        
        # Log configuration status (without exposing secrets)
        self._log_config_status()
    
    def _log_config_status(self):
        """Log configuration status for debugging (no secrets exposed)."""
        logger.info(f"Configuration loaded for {self.app_name} v{self.app_version}")
        logger.info(f"  ADO Configured: {self.ado.is_configured()}")
        logger.info(f"  AI Projects Configured: {self.ai_projects.is_configured()}")
        logger.info(f"  Azure Creds Configured: {self.azure_creds.is_configured()}")
        
        if self.ado.is_configured():
            logger.info(f"  ADO Organization: {self.ado.ado_organization_url}")
            logger.info(f"  ADO Project: {self.ado.ado_project}")
        
        if self.ai_projects.is_configured():
            # Only log endpoint domain, not full URL
            endpoint = self.ai_projects.project_endpoint or ""
            if endpoint:
                domain = endpoint.split('/')[2] if '/' in endpoint else endpoint
                logger.info(f"  AI Endpoint Domain: {domain}")
            if self.ai_projects.agent_name:
                logger.info(f"  AI Agent: {self.ai_projects.agent_name}")
    
    def validate_required(self, require_ado: bool = False, require_ai: bool = False) -> list[str]:
        """Validate that required configuration is present.
        
        Returns:
            List of missing configuration items (empty if all valid)
        """
        errors = []
        
        if require_ado and not self.ado.is_configured():
            errors.append("Azure DevOps configuration incomplete (check ADO_* env vars)")
        
        if require_ai:
            if not self.ai_projects.is_configured() and not self.azure_creds.is_configured():
                errors.append("Azure AI configuration incomplete (check PROJECT_* or AZURE_* env vars)")
        
        return errors


# Global configuration instance
config = Config()

