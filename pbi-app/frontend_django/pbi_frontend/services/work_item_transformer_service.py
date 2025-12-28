"""
Work Item Transformer Service
Transforms user input into refined, complete work items following Azure DevOps standards.
Acts as a senior DevOps architect and product owner.
"""

import json
import logging
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

logger = logging.getLogger(__name__)


# ============================================================================
# Enums and Constants
# ============================================================================

class WorkItemType(str, Enum):
    """Supported work item types."""
    EPIC = "Epic"
    FEATURE = "Feature"
    PBI = "PBI"
    TASK = "Task"
    BUG = "Bug"


# Azure DevOps Work Item Type Mappings
WORK_ITEM_TYPE_MAP = {
    "Epic": "Epic",
    "Feature": "Feature",
    "PBI": "Product Backlog Item",
    "Task": "Task",
    "Bug": "Bug"
}


# ============================================================================
# Request/Response Models
# ============================================================================

class WorkItemTransformRequest(BaseModel):
    """Request model for work item transformation."""
    work_item_type: str = Field(..., description="Type: Epic, Feature, PBI, Task, or Bug")
    description: str = Field(..., description="User description of the work item")
    persona: Optional[str] = Field("Business Owner", description="Persona to adopt: Business Owner, Developer, Tester")
    context: Optional[str] = Field(None, description="Additional context provided by user")


class DependentItem(BaseModel):
    """Model for dependent work items (legacy - kept for backward compatibility)."""
    title: str = Field(..., description="Title of the dependent item")
    description: str = Field(..., description="Short description and purpose")


class ChildPBI(BaseModel):
    """Model for PBI child items (used under Features)."""
    title: str = Field(..., description="PBI title in user story format")
    description: str = Field(..., description="PBI description")
    acceptanceCriteria: List[str] = Field(default_factory=list, description="Acceptance criteria for the PBI")


class ChildFeature(BaseModel):
    """Model for Feature child items (used under Epics).
    Each Feature contains its own child PBIs."""
    title: str = Field(..., description="Feature title")
    description: str = Field(..., description="Feature description")
    acceptanceCriteria: List[str] = Field(default_factory=list, description="Acceptance criteria for the Feature")
    child_pbis: List[ChildPBI] = Field(default_factory=list, description="PBIs under this Feature")


class WorkItemAIResponse(BaseModel):
    """AI-generated work item response."""
    workItemType: str = Field(..., description="Work item type")
    title: str = Field(..., description="Refined title")
    description: str = Field(..., description="Expanded description")
    acceptanceCriteria: List[str] = Field(..., description="List of acceptance criteria")

    # New hierarchy fields
    child_features: List[ChildFeature] = Field(default_factory=list, description="Feature children (for Epics)")
    child_pbis: List[ChildPBI] = Field(default_factory=list, description="PBI children (for Features)")

    # Deprecated fields (kept for backward compatibility)
    dependencies: List[DependentItem] = Field(default_factory=list, description="[DEPRECATED] Use child_features instead")
    child_items: List["WorkItemAIResponse"] = Field(default_factory=list, description="[DEPRECATED] Use child_features/child_pbis instead")


class WorkItemTransformResponse(BaseModel):
    """Complete transformation response."""
    refinedPromptSentToAI: str = Field(..., description="The improved prompt generated based on user input")
    aiResponse: WorkItemAIResponse = Field(..., description="AI-generated work item details")


# ============================================================================
# Work Item Transformer Service
# ============================================================================

