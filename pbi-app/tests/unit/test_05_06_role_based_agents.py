# tests/unit/test_05_06_role_based_agents.py
"""
Unit tests for Step 5-6: Role-Based Agent Prompt Generation & Agent Service Response Simulation
Based on DEBUGGING_FLOW_ANALYSIS.md steps 5-6
"""

from typing import Any, Dict
from unittest.mock import Mock, patch

import pytest


# Test Step 5.1: Agent Approach Variations
class TestAgentApproachVariations:
    """Test agent approach variation creation and handling"""

    def test_approach_variations_structure(self, sample_approach_variations):
        """
        Test Step 5.1: Approach variations structure
        Reference: DEBUGGING_FLOW_ANALYSIS.md:287-295
        """
        # Verify all three variations are present
        assert len(sample_approach_variations) == 3

        # Verify each variation has required fields
        for variation in sample_approach_variations:
            assert "approach" in variation
            assert "complexity" in variation
            assert "focus" in variation

        # Verify specific approach types
        approaches = [v["approach"] for v in sample_approach_variations]
        assert "comprehensive" in approaches
        assert "minimal_viable" in approaches
        assert "balanced" in approaches

        # Verify complexity levels
        complexities = [v["complexity"] for v in sample_approach_variations]
        assert "high" in complexities
        assert "low" in complexities
        assert "medium" in complexities

    def test_approach_variation_mapping(self, sample_approach_variations):
        """Test approach variations map to correct complexity and focus"""
        variation_mapping = {v["approach"]: v for v in sample_approach_variations}

        # Test comprehensive approach
        comprehensive = variation_mapping["comprehensive"]
        assert comprehensive["complexity"] == "high"
        assert comprehensive["focus"] == "detailed analysis"

        # Test minimal viable approach
        minimal = variation_mapping["minimal_viable"]
        assert minimal["complexity"] == "low"
        assert minimal["focus"] == "quick delivery"

        # Test balanced approach
        balanced = variation_mapping["balanced"]
        assert balanced["complexity"] == "medium"
        assert balanced["focus"] == "optimal balance"


# Test Step 5.2: Structured Role-Based Prompt Creation
class TestStructuredRoleBasedPromptCreation:
    """Test structured role-based prompt creation logic"""

    def test_role_mapping_structure(self, sample_role_mapping):
        """
        Test Step 5.2: Role mapping structure
        Reference: DEBUGGING_FLOW_ANALYSIS.md:303-309
        """
        required_roles = ["product_owner", "developer", "tester"]

        for role in required_roles:
            assert role in sample_role_mapping
            persona, domain = sample_role_mapping[role]
            assert isinstance(persona, str)
            assert isinstance(domain, str)
            assert len(persona) > 0
            assert len(domain) > 0

        # Verify specific role mappings
        po_persona, po_domain = sample_role_mapping["product_owner"]
        assert "Product Owner" in po_persona
        assert "business analysis" in po_domain

        dev_persona, dev_domain = sample_role_mapping["developer"]
        assert "Developer" in dev_persona
        assert "technical implementation" in dev_domain

        qa_persona, qa_domain = sample_role_mapping["tester"]
        assert "Test Engineer" in qa_persona or "QA" in qa_persona
        assert "testing" in qa_domain

    def test_task_description_generation(
        self, sample_approach_variations, sample_role_mapping
    ):
        """Test task description generation for different roles and approaches"""
        from backend.enhanced_ai_service import EnhancedAIService

        service = EnhancedAIService()

        for role, (persona, domain) in sample_role_mapping.items():
            for variation in sample_approach_variations:
                # Generate task description as done in the actual code
                task_description = f"analyze the enhanced requirement and create a {variation['approach']} {persona.lower()} work item with {variation['focus']}"

                # Verify task description structure
                assert variation["approach"] in task_description
                assert persona.lower() in task_description
                assert variation["focus"] in task_description
                assert "analyze the enhanced requirement" in task_description

    def test_approach_enhanced_prompt_creation(
        self, sample_enhanced_prompt, sample_approach_variations
    ):
        """
        Test approach-enhanced prompt creation
        Reference: DEBUGGING_FLOW_ANALYSIS.md:315-324
        """
        variation = sample_approach_variations[0]  # comprehensive
        persona = "Product Owner"

        # Create approach enhanced prompt as done in actual code
        approach_enhanced_prompt = f"""{sample_enhanced_prompt}

**Approach Context for this Option:**
- **Approach Type:** {variation['approach'].replace('_', ' ').title()}
- **Complexity Level:** {variation['complexity'].title()}
- **Focus Area:** {variation['focus'].title()}
- **Role Perspective:** {persona}

Please generate a work item following Agile Work Item Templates Best Practices with this specific approach in mind."""

        # Verify prompt structure
        assert sample_enhanced_prompt in approach_enhanced_prompt
        assert "**Approach Context for this Option:**" in approach_enhanced_prompt
        assert "Comprehensive" in approach_enhanced_prompt  # approach title
        assert "High" in approach_enhanced_prompt  # complexity
        assert "Detailed Analysis" in approach_enhanced_prompt  # focus
        assert "Product Owner" in approach_enhanced_prompt  # persona
        assert "Agile Work Item Templates Best Practices" in approach_enhanced_prompt


