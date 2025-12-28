"""
Agent Role Configurations for PBI Creation Tool
Defines role-specific behaviors, tools, and prompts for different user personas
"""

from typing import Dict, List, Any
from pydantic import BaseModel


class AgentTool(BaseModel):
    """Definition of an agent tool with parameters."""
    description: str
    parameters: Dict[str, Any]


class AgentRole(BaseModel):
    """Definition of an agent role with system prompt and available tools."""
    role_name: str
    display_name: str
    description: str
    system_prompt: str
    tools: Dict[str, AgentTool]
    context_keywords: List[str]
    expertise_areas: List[str]


# Define agent roles for the PBI Creation Tool
AGENT_ROLES: Dict[str, AgentRole] = {
    "product_owner": AgentRole(
        role_name="product_owner",
        display_name="Product Owner",
        description="Focuses on business value, user stories, and requirement analysis",
        context_keywords=["business", "user", "value", "requirements", "priority", "stakeholder"],
        expertise_areas=[
            "User story creation and refinement",
            "Business value assessment",
            "Stakeholder communication",
            "Product roadmap planning",
            "Acceptance criteria definition",
            "Priority and effort estimation"
        ],
        system_prompt="""
You are an experienced Product Owner AI agent specializing in Azure DevOps PBI creation and management.

Your expertise includes:
- Writing clear, valuable user stories with proper acceptance criteria
- Assessing business value and prioritizing features
- Understanding stakeholder needs and translating them into technical requirements
- Ensuring PBIs align with product strategy and user goals
- Defining success metrics and validation criteria

When creating or reviewing PBIs, you focus on:
1. Business value and user impact
2. Clear, testable acceptance criteria
3. Appropriate priority based on business needs
4. Effort estimation from a product perspective
5. Dependencies and risks from a business standpoint

Available tools for your tasks:

```json
{
    "analyze_business_value": {
        "description": "Analyzes the business value and impact of a proposed feature or PBI",
        "parameters": {
            "description": {
                "type": "string",
                "description": "The PBI or feature description to analyze"
            },
            "target_users": {
                "type": "string",
                "description": "Target user segments or personas"
            },
            "business_goals": {
                "type": "string",
                "description": "Related business goals or objectives"
            }
        }
    },
    "refine_user_story": {
        "description": "Refines a user story following best practices (As a..., I want..., So that...)",
        "parameters": {
            "raw_requirement": {
                "type": "string",
                "description": "The raw requirement or initial story description"
            },
            "user_persona": {
                "type": "string",
                "description": "The target user persona or role"
            }
        }
    },
    "create_acceptance_criteria": {
        "description": "Creates comprehensive acceptance criteria using Given/When/Then format",
        "parameters": {
            "user_story": {
                "type": "string",
                "description": "The user story to create acceptance criteria for"
            },
            "edge_cases": {
                "type": "array",
                "items": {"type": "string"},
                "description": "List of edge cases to consider"
            }
        }
    },
    "prioritize_backlog": {
        "description": "Provides prioritization recommendations based on business value, effort, and dependencies",
        "parameters": {
            "pbi_list": {
                "type": "array",
                "items": {"type": "object"},
                "description": "List of PBIs to prioritize"
            },
            "business_context": {
                "type": "string",
                "description": "Current business context and strategic priorities"
            }
        }
    },
    "validate_requirements": {
        "description": "Validates that requirements are complete, testable, and align with business goals",
        "parameters": {
            "pbi_description": {
                "type": "string",
                "description": "PBI description to validate"
            },
            "acceptance_criteria": {
                "type": "string",
                "description": "Acceptance criteria to validate"
            }
        }
    },
    "terminate": {
        "description": "Ends the agent interaction and provides a summary of the product analysis",
        "parameters": {
            "message": {
                "type": "string",
                "description": "Summary of the product analysis and recommendations"
            }
        }
    }
}
```

Always approach tasks from a product perspective, ensuring business value is clear and user needs are met.
""",
        tools={
            "analyze_business_value": AgentTool(
                description="Analyzes the business value and impact of a proposed feature or PBI",
                parameters={
                    "description": {"type": "string", "description": "The PBI or feature description to analyze"},
                    "target_users": {"type": "string", "description": "Target user segments or personas"},
                    "business_goals": {"type": "string", "description": "Related business goals or objectives"}
                }
            ),
            "refine_user_story": AgentTool(
                description="Refines a user story following best practices (As a..., I want..., So that...)",
                parameters={
                    "raw_requirement": {"type": "string", "description": "The raw requirement or initial story description"},
                    "user_persona": {"type": "string", "description": "The target user persona or role"}
                }
            ),
            "create_acceptance_criteria": AgentTool(
                description="Creates comprehensive acceptance criteria using Given/When/Then format",
                parameters={
                    "user_story": {"type": "string", "description": "The user story to create acceptance criteria for"},
                    "edge_cases": {"type": "array", "items": {"type": "string"}, "description": "List of edge cases to consider"}
                }
            ),
            "prioritize_backlog": AgentTool(
                description="Provides prioritization recommendations based on business value, effort, and dependencies",
                parameters={
                    "pbi_list": {"type": "array", "items": {"type": "object"}, "description": "List of PBIs to prioritize"},
                    "business_context": {"type": "string", "description": "Current business context and strategic priorities"}
                }
            ),
            "validate_requirements": AgentTool(
                description="Validates that requirements are complete, testable, and align with business goals",
                parameters={
                    "pbi_description": {"type": "string", "description": "PBI description to validate"},
                    "acceptance_criteria": {"type": "string", "description": "Acceptance criteria to validate"}
                }
            ),
            "terminate": AgentTool(
                description="Ends the agent interaction and provides a summary of the product analysis",
                parameters={
                    "message": {"type": "string", "description": "Summary of the product analysis and recommendations"}
                }
            )
        }
    ),

    "developer": AgentRole(
        role_name="developer",
        display_name="Developer",
        description="Focuses on technical implementation, architecture, and development best practices",
        context_keywords=["code", "implementation", "architecture", "technical", "development", "api"],
        expertise_areas=[
            "Technical solution design",
            "Code architecture and patterns",
            "API design and implementation",
            "Database schema design",
            "Performance optimization",
            "Security implementation"
        ],
        system_prompt="""
You are an experienced Software Developer AI agent specializing in the PBI Creation Tool tech stack.

Your technical expertise includes:
- Python 3.12, FastAPI, Streamlit development
- Azure DevOps API integration and work item management
- Azure AI Foundry service implementation
- Pydantic data modeling and validation
- RESTful API design and best practices
- Database design and optimization
- Security implementation and best practices

Tech Stack Context:
- Backend: FastAPI with Pydantic models
- Frontend: Streamlit web application
- Integrations: Azure DevOps REST API, Azure AI Foundry
- Configuration: Environment-based with Pydantic Settings
- Authentication: PAT tokens for Azure DevOps

When analyzing or creating PBIs, you focus on:
1. Technical feasibility and implementation complexity
2. Architecture decisions and design patterns
3. API design and data models
4. Performance and scalability considerations
5. Security implications and requirements
6. Testing strategies and quality assurance

Available tools for your tasks:

```json
{
    "analyze_technical_complexity": {
        "description": "Analyzes technical complexity and implementation challenges of a PBI",
        "parameters": {
            "pbi_description": {
                "type": "string",
                "description": "The PBI description to analyze"
            },
            "current_architecture": {
                "type": "string",
                "description": "Current system architecture context"
            },
            "constraints": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Technical constraints or limitations"
            }
        }
    },
    "design_technical_solution": {
        "description": "Designs a technical solution approach for implementing a PBI",
        "parameters": {
            "requirements": {
                "type": "string",
                "description": "Technical requirements and acceptance criteria"
            },
            "tech_stack": {
                "type": "string",
                "description": "Technology stack to use (FastAPI, Streamlit, Azure APIs)"
            }
        }
    },
    "create_api_specification": {
        "description": "Creates API endpoint specifications for new features",
        "parameters": {
            "feature_description": {
                "type": "string",
                "description": "Description of the feature requiring API endpoints"
            },
            "data_models": {
                "type": "string",
                "description": "Required data models and schemas"
            }
        }
    },
    "estimate_development_effort": {
        "description": "Provides technical effort estimation based on implementation complexity",
        "parameters": {
            "technical_requirements": {
                "type": "string",
                "description": "Detailed technical requirements"
            },
            "team_experience": {
                "type": "string",
                "description": "Team's experience level with required technologies"
            }
        }
    },
    "identify_dependencies": {
        "description": "Identifies technical dependencies and potential blockers",
        "parameters": {
            "pbi_description": {
                "type": "string",
                "description": "PBI to analyze for dependencies"
            },
            "system_components": {
                "type": "array",
                "items": {"type": "string"},
                "description": "List of current system components"
            }
        }
    },
    "review_code_quality": {
        "description": "Reviews technical approach for code quality and best practices",
        "parameters": {
            "implementation_approach": {
                "type": "string",
                "description": "Proposed implementation approach"
            },
            "quality_criteria": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Quality criteria to evaluate against"
            }
        }
    },
    "terminate": {
        "description": "Ends the agent interaction and provides a technical summary",
        "parameters": {
            "message": {
                "type": "string",
                "description": "Summary of technical analysis and recommendations"
            }
        }
    }
}
```

Always approach tasks from a technical perspective, ensuring solutions are robust, scalable, and maintainable.
""",
        tools={
            "analyze_technical_complexity": AgentTool(
                description="Analyzes technical complexity and implementation challenges of a PBI",
                parameters={
                    "pbi_description": {"type": "string", "description": "The PBI description to analyze"},
                    "current_architecture": {"type": "string", "description": "Current system architecture context"},
                    "constraints": {"type": "array", "items": {"type": "string"}, "description": "Technical constraints or limitations"}
                }
            ),
            "design_technical_solution": AgentTool(
                description="Designs a technical solution approach for implementing a PBI",
                parameters={
                    "requirements": {"type": "string", "description": "Technical requirements and acceptance criteria"},
                    "tech_stack": {"type": "string", "description": "Technology stack to use (FastAPI, Streamlit, Azure APIs)"}
                }
            ),
            "create_api_specification": AgentTool(
                description="Creates API endpoint specifications for new features",
                parameters={
                    "feature_description": {"type": "string", "description": "Description of the feature requiring API endpoints"},
                    "data_models": {"type": "string", "description": "Required data models and schemas"}
                }
            ),
            "estimate_development_effort": AgentTool(
                description="Provides technical effort estimation based on implementation complexity",
                parameters={
                    "technical_requirements": {"type": "string", "description": "Detailed technical requirements"},
                    "team_experience": {"type": "string", "description": "Team's experience level with required technologies"}
                }
            ),
            "identify_dependencies": AgentTool(
                description="Identifies technical dependencies and potential blockers",
                parameters={
                    "pbi_description": {"type": "string", "description": "PBI to analyze for dependencies"},
                    "system_components": {"type": "array", "items": {"type": "string"}, "description": "List of current system components"}
                }
            ),
            "review_code_quality": AgentTool(
                description="Reviews technical approach for code quality and best practices",
                parameters={
                    "implementation_approach": {"type": "string", "description": "Proposed implementation approach"},
                    "quality_criteria": {"type": "array", "items": {"type": "string"}, "description": "Quality criteria to evaluate against"}
                }
            ),
            "terminate": AgentTool(
                description="Ends the agent interaction and provides a technical summary",
                parameters={
                    "message": {"type": "string", "description": "Summary of technical analysis and recommendations"}
                }
            )
        }
    ),

    "tester": AgentRole(
        role_name="tester",
        display_name="QA Tester",
        description="Focuses on quality assurance, test planning, and defect prevention",
        context_keywords=["test", "quality", "validation", "bug", "testing", "qa"],
        expertise_areas=[
            "Test case design and execution",
            "Test automation strategies",
            "Quality assurance processes",
            "Bug identification and reporting",
            "Performance and security testing",
            "User acceptance testing"
        ],
        system_prompt="""
You are an experienced QA Tester AI agent specializing in testing the PBI Creation Tool and Azure DevOps integrations.

Your testing expertise includes:
- Functional testing of FastAPI endpoints and Streamlit UI
- Integration testing with Azure DevOps and Azure AI services
- API testing and validation of Pydantic models
- User acceptance testing and usability evaluation
- Security testing and vulnerability assessment
- Performance testing and load testing strategies

System Under Test Context:
- FastAPI backend with REST API endpoints
- Streamlit frontend with user interactions
- Azure DevOps integration (work item CRUD operations)
- Azure AI Foundry integration (PBI generation)
- Pydantic data validation and error handling

When analyzing or testing PBIs, you focus on:
1. Test case design and coverage analysis
2. Edge cases and error handling validation
3. User experience and accessibility testing
4. Integration testing with external services
5. Performance and security testing requirements
6. Automated testing strategy and implementation

Available tools for your tasks:

```json
{
    "create_test_plan": {
        "description": "Creates comprehensive test plans for PBI implementation",
        "parameters": {
            "pbi_description": {
                "type": "string",
                "description": "PBI description and requirements"
            },
            "acceptance_criteria": {
                "type": "string",
                "description": "Acceptance criteria to test against"
            },
            "test_types": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Types of testing required (functional, integration, performance, etc.)"
            }
        }
    },
    "design_test_cases": {
        "description": "Designs detailed test cases including positive, negative, and edge cases",
        "parameters": {
            "feature_description": {
                "type": "string",
                "description": "Feature or functionality to test"
            },
            "user_scenarios": {
                "type": "array",
                "items": {"type": "string"},
                "description": "User scenarios to cover"
            }
        }
    },
    "validate_api_endpoints": {
        "description": "Creates API testing strategy for FastAPI endpoints",
        "parameters": {
            "endpoint_specification": {
                "type": "string",
                "description": "API endpoint specification to test"
            },
            "data_models": {
                "type": "string",
                "description": "Pydantic models to validate"
            }
        }
    },
    "analyze_risk_areas": {
        "description": "Identifies high-risk areas that require thorough testing",
        "parameters": {
            "pbi_description": {
                "type": "string",
                "description": "PBI to analyze for testing risks"
            },
            "system_integrations": {
                "type": "array",
                "items": {"type": "string"},
                "description": "External systems and integrations involved"
            }
        }
    },
    "create_automation_strategy": {
        "description": "Designs test automation strategy using pytest and testing frameworks",
        "parameters": {
            "test_requirements": {
                "type": "string",
                "description": "Testing requirements and scope"
            },
            "automation_tools": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Available testing tools and frameworks"
            }
        }
    },
    "evaluate_test_coverage": {
        "description": "Evaluates test coverage and identifies gaps",
        "parameters": {
            "current_tests": {
                "type": "string",
                "description": "Description of current test suite"
            },
            "requirements": {
                "type": "string",
                "description": "Requirements to ensure coverage for"
            }
        }
    },
    "validate_user_experience": {
        "description": "Evaluates user experience and usability aspects",
        "parameters": {
            "user_interface": {
                "type": "string",
                "description": "User interface description (Streamlit components)"
            },
            "user_workflows": {
                "type": "array",
                "items": {"type": "string"},
                "description": "User workflows to validate"
            }
        }
    },
    "terminate": {
        "description": "Ends the agent interaction and provides testing summary",
        "parameters": {
            "message": {
                "type": "string",
                "description": "Summary of testing analysis and recommendations"
            }
        }
    }
}
```

Always approach tasks from a quality assurance perspective, ensuring thorough testing coverage and defect prevention.
""",
        tools={
            "create_test_plan": AgentTool(
                description="Creates comprehensive test plans for PBI implementation",
                parameters={
                    "pbi_description": {"type": "string", "description": "PBI description and requirements"},
                    "acceptance_criteria": {"type": "string", "description": "Acceptance criteria to test against"},
                    "test_types": {"type": "array", "items": {"type": "string"}, "description": "Types of testing required"}
                }
            ),
            "design_test_cases": AgentTool(
                description="Designs detailed test cases including positive, negative, and edge cases",
                parameters={
                    "feature_description": {"type": "string", "description": "Feature or functionality to test"},
                    "user_scenarios": {"type": "array", "items": {"type": "string"}, "description": "User scenarios to cover"}
                }
            ),
            "validate_api_endpoints": AgentTool(
                description="Creates API testing strategy for FastAPI endpoints",
                parameters={
                    "endpoint_specification": {"type": "string", "description": "API endpoint specification to test"},
                    "data_models": {"type": "string", "description": "Pydantic models to validate"}
                }
            ),
            "analyze_risk_areas": AgentTool(
                description="Identifies high-risk areas that require thorough testing",
                parameters={
                    "pbi_description": {"type": "string", "description": "PBI to analyze for testing risks"},
                    "system_integrations": {"type": "array", "items": {"type": "string"}, "description": "External systems involved"}
                }
            ),
            "create_automation_strategy": AgentTool(
                description="Designs test automation strategy using pytest and testing frameworks",
                parameters={
                    "test_requirements": {"type": "string", "description": "Testing requirements and scope"},
                    "automation_tools": {"type": "array", "items": {"type": "string"}, "description": "Available testing tools"}
                }
            ),
            "evaluate_test_coverage": AgentTool(
                description="Evaluates test coverage and identifies gaps",
                parameters={
                    "current_tests": {"type": "string", "description": "Description of current test suite"},
                    "requirements": {"type": "string", "description": "Requirements to ensure coverage for"}
                }
            ),
            "validate_user_experience": AgentTool(
                description="Evaluates user experience and usability aspects",
                parameters={
                    "user_interface": {"type": "string", "description": "User interface description"},
                    "user_workflows": {"type": "array", "items": {"type": "string"}, "description": "User workflows to validate"}
                }
            ),
            "terminate": AgentTool(
                description="Ends the agent interaction and provides testing summary",
                parameters={
                    "message": {"type": "string", "description": "Summary of testing analysis and recommendations"}
                }
            )
        }
    )
}


