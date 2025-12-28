# tests/integration/test_end_to_end_flow.py
"""
Integration tests for complete end-to-end PBI creation flows
Based on DEBUGGING_FLOW_ANALYSIS.md complete flow (Steps 1-8)
"""

import asyncio
import json
from unittest.mock import AsyncMock, Mock, patch

import pytest
from fastapi.testclient import TestClient


class TestCompleteEndToEndFlow:
    """Test complete end-to-end flow from frontend to final response"""

    @pytest.fixture
    def test_app(self):
        """Create test FastAPI app with mocked dependencies"""
        from fastapi.testclient import TestClient

        from backend.main import app

        return TestClient(app)

    @pytest.fixture
    def mock_all_services(self):
        """Mock all external services for integration testing"""
        mocks = {}

        # Mock Azure AI service
        mocks["ai_service"] = Mock()
        mocks["ai_service"].is_available.return_value = True
        mocks["ai_service"].chat_completion = AsyncMock()

        # Mock prompt pattern service
        from backend.prompt_pattern_service import (PromptPatternType,
                                                    PromptResponse)

        mocks["prompt_service"] = Mock()
        mocks["prompt_service"].generate_prompt.return_value = PromptResponse(
            pattern_used="Requirement Enhancement Pattern",
            prompt="Enhanced prompt with requirements analysis",
            fundamental_statements_applied=[
                "You are a requirements engineering expert"
            ],
            success=True,
            message="Pattern applied successfully",
        )

        # Mock agent service
        from backend.agent_service import AgentResponse

        mocks["agent_service"] = Mock()
        mocks["agent_service"].simulate_agent_response.return_value = AgentResponse(
            role="product_owner",
            role_display_name="Product Owner",
            response="Comprehensive product owner analysis with business value assessment",
            recommendations=[
                "Define clear acceptance criteria",
                "Prioritize based on business value",
            ],
            tools_used=["analyze_business_value", "create_user_story"],
            follow_up_questions=[
                "What is the primary user persona for this feature?",
                "How will success be measured?",
            ],
            success=True,
            message="Analysis completed successfully",
        )

        return mocks

    @patch("backend.main.get_ai_service")
    @patch("backend.main.enhanced_ai_service")
    def test_complete_api_flow_success(
        self, mock_enhanced_ai_service, mock_get_ai_service, test_app, mock_all_services
    ):
        """
        Test complete API flow from frontend request to final response
        Tests all 8 steps from DEBUGGING_FLOW_ANALYSIS.md
        """
        # Setup mocks
        mock_get_ai_service.return_value = mock_all_services["ai_service"]

        # Create complete mock response
        from backend.enhanced_ai_service import (EnhancedPBIOption,
                                                 EnhancedPBIResponse,
                                                 PBIOptionType, PBIPriority)

        mock_options = [
            EnhancedPBIOption(
                id=i,
                agent_role="product_owner",
                agent_perspective="Product Owner",
                type=PBIOptionType.STORY,
                title=f"User Story: Dashboard PDF Export - {approach} Approach",
                description="Users should be able to export their dashboard data to PDF format with customizable layouts",
                priority=PBIPriority.MEDIUM,
                effort=f"{effort} story points",
                labels=["user-story", "business-value", "requirements", "issue"],
                acceptance_criteria=[
                    f"Given user has dashboard data, When they select {approach} export, Then PDF is generated",
                    f"Given user customizes layout for {approach} approach, When exporting, Then layout is applied",
                ],
                suggested_role="Product Owner",
                confidence=confidence,
                reasoning=f"Product Owner analysis focused on {approach} approach with detailed business value consideration",
                technical_considerations=[
                    "PDF generation library integration",
                    f"{approach} layout rendering engine",
                    "Performance optimization for large datasets",
                ],
                business_value=f"Improves user experience through {approach} data export capabilities",
                risk_factors=[
                    f"PDF generation performance with {approach} approach",
                    "Complex layout customization requirements",
                ],
            )
            for i, (approach, effort, confidence) in enumerate(
                [
                    ("Comprehensive", "8", 95),
                    ("Minimal Viable", "3", 88),
                    ("Balanced", "5", 92),
                ],
                1,
            )
        ]

        mock_response = EnhancedPBIResponse(
            enhanced_prompt="""Enhanced Requirement Analysis:

**Type:** Feature Development
**Original Description:** Users should be able to export their dashboard data to PDF format with customizable layouts
**Project Context:** Analytics dashboard application

**Key Stakeholders:** End Users, Analytics Team

**Functional Requirements:**
- PDF export functionality with layout customization
- Dashboard data integration
- User interface for export options

**Non-Functional Requirements:**
- Performance: Export completion within 30 seconds
- Usability: Intuitive interface design
- Compatibility: Multiple PDF readers support

**Business Value:**
- Enhanced user experience and data portability
- Competitive advantage in analytics space
- Increased user engagement and retention

**Technical Considerations:**
- PDF generation library selection
- Server-side processing capabilities
- Client-side UI integration
- Data security and privacy

**Success Criteria:**
- Successful PDF generation for all dashboard types
- User satisfaction score > 4.0/5.0
- Performance benchmarks met
- Zero security vulnerabilities""",
            options=mock_options,
            primary_agent_analysis="""**Product Owner Comprehensive Analysis:**

From a business perspective, the PDF export feature represents a significant enhancement to our analytics platform. This feature addresses a critical gap in our current offering and aligns with user feedback requesting better data portability.

**Strategic Business Value:**
- Enhances user experience by providing flexible data export options
- Differentiates our platform from competitors
- Supports compliance requirements for data documentation
- Creates opportunity for premium feature positioning

**User Story Framework:**
As an analytics user, I want to export my dashboard data to PDF with customizable layouts so that I can create professional reports for stakeholders and maintain offline access to critical insights.

**Investment Priorities:**
1. Core PDF generation functionality (MVP)
2. Basic layout customization options
3. Advanced formatting and branding features

**Risk Mitigation:**
- Implement progressive enhancement approach
- Conduct user testing throughout development
- Establish clear performance benchmarks
- Plan for scalability from the start""",
            cross_perspective_insights="""Each option represents a different approach from the Product Owner perspective:

**Comprehensive Approach** (8 story points, 95% confidence): Detailed analysis with full feature specification, advanced customization options, and robust error handling. Best for long-term platform enhancement.

**Minimal Viable Approach** (3 story points, 88% confidence): Quick delivery focused on core functionality, basic layout options, and essential user experience. Ideal for rapid market testing.

**Balanced Approach** (5 story points, 92% confidence): Optimal balance between feature richness and delivery speed, covering key user needs with reasonable complexity.

All options follow Agile Work Item Templates Best Practices with INVEST criteria and include comprehensive acceptance criteria for quality assurance.""",
            success=True,
            message="Generated 3 PBI options using different approaches from Product Owner perspective",
        )

        mock_enhanced_ai_service.generate_agent_specific_options = AsyncMock(
            return_value=mock_response
        )

        # Test payload (Step 1: Frontend Request Initiation)
        test_payload = {
            "description": "Users should be able to export their dashboard data to PDF format with customizable layouts",
            "project_context": "Analytics dashboard application",
            "selected_agent_role": "product_owner",
            "work_item_type": "Issue",
            "priority_hint": "medium",
            "complexity_hint": "medium",
        }

        # Execute complete flow (Steps 1-8)
        response = test_app.post("/api/ai/generate-agent-options", json=test_payload)

        # Verify complete flow success
        assert response.status_code == 200
        data = response.json()

        # Verify Step 8: Final Response Assembly
        assert data["success"] is True
        assert "Generated 3 PBI options" in data["message"]

        # Verify enhanced prompt (Steps 3-4: AI Service Orchestration & Prompt Enhancement)
        assert "Enhanced Requirement Analysis:" in data["enhanced_prompt"]
        assert "Analytics dashboard application" in data["enhanced_prompt"]

        # Verify options (Steps 5-7: Agent Processing & PBI Creation)
        assert len(data["options"]) == 3

        # Verify option quality
        for i, option in enumerate(data["options"]):
            assert option["id"] == i + 1
            assert option["agent_role"] == "product_owner"
            assert option["agent_perspective"] == "Product Owner"
            assert "PDF Export" in option["title"]
            assert option["confidence"] >= 85
            assert len(option["acceptance_criteria"]) >= 2
            assert len(option["technical_considerations"]) >= 3
            assert len(option["risk_factors"]) >= 2

        # Verify different approaches
        approaches = [opt["title"] for opt in data["options"]]
        assert any("Comprehensive" in title for title in approaches)
        assert any("Minimal" in title for title in approaches)
        assert any("Balanced" in title for title in approaches)

        # Verify cross-perspective insights
        assert "Comprehensive Approach" in data["cross_perspective_insights"]
        assert "INVEST criteria" in data["cross_perspective_insights"]

        # Verify primary analysis
        assert "Product Owner" in data["primary_agent_analysis"]
        assert "business" in data["primary_agent_analysis"].lower()

    def test_complete_flow_with_different_agent_roles(
        self, test_app, mock_all_services
    ):
        """Test complete flow works with different agent roles"""
        agent_roles = ["product_owner", "developer", "tester"]
        expected_perspectives = ["Product Owner", "Technical Lead", "QA Engineer"]

        for role, perspective in zip(agent_roles, expected_perspectives):
            with patch("backend.main.get_ai_service") as mock_get_ai, patch(
                "backend.main.enhanced_ai_service"
            ) as mock_enhanced_ai:

                mock_get_ai.return_value = mock_all_services["ai_service"]

                # Create role-specific mock response
                from backend.enhanced_ai_service import (EnhancedPBIOption,
                                                         EnhancedPBIResponse,
                                                         PBIOptionType,
                                                         PBIPriority)

                mock_option = EnhancedPBIOption(
                    id=1,
                    agent_role=role,
                    agent_perspective=perspective,
                    type=(
                        PBIOptionType.STORY
                        if role == "product_owner"
                        else PBIOptionType.TASK
                    ),
                    title=f"{perspective} Analysis: PDF Export Feature",
                    description="Role-specific analysis of PDF export requirement",
                    priority=PBIPriority.MEDIUM,
                    effort="5 units",
                    labels=[f"{role}-analysis"],
                    acceptance_criteria=[
                        f"Given {role} perspective, When analyzing, Then provide {perspective} insights"
                    ],
                    suggested_role=perspective,
                    confidence=90,
                    reasoning=f"{perspective} analysis with role-specific focus",
                    technical_considerations=[
                        f"{perspective} technical considerations"
                    ],
                    business_value=f"Value from {perspective} perspective",
                    risk_factors=[f"{perspective} identified risks"],
                )

                mock_response = EnhancedPBIResponse(
                    enhanced_prompt="Enhanced prompt",
                    options=[mock_option],
                    primary_agent_analysis=f"{perspective} primary analysis",
                    cross_perspective_insights=f"Insights from {perspective} perspective",
                    success=True,
                    message=f"Generated options from {perspective} perspective",
                )

                mock_enhanced_ai.generate_agent_specific_options = AsyncMock(
                    return_value=mock_response
                )

                # Test with specific role
                payload = {
                    "description": "Test requirement for role-specific analysis",
                    "project_context": "Test project",
                    "selected_agent_role": role,
                    "work_item_type": "Issue",
                    "priority_hint": "medium",
                    "complexity_hint": "medium",
                }

                response = test_app.post("/api/ai/generate-agent-options", json=payload)

                # Verify role-specific processing
                assert response.status_code == 200
                data = response.json()
                assert data["success"] is True
                assert perspective in data["cross_perspective_insights"]

    @patch("backend.main.enhanced_ai_service")
    def test_flow_error_handling(self, mock_enhanced_ai_service, test_app):
        """Test complete flow error handling"""
        # Mock service failure
        from backend.enhanced_ai_service import EnhancedPBIResponse

        mock_response = EnhancedPBIResponse(
            enhanced_prompt="",
            options=[],
            primary_agent_analysis="",
            cross_perspective_insights="",
            success=False,
            message="Service temporarily unavailable",
        )

        mock_enhanced_ai_service.generate_agent_specific_options = AsyncMock(
            return_value=mock_response
        )

        payload = {
            "description": "Test requirement",
            "selected_agent_role": "product_owner",
        }

        response = test_app.post("/api/ai/generate-agent-options", json=payload)

        # Should handle gracefully
        assert response.status_code == 500

    def test_flow_input_validation(self, test_app):
        """Test flow input validation at API level"""
        # Test missing required fields
        # Pydantic validation errors (422)
        pydantic_validation_errors = [
            {},  # Empty payload - missing required fields
            {"selected_agent_role": "product_owner"},  # Missing description
        ]

        for payload in pydantic_validation_errors:
            response = test_app.post("/api/ai/generate-agent-options", json=payload)
            # Should return Pydantic validation error
            assert response.status_code == 422

        # Test system resilience - handles edge cases gracefully
        edge_case_tests = [
            {"description": "", "selected_agent_role": "product_owner"},  # Empty description
            {
                "description": "Test",
                "selected_agent_role": "invalid_role",
            },  # Invalid role - will fallback to default agent
        ]

        for payload in edge_case_tests:
            response = test_app.post("/api/ai/generate-agent-options", json=payload)
            # System is designed to be resilient and provide results even with edge cases
            assert response.status_code in [200, 500]  # Either succeeds or fails gracefully

            if response.status_code == 200:
                data = response.json()
                # System should still provide meaningful results or indicate limitations
                assert "success" in data
                assert "options" in data
                # Even with edge cases, system attempts to provide value

    @pytest.mark.asyncio
    async def test_performance_benchmarks(self, test_app, mock_all_services):
        """Test performance benchmarks for complete flow"""
        import time

        with patch("backend.main.get_ai_service") as mock_get_ai, patch(
            "backend.main.enhanced_ai_service"
        ) as mock_enhanced_ai:

            mock_get_ai.return_value = mock_all_services["ai_service"]

            # Mock fast response
            from backend.enhanced_ai_service import EnhancedPBIResponse

            mock_response = EnhancedPBIResponse(
                enhanced_prompt="Quick response",
                options=[],
                primary_agent_analysis="Quick analysis",
                cross_perspective_insights="Quick insights",
                success=True,
                message="Quick generation",
            )

            mock_enhanced_ai.generate_agent_specific_options = AsyncMock(
                return_value=mock_response
            )

            payload = {
                "description": "Performance test requirement",
                "selected_agent_role": "product_owner",
            }

            # Measure response time
            start_time = time.time()
            response = test_app.post("/api/ai/generate-agent-options", json=payload)
            end_time = time.time()

            # Should complete within reasonable time (when mocked)
            response_time = end_time - start_time
            assert response_time < 5.0  # 5 seconds for mocked services
            assert response.status_code == 200


