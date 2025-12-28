"""Configuration package for PBI Application"""

from .config import config, AppConfig, AzureDevOpsConfig, AzureAIConfig

# Import agent roles for backend compatibility
try:
    from .agent_roles import AGENT_ROLES, get_role_by_name, get_available_roles, generate_role_prompt
    __all__ = ["config", "AppConfig", "AzureDevOpsConfig", "AzureAIConfig",
               "AGENT_ROLES", "get_role_by_name", "get_available_roles", "generate_role_prompt"]
except ImportError:
    # If agent_roles can't be imported, just export the config items
    __all__ = ["config", "AppConfig", "AzureDevOpsConfig", "AzureAIConfig"]