class WorkItemTransformerService:
    """Service for transforming user input into refined work items."""

    def __init__(self, ai_service=None):
        """
        Initialize the transformer service.
        
        Args:
            ai_service: Optional Azure AI service for enhanced transformations
        """
        self.ai_service = ai_service
        logger.info("Work Item Transformer Service initialized")

    def set_ai_service(self, ai_service):
        """Set the AI service for transformations."""
        self.ai_service = ai_service

    def transform_work_item(self, request: WorkItemTransformRequest) -> WorkItemTransformResponse:
        """
        Transform user input into a refined, complete work item.
        
        Args:
            request: WorkItemTransformRequest containing work item type, description, and context
            
        Returns:
            WorkItemTransformResponse with refined prompt and AI response
        """
        try:
            # Validate work item type
            if request.work_item_type not in WORK_ITEM_TYPE_MAP:
                raise ValueError(f"Invalid work item type: {request.work_item_type}. "
                               f"Must be one of: {', '.join(WORK_ITEM_TYPE_MAP.keys())}")

            # Build the refined prompt for AI
            refined_prompt = self._build_refined_prompt(request)

            # Get AI response (use AI service if available, otherwise fallback)
            # Get AI response (use AI service if available)
            if self.ai_service and self.ai_service.is_available():
                ai_response = self._generate_with_ai(request, refined_prompt)
            else:
                # User requested NO FALLBACK to debug AI issues
                raise Exception("Azure AI Service is not available or configured. Fallback is disabled.")

            # Log hierarchy information (no recursion needed - AI generates full hierarchy in one call)
            if request.work_item_type == "Epic" and ai_response.child_features:
                total_pbis = sum(len(f.child_pbis) for f in ai_response.child_features)
                logger.info(f"Epic '{ai_response.title}' generated with {len(ai_response.child_features)} Features and {total_pbis} PBIs")
            elif request.work_item_type == "Feature" and ai_response.child_pbis:
                logger.info(f"Feature '{ai_response.title}' generated with {len(ai_response.child_pbis)} PBIs")

            # Return the complete response
            return WorkItemTransformResponse(
                refinedPromptSentToAI=refined_prompt,
                aiResponse=ai_response
            )

        except Exception as e:
            logger.error(f"Error transforming work item: {e}")
            raise

    def _build_refined_prompt(self, request: WorkItemTransformRequest) -> str:
        """
        Build a refined prompt for the AI based on the work item type and description.
        """
        work_item_type = request.work_item_type
        description = request.description
        persona = request.persona or "Business Owner"
        context = request.context or "No additional context provided"

        persona_instruction = ""
        if persona == "Developer":
            persona_instruction = "Focus heavily on technical implementation, architecture, code logic, and edge cases."
        elif persona == "Tester":
            persona_instruction = "Focus heavily on edge cases, validation, happiness/sadness paths, and testability."
        else: # Business Owner
            persona_instruction = "Focus heavily on business value, ROI, user benefits, and high-level requirements."

        prompt = f"""You are a senior DevOps architect acting as a **{persona}**.
{persona_instruction}

Your task is to transform the following user input into a refined and complete work item following Azure DevOps standards.

**Work Item Type**: {work_item_type}
**User Description**: {description}
**Additional Context**: {context}

**Requirements**:
1. Rewrite and enhance the user's description using:
   - Clear acceptance criteria (Gherkin format preferred: Given/When/Then)
   - Business justification (why this work is valuable)
   - Technical considerations (implementation details, architecture, dependencies)
   - Constraints and assumptions (limitations, prerequisites)
   - Success metrics (how to measure completion)

2. Create a refined title that is clear, concise, and follows Azure DevOps best practices

3. Expand the description to be comprehensive and detailed
"""

        # Add hierarchy-specific instructions based on work item type
        if work_item_type == "Epic":
            prompt += """
4. For EPIC work items, generate a COMPLETE HIERARCHY:

   a) Generate 3-5 FEATURE child items:
      - Each Feature represents a major deliverable within this Epic
      - Each Feature must include: title, description, acceptanceCriteria (2-3 items)
      - Features should be independent but collectively achieve the Epic goal

   b) For EACH Feature, generate 2-4 PBI child items:
      - Each PBI follows "As a [user], I want [goal] so that [benefit]" format
      - Each PBI includes: title, description, acceptanceCriteria (2-3 items)
      - PBIs should be INVEST-compliant (Independent, Negotiable, Valuable, Estimable, Small, Testable)

   Structure: Epic contains Features, each Feature contains PBIs.
"""
        elif work_item_type == "Feature":
            prompt += """
4. For FEATURE work items, generate 2-4 PBI child items:
   - Each PBI follows "As a [user], I want [goal] so that [benefit]" format
   - Each PBI includes: title, description, acceptanceCriteria (2-3 items)
   - PBIs should be INVEST-compliant (Independent, Negotiable, Valuable, Estimable, Small, Testable)
   - PBIs should collectively implement the Feature's functionality
"""

        prompt += self._get_type_specific_guidance(work_item_type)

        # Add JSON schema based on work item type
        if work_item_type == "Epic":
            prompt += """

**Output Format** (respond with valid JSON only, no markdown):
{
  "workItemType": "Epic",
  "title": "<refined epic title>",
  "description": "<expanded description with business justification, technical considerations, constraints, and success metrics>",
  "acceptanceCriteria": [
    "<criterion 1 in Given/When/Then format>",
    "<criterion 2 in Given/When/Then format>"
  ],
  "child_features": [
    {
      "title": "<feature title>",
      "description": "<feature description>",
      "acceptanceCriteria": ["<criterion 1>", "<criterion 2>"],
      "child_pbis": [
        {
          "title": "<PBI title - user story format>",
          "description": "<PBI description>",
          "acceptanceCriteria": ["<criterion 1>", "<criterion 2>"]
        }
      ]
    }
  ]
}

**IMPORTANT**:
- Generate 3-5 Features, each with 2-4 PBIs
- Do not include placeholders like "TBD"
- Ensure all fields are populated with meaningful content
- Use Gherkin format (Given/When/Then) for acceptance criteria
"""
        elif work_item_type == "Feature":
            prompt += """

**Output Format** (respond with valid JSON only, no markdown):
{
  "workItemType": "Feature",
  "title": "<refined feature title>",
  "description": "<expanded description with business justification, technical considerations, constraints, and success metrics>",
  "acceptanceCriteria": [
    "<criterion 1 in Given/When/Then format>",
    "<criterion 2 in Given/When/Then format>"
  ],
  "child_pbis": [
    {
      "title": "<PBI title - user story format>",
      "description": "<PBI description>",
      "acceptanceCriteria": ["<criterion 1>", "<criterion 2>"]
    }
  ]
}

**IMPORTANT**:
- Generate 2-4 PBIs for this Feature
- Do not include placeholders like "TBD"
- Ensure all fields are populated with meaningful content
- Use Gherkin format (Given/When/Then) for acceptance criteria
"""
        else:
            prompt += """

**Output Format** (respond with valid JSON only, no markdown):
{
  "workItemType": "<PBI | Task | Bug>",
  "title": "<refined title>",
  "description": "<expanded description with business justification, technical considerations, constraints, and success metrics>",
  "acceptanceCriteria": [
    "<criterion 1 in Given/When/Then format>",
    "<criterion 2 in Given/When/Then format>",
    "..."
  ]
}

**IMPORTANT**:
- Do not include placeholders like "TBD"
- Ensure all fields are populated with meaningful content
- Use Gherkin format (Given/When/Then) for acceptance criteria when applicable
"""

        return prompt

    def _get_type_specific_guidance(self, work_item_type: str) -> str:
        """Get specific guidance based on work item type."""
        
        guidance = {
            "Epic": """
**Epic Guidance**:
- Epics represent large bodies of work that span multiple sprints
- Focus on strategic business value and high-level outcomes
- Include vision and scope
- Dependencies should break down the epic into Features or PBIs
- Acceptance criteria should define overall epic completion
""",
            "Feature": """
**Feature Guidance**:
- Features are deliverable functionality under an Epic
- Focus on user-facing capabilities
- Include functional and non-functional requirements
- Acceptance criteria should be testable and specific
- Consider integration points and dependencies
""",
            "PBI": """
**PBI (Product Backlog Item) Guidance**:
- Use User Story format: "As a [user], I want [goal] so that [benefit]"
- Follow INVEST criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable)
- Include 3-7 specific acceptance criteria using Given/When/Then format
- Consider edge cases and error handling
- Size should fit within a single sprint
""",
            "Task": """
**Task Guidance**:
- Tasks are technical work items focusing on implementation
- Use action-oriented titles starting with verbs (Implement, Configure, Write, Update)
- Include step-by-step technical approach
- Define clear Definition of Done criteria
- Estimate in hours (1-8 hours typical)
- Consider technical dependencies and architecture
""",
            "Bug": """
**Bug Guidance**:
- Bugs describe defects or issues with existing functionality
- Include Steps to Reproduce (clear, numbered steps)
- Define Expected Behavior vs Actual Behavior
- Include environment details (browser, OS, version if applicable)
- Assign severity level (Critical, High, Medium, Low)
- Consider impact on users and business
"""
        }
        
        return guidance.get(work_item_type, "")

    def _generate_with_ai(self, request: WorkItemTransformRequest, refined_prompt: str) -> WorkItemAIResponse:
        """Generate work item using Azure AI service."""
        system_prompt = "You are a senior DevOps architect and product owner. Respond with valid JSON only."

        # Use the new chat_completion method that handles agent-based and direct API
        content = self.ai_service.chat_completion(system_prompt, refined_prompt)

        if content:
            json_content = self._extract_json(content)
            ai_data = json.loads(json_content)

            # Parse child_features (for Epics)
            child_features = []
            for feature_data in ai_data.get("child_features", []):
                child_pbis = [
                    ChildPBI(
                        title=pbi.get("title", ""),
                        description=pbi.get("description", ""),
                        acceptanceCriteria=pbi.get("acceptanceCriteria", [])
                    )
                    for pbi in feature_data.get("child_pbis", [])
                ]
                child_features.append(ChildFeature(
                    title=feature_data.get("title", ""),
                    description=feature_data.get("description", ""),
                    acceptanceCriteria=feature_data.get("acceptanceCriteria", []),
                    child_pbis=child_pbis
                ))

            # Parse child_pbis (for Features)
            child_pbis = [
                ChildPBI(
                    title=pbi.get("title", ""),
                    description=pbi.get("description", ""),
                    acceptanceCriteria=pbi.get("acceptanceCriteria", [])
                )
                for pbi in ai_data.get("child_pbis", [])
            ]

            # Parse legacy dependencies (for backward compatibility)
            dependencies = [
                DependentItem(**dep) for dep in ai_data.get("dependencies", [])
            ]

            return WorkItemAIResponse(
                workItemType=ai_data.get("workItemType", request.work_item_type),
                title=ai_data.get("title", ""),
                description=ai_data.get("description", ""),
                acceptanceCriteria=ai_data.get("acceptanceCriteria", []),
                child_features=child_features,
                child_pbis=child_pbis,
                dependencies=dependencies
            )
        else:
            raise Exception("Azure AI API returned an empty or invalid response.")

    def _extract_json(self, content: str) -> str:
        """Extract JSON from content that may include markdown code blocks."""
        content = content.strip()
        
        # Handle ```json ... ```
        if "```json" in content:
            start = content.find("```json") + 7
            end = content.find("```", start)
            if end != -1:
                return content[start:end].strip()
        
        # Handle ``` ... ``` (no lang specifier)
        if "```" in content:
            start = content.find("```") + 3
            end = content.find("```", start)
            if end != -1:
                return content[start:end].strip()

        # Handle simple start/end if no code blocks
        if content.startswith("{") and content.endswith("}"):
            return content

        return content

    def _generate_fallback(self, request: WorkItemTransformRequest) -> WorkItemAIResponse:
        """Generate work item using structured fallback logic."""
        
        work_item_type = request.work_item_type
        description = request.description
        context = request.context or ""
        
        title = self._generate_title(work_item_type, description)
        enhanced_description = self._generate_description(work_item_type, description, context)
        acceptance_criteria = self._generate_acceptance_criteria(work_item_type, description)
        
        dependencies = []
        if work_item_type == "Epic":
            dependencies = self._generate_epic_dependencies(description, context)
        
        return WorkItemAIResponse(
            workItemType=work_item_type,
            title=title,
            description=enhanced_description,
            acceptanceCriteria=acceptance_criteria,
            dependencies=dependencies
        )

    def _generate_title(self, work_item_type: str, description: str) -> str:
        """Generate a refined title from the description."""
        title = description.split('.')[0].strip()
        if len(title) > 80:
            title = title[:77] + "..."
        
        if work_item_type == "Task" and not any(title.lower().startswith(verb) for verb in ['implement', 'create', 'update', 'configure', 'write', 'develop']):
            title = f"Implement {title}"
        elif work_item_type == "Bug" and not title.lower().startswith('bug'):
            title = f"Bug: {title}"
            
        return title

    def _generate_description(self, work_item_type: str, description: str, context: str) -> str:
        """Generate an enhanced description with business justification, technical considerations, etc."""
        
        enhanced = f"**Description:**\n{description}\n\n"
        
        if context:
            enhanced += f"**Context:**\n{context}\n\n"
        
        if work_item_type in ["Epic", "Feature", "PBI"]:
            enhanced += """**Business Justification:**
This work item addresses a key business need and will provide value by improving user experience, enhancing functionality, and supporting strategic objectives.

**Success Metrics:**
- Feature adoption rate
- User satisfaction improvement
- Reduction in support tickets
- Performance improvements
"""
        
        enhanced += """
**Technical Considerations:**
- Ensure compatibility with existing system architecture
- Follow coding standards and best practices
- Include appropriate error handling and logging
- Consider scalability and performance implications
- Plan for testing and quality assurance

**Constraints and Assumptions:**
- Work must be completed within sprint timeframe
- Existing infrastructure and technology stack will be used
- Dependencies on other teams have been identified
- Required resources and expertise are available
"""
        
        return enhanced

    def _generate_acceptance_criteria(self, work_item_type: str, description: str) -> List[str]:
        """Generate acceptance criteria in Gherkin format."""
        
        if work_item_type == "Bug":
            return [
                "Given the bug fix is deployed, When the user performs the action, Then the expected behavior occurs",
                "Given the fix is implemented, When regression tests are run, Then all tests pass",
                "Given the issue is resolved, When the user verifies the fix, Then the bug is confirmed closed"
            ]
        elif work_item_type == "Task":
            return [
                "Code is implemented following project coding standards",
                "Unit tests are written with >80% code coverage",
                "Code review is completed and approved",
                "Documentation is updated to reflect changes",
                "Integration tests pass successfully"
            ]
        else:
            return [
                "Given a user accesses the feature, When they perform the primary action, Then the expected result is achieved",
                "Given the feature is implemented, When edge cases are tested, Then appropriate error handling occurs",
                "Given the functionality is complete, When acceptance tests are run, Then all criteria pass",
                "Given the work is finished, When stakeholders review, Then business requirements are met"
            ]

    def _generate_epic_dependencies(self, description: str, context: str) -> List[DependentItem]:
        """Generate 3-7 dependent items for an Epic."""
        
        dependencies = [
            DependentItem(
                title="User Interface Design and Prototype",
                description="Create UI/UX designs and interactive prototypes for user validation and development guidance"
            ),
            DependentItem(
                title="Backend API Development",
                description="Develop RESTful APIs and business logic to support frontend functionality and data operations"
            ),
            DependentItem(
                title="Database Schema and Migration",
                description="Design database schema, create migration scripts, and ensure data integrity"
            ),
            DependentItem(
                title="Integration and Testing",
                description="Integrate components, perform end-to-end testing, and validate against acceptance criteria"
            ),
            DependentItem(
                title="Documentation and Deployment",
                description="Create user documentation, deployment guides, and release notes for production rollout"
            )
        ]
        
        return dependencies


# Global service instance (can be initialized with AI service later)
work_item_transformer_service = WorkItemTransformerService()