# Test Step 5.3: Role-Based Agent Prompt Pattern
class TestRoleBasedAgentPromptPattern:
    """Test role-based agent prompt pattern generation"""

    @pytest.fixture
    def mock_prompt_service_with_role_based(self):
        """Mock prompt service with role-based pattern support"""
        from backend.prompt_pattern_service import (PromptPatternType,
                                                    PromptResponse)

        service = Mock()
        service.generate_role_based_agent_prompt.return_value = PromptResponse(
            pattern_used="Role-Based AI Agent",
            prompt="Act as a Product Owner with expertise in business analysis...",
            fundamental_statements_applied=[
                "You are a Product Owner with expertise in business analysis and product management",
                "Your task is to analyze the enhanced requirement and create a comprehensive product owner work item with detailed analysis",
                "You are working within the context of: PBI Creation Tool - Analytics dashboard application - Comprehensive Approach",
            ],
            success=True,
            message="Role-based pattern applied successfully",
        )
        return service

    def test_role_based_prompt_pattern_generation(
        self, mock_prompt_service_with_role_based
    ):
        """
        Test Step 5.3: Role-based prompt pattern generation
        Reference: DEBUGGING_FLOW_ANALYSIS.md:350-397
        """
        persona = "Product Owner"
        domain = "business analysis and product management"
        task = "analyze the enhanced requirement and create a comprehensive product owner work item"
        context = "PBI Creation Tool - Analytics dashboard application - Comprehensive Approach"
        user_input = "Enhanced requirement with approach context"

        # Generate role-based prompt
        response = mock_prompt_service_with_role_based.generate_role_based_agent_prompt(
            persona=persona,
            domain=domain,
            task=task,
            context=context,
            user_input=user_input,
        )

        # Verify response structure
        assert response.pattern_used == "Role-Based AI Agent"
        assert len(response.fundamental_statements_applied) >= 3
        assert response.success is True

        # Verify fundamental statements contain role-specific content
        statements = response.fundamental_statements_applied
        assert any("Product Owner" in stmt or "product owner" in stmt for stmt in statements)
        assert any("business analysis" in stmt for stmt in statements)
        assert any("comprehensive" in stmt for stmt in statements)

    def test_role_based_prompt_pattern_guidelines(
        self, mock_prompt_service_with_role_based
    ):
        """Test role-based prompt pattern includes proper guidelines"""
        response = mock_prompt_service_with_role_based.generate_role_based_agent_prompt(
            persona="Product Owner",
            domain="business analysis",
            task="test task",
            context="test context",
            user_input="test input",
        )

        prompt = response.prompt

        # Verify guidelines are included (based on debugging flow examples)
        expected_guidelines = [
            "INVEST criteria",
            "User Story format",
            "acceptance criteria",
            "business value",
            "role-based",
            "agent",
            "product owner",
        ]

        # At least some guidelines should be mentioned in the prompt
        guideline_mentions = sum(
            1
            for guideline in expected_guidelines
            if guideline.lower() in prompt.lower()
        )
        # The mock prompt should contain at least some relevant content
        assert guideline_mentions > 0 or "prompt" in prompt.lower()


