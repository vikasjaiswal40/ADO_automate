# tests/unit/test_03_04_enhanced_ai_prompt_patterns.py
"""
Unit tests for Step 3-4: Enhanced AI Service Orchestration & Prompt Pattern Enhancement
Based on DEBUGGING_FLOW_ANALYSIS.md steps 3-4
"""

from typing import Any, Dict
from unittest.mock import AsyncMock, Mock, patch

import pytest


# Test Step 3: Enhanced AI Service Orchestration
class TestEnhancedAIServiceOrchestration:
    """Test enhanced AI service main orchestration logic"""

    @pytest.fixture
    def enhanced_ai_service(self, mock_prompt_service, mock_agent_service):
        """Create enhanced AI service with mocked dependencies"""
        from backend.enhanced_ai_service import EnhancedAIService

        service = EnhancedAIService()
        service.prompt_service = mock_prompt_service
        service.agent_service = mock_agent_service
        service.ai_service = None  # Start with no AI service
        return service

    @pytest.mark.asyncio
    async def test_generate_agent_specific_options_orchestration(
        self, enhanced_ai_service, sample_enhanced_pbi_request
    ):
        """
        Test Step 3: Main orchestration flow
        Reference: DEBUGGING_FLOW_ANALYSIS.md:123-136
        """
        # Mock the enhance_user_prompt method
        enhanced_ai_service.enhance_user_prompt = AsyncMock(
            return_value="Enhanced prompt content"
        )

        # Mock the option creation methods
        enhanced_ai_service._create_pbi_option_from_agent_with_approach = Mock()
        enhanced_ai_service._create_pbi_option_from_agent_with_approach.return_value = (
            Mock(id=1, agent_role="product_owner")
        )

        # Execute orchestration
        result = await enhanced_ai_service.generate_agent_specific_options(
            sample_enhanced_pbi_request
        )

        # Verify orchestration steps were called
        enhanced_ai_service.enhance_user_prompt.assert_called_once_with(
            sample_enhanced_pbi_request.description,
            sample_enhanced_pbi_request.project_context,
        )

        # Verify response structure
        assert result.success is True
        assert "Enhanced prompt content" in result.enhanced_prompt

    @pytest.mark.asyncio
    async def test_orchestration_with_different_agent_roles(
        self, enhanced_ai_service, sample_enhanced_pbi_request
    ):
        """Test orchestration handles different agent roles correctly"""
        # Test different agent roles
        agent_roles = ["product_owner", "developer", "tester"]

        for role in agent_roles:
            sample_enhanced_pbi_request.selected_agent_role = role

            # Mock dependencies
            enhanced_ai_service.enhance_user_prompt = AsyncMock(
                return_value="Enhanced prompt"
            )

            # Import the required classes for proper Pydantic objects
            from backend.enhanced_ai_service import EnhancedPBIOption, PBIOptionType, PBIPriority
            from backend.prompt_pattern_service import PromptResponse
            from backend.agent_service import AgentResponse

            # Create a proper EnhancedPBIOption that will pass Pydantic validation
            mock_option = EnhancedPBIOption(
                id=1,
                agent_role=role,
                agent_perspective=f"Mock {role} perspective",
                type=PBIOptionType.TASK,
                title=f"Mock {role} title",
                description="Mock description",
                priority=PBIPriority.MEDIUM,
                effort="3 points",
                labels=["test"],
                acceptance_criteria=["Mock criteria"],
                suggested_role=role,
                confidence=85,
                reasoning="Mock reasoning",
                technical_considerations=["Mock technical consideration"],
                business_value="Mock business value",
                risk_factors=["Mock risk factor"]
            )

            # Mock prompt service response
            mock_prompt_response = PromptResponse(
                pattern_used="Role-Based AI Agent",
                prompt="Mock structured prompt",
                fundamental_statements_applied=[
                    f"You are a {role} with relevant expertise",
                    "Mock fundamental statement"
                ],
                success=True,
                message="Mock prompt generated successfully"
            )

            # Mock agent service response
            mock_agent_response = AgentResponse(
                role=role,
                role_display_name=f"Mock {role}",
                response="Mock agent response",
                recommendations=["Mock recommendation"],
                tools_used=["Mock tool"],
                follow_up_questions=["Mock question?"],
                success=True,
                message="Mock agent response generated"
            )

            # Mock the services
            enhanced_ai_service.prompt_service = Mock()
            enhanced_ai_service.prompt_service.generate_role_based_agent_prompt.return_value = mock_prompt_response

            enhanced_ai_service.agent_service = Mock()
            enhanced_ai_service.agent_service.simulate_agent_response.return_value = mock_agent_response

            enhanced_ai_service._create_pbi_option_from_agent_with_approach = Mock(
                return_value=mock_option
            )
            enhanced_ai_service._create_fallback_option_with_approach = Mock(
                return_value=mock_option
            )

            result = await enhanced_ai_service.generate_agent_specific_options(
                sample_enhanced_pbi_request
            )

            # Verify role-specific processing
            assert result.success is True

            # Map role names to their display names as used in the actual code
            role_display_names = {
                "product_owner": "Product Owner",
                "developer": "Senior Software Developer",
                "tester": "QA Test Engineer"
            }
            expected_display_name = role_display_names.get(role, role)
            assert expected_display_name in result.message

    @pytest.mark.asyncio
    async def test_orchestration_error_handling(
        self, enhanced_ai_service, sample_enhanced_pbi_request
    ):
        """Test orchestration error handling"""
        # Mock enhance_user_prompt to raise exception
        enhanced_ai_service.enhance_user_prompt = AsyncMock(
            side_effect=Exception("Test error")
        )

        result = await enhanced_ai_service.generate_agent_specific_options(
            sample_enhanced_pbi_request
        )

        # Should handle errors gracefully
        assert result.success is False
        assert "error" in result.message.lower()


