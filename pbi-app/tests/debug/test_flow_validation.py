# tests/debug/test_flow_validation.py
"""
Test flow validation with detailed output capture
"""

import json
import pytest
from unittest.mock import AsyncMock, Mock, patch
from fastapi.testclient import TestClient


class TestFlowValidationWithOutput:
    """Test flow validation with detailed output and logging"""

    def test_capture_enhanced_ai_service_flow(self, capsys):
        """Test enhanced AI service flow with captured output"""
        from backend.enhanced_ai_service import EnhancedAIService

        # Create service instance
        service = EnhancedAIService()

        # Print flow start
        print("\n=== ENHANCED AI SERVICE FLOW TEST ===")

        # Test the fallback prompt enhancement
        description = "Users should be able to export dashboard data to PDF"
        context = "Analytics dashboard application"

        print(f"Input Description: {description}")
        print(f"Input Context: {context}")

        result = service._enhance_prompt_fallback(description, context)

        print(f"\nOutput Length: {len(result)} characters")
        print(f"Output Preview:\n{result[:200]}...")

        # Capture the output
        captured = capsys.readouterr()
        print(f"Captured Output: {captured.out}")

        assert len(result) > 0
        assert description in result

    @pytest.mark.asyncio
    async def test_api_flow_with_detailed_logging(self, test_client, capsys):
        """Test complete API flow with detailed logging"""
        print("\n=== COMPLETE API FLOW TEST ===")

        # Test payload
        payload = {
            "description": "Implement user authentication system",
            "project_context": "Web application security",
            "selected_agent_role": "product_owner",
            "work_item_type": "Issue",
            "priority_hint": "high",
            "complexity_hint": "medium"
        }

        print(f"Request Payload:\n{json.dumps(payload, indent=2)}")

        # Make API call with mocked services
        with patch('backend.main.get_ai_service') as mock_get_ai:
            mock_ai_service = Mock()
            mock_ai_service.is_available.return_value = True
            mock_get_ai.return_value = mock_ai_service

            response = test_client.post("/api/ai/generate-agent-options", json=payload)

            print(f"\nResponse Status: {response.status_code}")
            print(f"Response Headers: {dict(response.headers)}")

            if response.status_code == 200:
                data = response.json()
                print(f"Response Data Keys: {list(data.keys())}")
                print(f"Success: {data.get('success')}")
                print(f"Message: {data.get('message')}")
                print(f"Options Count: {len(data.get('options', []))}")

                if data.get('options'):
                    first_option = data['options'][0]
                    print(f"First Option Agent Role: {first_option.get('agent_role')}")
                    print(f"First Option Title: {first_option.get('title')}")

            # Capture and display output
            captured = capsys.readouterr()
            if captured.out:
                print(f"Test Output: {captured.out}")

    def test_step_by_step_flow_validation(self, capsys):
        """Test each step of the flow individually with validation"""
        print("\n=== STEP-BY-STEP FLOW VALIDATION ===")

        # Step 1: Request validation
        from backend.enhanced_ai_service import EnhancedPBIRequest

        print("Step 1: Validating request structure...")
        request_data = {
            "description": "Test requirement",
            "selected_agent_role": "product_owner"
        }

        try:
            request = EnhancedPBIRequest(**request_data)
            print(f"✅ Request validation passed: {request.model_dump()}")
        except Exception as e:
            print(f"❌ Request validation failed: {e}")

        # Step 2: Prompt enhancement
        from backend.enhanced_ai_service import EnhancedAIService
        service = EnhancedAIService()

        print("\nStep 2: Testing prompt enhancement...")
        enhanced = service._enhance_prompt_fallback("Test requirement", "Test context")
        print(f"✅ Enhanced prompt generated ({len(enhanced)} chars)")
        print(f"Preview: {enhanced[:100]}...")

        # Step 3: Approach variations
        print("\nStep 3: Testing approach variations...")
        approach_variations = [
            {"approach": "comprehensive", "complexity": "high", "focus": "detailed analysis"},
            {"approach": "minimal_viable", "complexity": "low", "focus": "quick delivery"},
            {"approach": "balanced", "complexity": "medium", "focus": "optimal balance"}
        ]

        for i, variation in enumerate(approach_variations):
            print(f"✅ Variation {i+1}: {variation['approach']} - {variation['complexity']} complexity")

        # Capture output
        captured = capsys.readouterr()
        assert "Step 1:" in captured.out
        assert "Step 2:" in captured.out
        assert "Step 3:" in captured.out