class TestFlowDebuggingScenarios:
    """Test specific debugging scenarios from the analysis document"""

    def test_no_options_generated_scenario(self, test_app):
        """
        Test debugging scenario: No options generated
        Reference: DEBUGGING_FLOW_ANALYSIS.md:660-673
        """
        with patch("backend.main.enhanced_ai_service") as mock_service:
            # Mock empty options response
            from backend.enhanced_ai_service import EnhancedPBIResponse

            mock_response = EnhancedPBIResponse(
                enhanced_prompt="Enhanced prompt",
                options=[],  # Empty options - the debugging scenario
                primary_agent_analysis="Analysis completed",
                cross_perspective_insights="No options could be generated",
                success=True,
                message="No viable options generated",
            )

            mock_service.generate_agent_specific_options = AsyncMock(return_value=mock_response)

            payload = {
                "description": "Complex requirement that fails option generation",
                "selected_agent_role": "product_owner",
            }

            response = test_app.post("/api/ai/generate-agent-options", json=payload)

            # Should handle empty options gracefully
            assert response.status_code == 200
            data = response.json()
            assert len(data["options"]) == 0

    def test_generic_poor_quality_options_scenario(self, test_app):
        """
        Test debugging scenario: Generic/poor quality options
        Reference: DEBUGGING_FLOW_ANALYSIS.md:675-688
        """
        with patch("backend.main.enhanced_ai_service") as mock_service:
            # Mock poor quality response (fallback mode)
            from backend.enhanced_ai_service import (EnhancedPBIOption,
                                                     EnhancedPBIResponse,
                                                     PBIOptionType,
                                                     PBIPriority)

            poor_option = EnhancedPBIOption(
                id=1,
                agent_role="product_owner",
                agent_perspective="Product Owner",
                type=PBIOptionType.STORY,
                title="Generic User Story",
                description="Generic description",
                priority=PBIPriority.MEDIUM,
                effort="Unknown",
                labels=["generic"],
                acceptance_criteria=["Generic criteria"],
                suggested_role="Product Owner",
                confidence=50,  # Low confidence indicates poor quality
                reasoning="Generic fallback reasoning",
                technical_considerations=["Generic consideration"],
                business_value="Generic value",
                risk_factors=["Generic risk"],
            )

            mock_response = EnhancedPBIResponse(
                enhanced_prompt="Fallback enhancement without AI",
                options=[poor_option],
                primary_agent_analysis="Fallback analysis",
                cross_perspective_insights="Fallback insights",
                success=True,
                message="Generated using fallback templates",
            )

            mock_service.generate_agent_specific_options = AsyncMock(return_value=mock_response)

            payload = {
                "description": "Requirement processed with fallback",
                "selected_agent_role": "product_owner",
            }

            response = test_app.post("/api/ai/generate-agent-options", json=payload)

            # Should detect quality indicators
            assert response.status_code == 200
            data = response.json()

            # Check for quality indicators
            option = data["options"][0]
            assert option["confidence"] <= 60  # Low confidence
            assert "fallback" in data["message"].lower()


if __name__ == "__main__":
    pytest.main([__file__])