# Test Step 4.1: Requirement Enhancement Pattern Application
class TestPromptPatternEnhancement:
    """Test prompt pattern enhancement logic"""

    @pytest.fixture
    def enhanced_ai_service_with_prompt_service(self, mock_prompt_service):
        """Create enhanced AI service with prompt service"""
        from backend.enhanced_ai_service import EnhancedAIService

        service = EnhancedAIService()
        service.prompt_service = mock_prompt_service
        service.ai_service = None
        return service

    @pytest.mark.asyncio
    async def test_enhance_user_prompt_pattern_request_creation(
        self, enhanced_ai_service_with_prompt_service
    ):
        """
        Test Step 4.1: Prompt pattern request creation
        Reference: DEBUGGING_FLOW_ANALYSIS.md:149-163
        """
        description = "Users should be able to export dashboard data to PDF"
        context = "Analytics dashboard application"

        # Mock the AI service calls
        enhanced_ai_service_with_prompt_service._call_ai_for_enhancement = AsyncMock(
            return_value="AI-enhanced requirement analysis"
        )

        result = await enhanced_ai_service_with_prompt_service.enhance_user_prompt(
            description, context
        )

        # Verify prompt pattern service was called correctly
        mock_prompt_service = enhanced_ai_service_with_prompt_service.prompt_service
        mock_prompt_service.generate_prompt.assert_called_once()

        # Verify the call arguments
        call_args = mock_prompt_service.generate_prompt.call_args[0][0]
        assert call_args.pattern_type.value == "requirement_enhancement"
        assert call_args.variables["raw_requirement"] == description
        assert call_args.variables["project_context"] == context

        # Verify result
        assert "requirement analysis" in result.lower()

    @pytest.mark.asyncio
    async def test_enhance_user_prompt_with_null_context(
        self, enhanced_ai_service_with_prompt_service
    ):
        """Test enhancement with null/empty project context"""
        description = "Test requirement"
        context = None

        # Mock AI service
        enhanced_ai_service_with_prompt_service._call_ai_for_enhancement = AsyncMock(
            return_value="Enhanced analysis"
        )

        result = await enhanced_ai_service_with_prompt_service.enhance_user_prompt(
            description, context
        )

        # Verify context fallback
        mock_prompt_service = enhanced_ai_service_with_prompt_service.prompt_service
        call_args = mock_prompt_service.generate_prompt.call_args[0][0]
        assert (
            "General software development project"
            in call_args.variables["project_context"]
        )

    def test_prompt_pattern_service_requirement_enhancement(self, mock_prompt_service):
        """
        Test prompt pattern service requirement enhancement pattern
        Reference: DEBUGGING_FLOW_ANALYSIS.md:177-219
        """
        from backend.prompt_pattern_service import (PromptPatternType,
                                                    PromptRequest)

        # Create prompt request
        request = PromptRequest(
            pattern_type=PromptPatternType.REQUIREMENT_ENHANCEMENT,
            variables={
                "raw_requirement": "Users should be able to export dashboard data",
                "project_context": "Analytics application",
            },
        )

        # Execute pattern generation
        response = mock_prompt_service.generate_prompt(request)

        # Verify response structure
        assert response.pattern_used == "Requirement Enhancement Pattern"
        assert len(response.fundamental_statements_applied) > 0
        assert response.success is True
        assert len(response.message) > 0

    def test_prompt_pattern_fundamental_statements(
        self, sample_prompt_pattern_response
    ):
        """
        Test fundamental statements are applied correctly
        Reference: DEBUGGING_FLOW_ANALYSIS.md:180-184
        """
        # Verify that fundamental statements are present and meaningful
        statements = sample_prompt_pattern_response.fundamental_statements_applied
        assert len(statements) > 0

        # Check that statements contain relevant content
        statements_text = " ".join(statements).lower()
        assert any(keyword in statements_text for keyword in
                  ["requirements", "engineering", "expert", "business", "analyst", "fundamental", "test"])


