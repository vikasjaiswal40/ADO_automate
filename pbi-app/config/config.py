"""Configuration module for PBI Application"""

import os
from typing import Optional
from pydantic import SecretStr
from pydantic_settings import BaseSettings


class AzureDevOpsConfig(BaseSettings):
    """Azure DevOps configuration settings"""

    ado_organization_url: str = "https://dev.azure.com/vikasjaiswal0949/"
    ado_project: str = "Relisoft"
    ado_pat_token: SecretStr = "773rTXAAYQmD8GWyVCax2kgr0Vgic6LbfPcESTYMTKsIKnREz8bwJQQJ99BLACAAAAAbRFs1AAASAZDO2GDH"

    model_config = {
        'env_prefix': 'ADO_',
        'env_file': '../.env',
        'extra': 'ignore'
    }


class AzureAIConfig(BaseSettings):
    """Azure AI Foundry Services configuration settings"""

    ai_api_key: Optional[SecretStr] = None
    ai_endpoint: Optional[str] = None
    ai_api_version: str = "2025-11-15-preview"
    ai_model: str = "gpt-4"
    ai_application: str = "test"

    model_config = {
        'env_prefix': 'AZURE_AI_',
        'env_file': '../.env',
        'extra': 'ignore'
    }



class AzureAIProjectsConfig(BaseSettings):
    """Azure AI Projects specific configuration"""

    # Allow reading from non-prefixed env vars if needed
    project_endpoint: Optional[str] = None
    project_api_key: Optional[SecretStr] = None
    agent_name: Optional[str] = None

    model_config = {
        'env_file': '../.env',
        'extra': 'ignore',
        # Map fields to environment variables case-insensitively
    }



class AzureCredentialsConfig(BaseSettings):
    """Azure AD credentials configuration for DefaultAzureCredential"""

    tenant_id: Optional[str] = None
    client_id: Optional[str] = None
    client_secret: Optional[SecretStr] = None

    model_config = {
        'env_prefix': 'AZURE_',
        'env_file': '../.env',
        'extra': 'ignore'
    }


class AppConfig(BaseSettings):
    """Main application configuration"""

    app_name: str = "PBI Creation Tool"
    app_version: str = "1.0.0"
    debug: bool = False
    backend_host: str = "localhost"
    backend_port: int = 8000

    model_config = {
        'env_file': '../.env',
        'extra': 'ignore'
    }


# Create configuration instances
class Config:
    """Configuration container"""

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


# Global configuration instance
config = Config()