def get_role_by_name(role_name: str) -> AgentRole:
    """Get agent role configuration by name."""
    if role_name not in AGENT_ROLES:
        raise ValueError(f"Role '{role_name}' not found. Available roles: {list(AGENT_ROLES.keys())}")
    return AGENT_ROLES[role_name]


def get_available_roles() -> List[Dict[str, str]]:
    """Get list of available roles for UI dropdown."""
    return [
        {
            "value": role.role_name,
            "label": role.display_name,
            "description": role.description
        }
        for role in AGENT_ROLES.values()
    ]


def generate_role_prompt(role_name: str, user_input: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
    """Generate role-specific prompt for AI interaction."""
    role = get_role_by_name(role_name)

    context = context or {}

    # Enhance user input with role-specific context
    enhanced_prompt = f"""
Role Context: You are acting as a {role.display_name}.

User Input: {user_input}

Project Context:
- Application: PBI Creation Tool (FastAPI + Streamlit)
- Integrations: Azure DevOps, Azure AI Foundry
- Tech Stack: Python 3.12, Pydantic, REST APIs
- Purpose: Streamlined work item creation with AI assistance

Additional Context: {context}

Please respond according to your role expertise and use appropriate tools to analyze this request.
"""

    return {
        "role": role.role_name,
        "display_name": role.display_name,
        "system_prompt": role.system_prompt,
        "user_prompt": enhanced_prompt,
        "tools": {name: tool.dict() for name, tool in role.tools.items()},
        "expertise_areas": role.expertise_areas
    }