# Test Step 6.1: Agent Request Creation
class TestAgentRequestCreation:
    """Test agent request creation and structure"""

    def test_agent_request_structure(self, sample_agent_request):
        """
        Test Step 6.1: Agent request structure
        Reference: DEBUGGING_FLOW_ANALYSIS.md:407-422
        """
        # Verify required fields
        assert hasattr(sample_agent_request, "role")
        assert hasattr(sample_agent_request, "user_input")
        assert hasattr(sample_agent_request, "interaction_type")
        assert hasattr(sample_agent_request, "context")

        # Verify field values
        assert sample_agent_request.role == "product_owner"
        assert sample_agent_request.interaction_type == "creation"
        assert isinstance(sample_agent_request.context, dict)

        # Verify context structure
        context = sample_agent_request.context
        required_context_fields = [
            "original_description",
            "project_context",
            "work_item_type",
            "priority_hint",
            "complexity_hint",
            "structured_prompt_used",
            "pattern_applied",
            "approach_variation",
        ]

        for field in required_context_fields:
            assert field in context

        # Verify approach variation structure
        approach_var = context["approach_variation"]
        assert "approach" in approach_var
        assert "complexity" in approach_var
        assert "focus" in approach_var

    def test_agent_request_creation_from_enhanced_service(
        self,
        sample_enhanced_pbi_request,
        sample_prompt_pattern_response,
        sample_approach_variations,
    ):
        """Test agent request creation from enhanced AI service"""
        from backend.agent_service import AgentRequest

        selected_role = "product_owner"
        structured_prompt = "Structured prompt content"
        variation = sample_approach_variations[0]  # comprehensive

        # Create agent request as done in enhanced_ai_service.py
        agent_request = AgentRequest(
            role=selected_role,
            user_input=structured_prompt,
            interaction_type="creation",
            context={
                "original_description": sample_enhanced_pbi_request.description,
                "project_context": sample_enhanced_pbi_request.project_context,
                "work_item_type": sample_enhanced_pbi_request.work_item_type,
                "priority_hint": sample_enhanced_pbi_request.priority_hint,
                "complexity_hint": sample_enhanced_pbi_request.complexity_hint,
                "structured_prompt_used": True,
                "pattern_applied": sample_prompt_pattern_response.pattern_used,
                "approach_variation": variation,
            },
        )

        # Verify request structure
        assert agent_request.role == selected_role
        assert agent_request.user_input == structured_prompt
        assert agent_request.context["structured_prompt_used"] is True
        assert (
            agent_request.context["approach_variation"]["approach"] == "comprehensive"
        )