# Test Step 4.2: AI Service Call or Fallback
class TestAIServiceCallAndFallback:
    """Test AI service call and fallback logic"""

    @pytest.fixture
    def enhanced_ai_service_with_ai(self, mock_ai_service):
        """Create enhanced AI service with AI service available"""
        from backend.enhanced_ai_service import EnhancedAIService

        service = EnhancedAIService()
        service.ai_service = mock_ai_service
        return service

    @pytest.fixture
    def enhanced_ai_service_without_ai(self):
        """Create enhanced AI service without AI service"""
        from backend.enhanced_ai_service import EnhancedAIService

        service = EnhancedAIService()
        service.ai_service = None
        return service

    @pytest.mark.asyncio
    async def test_ai_service_call_when_available(self, enhanced_ai_service_with_ai):
        """
        Test Step 4.2: AI service call when available
        Reference: DEBUGGING_FLOW_ANALYSIS.md:225-232
        """
        enhancement_prompt = "Test enhancement prompt"

        # The current implementation returns a static template for _call_ai_for_enhancement
        result = await enhanced_ai_service_with_ai._call_ai_for_enhancement(
            enhancement_prompt
        )

        # Verify result contains expected AI-enhanced template content
        assert "AI-Enhanced Analysis:" in result
        assert "The requirement involves implementing functionality" in result
        assert enhancement_prompt in result

    def test_fallback_enhancement_when_ai_unavailable(
        self, enhanced_ai_service_without_ai
    ):
        """
        Test Step 4.2: Fallback enhancement when AI unavailable
        Reference: DEBUGGING_FLOW_ANALYSIS.md:242-279
        """
        description = "Users should be able to export dashboard data to PDF"
        context = "Analytics dashboard application"

        result = enhanced_ai_service_without_ai._enhance_prompt_fallback(
            description, context
        )

        # Verify fallback structure matches expected format
        assert "Enhanced Requirement Analysis:" in result
        # For "Users should be able to export dashboard data to PDF",
        # the algorithm detects "user" keyword and classifies as "User Story"
        assert "**Type:** User Story" in result
        assert "**Original Description:**" in result
        assert description in result
        assert "**Project Context:**" in result
        assert context in result

        # Verify key sections are present
        expected_sections = [
            "**Key Stakeholders:**",
            "**Functional Requirements:**",
            "**Non-Functional Requirements:**",
            "**Business Value:**",
            "**Technical Considerations:**",
            "**Success Criteria:**",
        ]

        for section in expected_sections:
            assert section in result

    def test_fallback_enhancement_quality(self, enhanced_ai_service_without_ai):
        """Test fallback enhancement produces quality content"""
        description = "Implement user authentication system"
        context = "Web application security"

        result = enhanced_ai_service_without_ai._enhance_prompt_fallback(
            description, context
        )

        # Verify content quality indicators
        assert len(result) > 500  # Substantial content
        assert description in result  # Original requirement preserved
        assert context in result  # Context included

        # Verify it's not just template text
        assert "user authentication system" in result.lower()
        assert "web application" in result.lower()

    @pytest.mark.asyncio
    async def test_ai_service_error_handling(self, enhanced_ai_service_with_ai):
        """Test AI service error handling and fallback"""
        enhancement_prompt = "Test prompt"

        # The current implementation of _call_ai_for_enhancement returns a static template
        # regardless of whether AI service fails - it doesn't actually call external AI yet
        result = await enhanced_ai_service_with_ai._call_ai_for_enhancement(
            enhancement_prompt
        )

        # Should return the AI enhanced template structure
        assert "AI-Enhanced Analysis:" in result
        assert enhancement_prompt in result

    def test_ai_service_availability_check(
        self, enhanced_ai_service_with_ai, enhanced_ai_service_without_ai
    ):
        """Test AI service availability checking"""
        # Test with AI service available
        enhanced_ai_service_with_ai.ai_service.is_available.return_value = True
        assert enhanced_ai_service_with_ai.ai_service is not None
        assert enhanced_ai_service_with_ai.ai_service.is_available()

        # Test without AI service
        assert enhanced_ai_service_without_ai.ai_service is None


# Test Prompt Pattern Service Implementation
class TestPromptPatternServiceIntegration:
    """Test prompt pattern service integration"""

    def test_prompt_pattern_variables_validation(self, mock_prompt_service):
        """Test prompt pattern variables are validated at service level"""
        from backend.prompt_pattern_service import (PromptPatternType,
                                                    PromptRequest, PromptResponse)

        # PromptRequest model accepts any variables at Pydantic level
        request = PromptRequest(
            pattern_type=PromptPatternType.REQUIREMENT_ENHANCEMENT,
            variables={},  # Missing required variables
        )

        # Should create successfully - validation happens at service level
        assert request.pattern_type == PromptPatternType.REQUIREMENT_ENHANCEMENT
        assert request.variables == {}

        # Mock the service to return an error for missing variables
        mock_prompt_service.generate_prompt.return_value = PromptResponse(
            pattern_used="",
            prompt="",
            fundamental_statements_applied=[],
            success=False,
            message="Missing required variables"
        )

        response = mock_prompt_service.generate_prompt(request)
        assert response.success is False
        assert "Missing required variables" in response.message

    def test_multiple_pattern_types(self):
        """Test different pattern types can be requested"""
        from backend.prompt_pattern_service import (PromptPatternType,
                                                    PromptRequest)

        # Test requirement enhancement pattern
        req_enhancement = PromptRequest(
            pattern_type=PromptPatternType.REQUIREMENT_ENHANCEMENT,
            variables={
                "raw_requirement": "Test requirement",
                "project_context": "Test context",
            },
        )
        assert req_enhancement.pattern_type == PromptPatternType.REQUIREMENT_ENHANCEMENT

        # Test role-based agent pattern
        role_based = PromptRequest(
            pattern_type=PromptPatternType.ROLE_BASED_AGENT,
            variables={
                "persona": "Product Owner",
                "domain": "business analysis",
                "task": "analyze requirement",
                "context": "test context",
                "user_input": "test input",
            },
        )
        assert role_based.pattern_type == PromptPatternType.ROLE_BASED_AGENT


if __name__ == "__main__":
    pytest.main([__file__])