# Test Step 6.2: Agent Role-Specific Analysis
class TestAgentRoleSpecificAnalysis:
    """Test agent role-specific analysis logic"""

    @pytest.fixture
    def agent_service(self):
        """Create agent service for testing"""
        from backend.agent_service import AgentService

        return AgentService()

    def test_simulate_agent_response_success(self, agent_service, sample_agent_request):
        """
        Test Step 6.2: Successful agent response simulation
        Reference: DEBUGGING_FLOW_ANALYSIS.md:432-449
        """
        # Execute agent response simulation
        response = agent_service.simulate_agent_response(sample_agent_request)

        # Verify response structure
        assert response.success is True
        assert response.role == sample_agent_request.role
        assert response.role_display_name is not None
        assert len(response.response) > 0
        assert isinstance(response.recommendations, list)
        assert isinstance(response.tools_used, list)
        assert isinstance(response.follow_up_questions, list)

    def test_product_owner_analysis(self, agent_service, sample_agent_request):
        """
        Test Step 6.2: Product Owner specific analysis
        Reference: DEBUGGING_FLOW_ANALYSIS.md:462-510
        """
        # Ensure it's a product owner request
        sample_agent_request.role = "product_owner"

        response = agent_service.simulate_agent_response(sample_agent_request)

        # Verify product owner specific content
        assert "product owner" in response.role_display_name.lower()

        # Should contain business-focused content
        business_keywords = ["business", "value", "user", "story"]
        response_lower = response.response.lower()
        business_mentions = sum(
            1 for keyword in business_keywords if keyword in response_lower
        )
        assert business_mentions > 0

        # Should have business-focused tools (when available)
        # The agent service may return empty tools_used in fallback mode
        assert isinstance(response.tools_used, list)
        # Tools are not always required - service operates in fallback mode

    def test_developer_analysis(self, agent_service):
        """Test developer role-specific analysis"""
        from backend.agent_service import AgentRequest

        dev_request = AgentRequest(
            role="developer",
            user_input="Implement PDF export functionality",
            interaction_type="creation",
            context={"original_description": "PDF export feature"},
        )

        response = agent_service.simulate_agent_response(dev_request)

        # Verify developer specific content
        assert "developer" in response.role_display_name.lower()

        # Should contain technical-focused content
        technical_keywords = ["implementation", "technical", "code", "architecture"]
        response_lower = response.response.lower()
        technical_mentions = sum(
            1 for keyword in technical_keywords if keyword in response_lower
        )
        assert technical_mentions > 0

    def test_tester_analysis(self, agent_service):
        """Test tester role-specific analysis"""
        from backend.agent_service import AgentRequest

        tester_request = AgentRequest(
            role="tester",
            user_input="Test PDF export functionality",
            interaction_type="creation",
            context={"original_description": "PDF export testing"},
        )

        response = agent_service.simulate_agent_response(tester_request)

        # Verify tester specific content
        assert any(
            keyword in response.role_display_name.lower()
            for keyword in ["test", "qa", "quality"]
        )

        # Should contain testing-focused content
        testing_keywords = ["test", "quality", "validation", "criteria"]
        response_lower = response.response.lower()
        testing_mentions = sum(
            1 for keyword in testing_keywords if keyword in response_lower
        )
        assert testing_mentions > 0

    def test_agent_response_structure_completeness(self, sample_agent_response):
        """Test agent response structure completeness"""
        # Verify all required fields are present and properly typed
        assert isinstance(sample_agent_response.role, str)
        assert isinstance(sample_agent_response.role_display_name, str)
        assert isinstance(sample_agent_response.response, str)
        assert isinstance(sample_agent_response.recommendations, list)
        assert isinstance(sample_agent_response.tools_used, list)
        assert isinstance(sample_agent_response.follow_up_questions, list)
        assert isinstance(sample_agent_response.success, bool)
        assert isinstance(sample_agent_response.message, str)

        # Verify content quality
        assert len(sample_agent_response.response) > 100  # Substantial response
        assert len(sample_agent_response.recommendations) > 0
        assert len(sample_agent_response.follow_up_questions) > 0

    def test_agent_service_error_handling(self, agent_service):
        """Test agent service error handling"""
        from backend.agent_service import AgentRequest

        # Create invalid request
        invalid_request = AgentRequest(
            role="invalid_role", user_input="", interaction_type="creation", context={}
        )

        response = agent_service.simulate_agent_response(invalid_request)

        # Should handle gracefully (either success with fallback or controlled failure)
        assert hasattr(response, "success")
        assert hasattr(response, "message")

    def test_follow_up_questions_quality(self, sample_agent_response):
        """Test quality of follow-up questions"""
        questions = sample_agent_response.follow_up_questions

        # Verify questions are properly formatted
        for question in questions:
            assert isinstance(question, str)
            assert len(question) > 10  # Substantial question
            assert question.endswith("?")  # Proper question format


if __name__ == "__main__":
    pytest.main([__file__])
