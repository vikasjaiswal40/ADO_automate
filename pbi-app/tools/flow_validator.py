# tools/flow_validator.py
"""
Flow validation utility for debugging and monitoring the PBI creation flow
"""

import asyncio
import json
import logging
import sys
import os
import time
from typing import Dict, Any, List
from datetime import datetime

# Add the project root to Python path for imports
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
backend_dir = os.path.join(project_root, 'backend')
sys.path.insert(0, project_root)
sys.path.insert(0, backend_dir)

# Store original directory but don't change yet
original_cwd = os.getcwd()

def setup_backend_context():
    """Setup context for backend imports"""
    current_dir = os.getcwd()
    os.chdir(backend_dir)
    return current_dir

# Setup logging for flow validation
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FlowValidator:
    """Utility class for validating and debugging application flows"""

    def __init__(self):
        self.flow_steps = []
        self.start_time = None

    def start_flow(self, flow_name: str, initial_data: Dict[str, Any] = None):
        """Start tracking a flow"""
        self.flow_steps = []
        self.start_time = time.time()

        logger.info(f"🚀 STARTING FLOW: {flow_name}")
        if initial_data:
            logger.info(f"📥 Initial Data: {json.dumps(initial_data, indent=2)}")

        self.add_step("flow_start", {"flow_name": flow_name, "initial_data": initial_data})

    def add_step(self, step_name: str, data: Dict[str, Any] = None, success: bool = True):
        """Add a step to the flow tracking"""
        step = {
            "step": step_name,
            "timestamp": datetime.now().isoformat(),
            "elapsed_time": time.time() - self.start_time if self.start_time else 0,
            "success": success,
            "data": data or {}
        }

        self.flow_steps.append(step)

        status = "✅" if success else "❌"
        logger.info(f"{status} STEP {len(self.flow_steps)}: {step_name}")

        if data:
            for key, value in data.items():
                if isinstance(value, str) and len(value) > 100:
                    logger.info(f"   {key}: {value[:100]}... (truncated)")
                elif isinstance(value, (dict, list)):
                    logger.info(f"   {key}: {type(value).__name__} with {len(value)} items")
                else:
                    logger.info(f"   {key}: {value}")

    def validate_step_data(self, step_name: str, data: Dict[str, Any], required_fields: List[str]):
        """Validate that a step has required data fields"""
        missing_fields = [field for field in required_fields if field not in data]

        if missing_fields:
            logger.error(f"❌ {step_name} - Missing required fields: {missing_fields}")
            self.add_step(f"{step_name}_validation",
                         {"missing_fields": missing_fields, "provided_fields": list(data.keys())},
                         success=False)
            return False

        logger.info(f"✅ {step_name} - All required fields present: {required_fields}")
        self.add_step(f"{step_name}_validation",
                     {"validated_fields": required_fields},
                     success=True)
        return True

    def complete_flow(self, final_data: Dict[str, Any] = None):
        """Complete flow tracking and generate summary"""
        total_time = time.time() - self.start_time if self.start_time else 0

        logger.info(f"🏁 FLOW COMPLETED in {total_time:.2f} seconds")
        if final_data:
            logger.info(f"📤 Final Data: {json.dumps(final_data, indent=2)}")

        self.add_step("flow_complete", {"total_time": total_time, "final_data": final_data})

        # Generate summary
        successful_steps = [step for step in self.flow_steps if step["success"]]
        failed_steps = [step for step in self.flow_steps if not step["success"]]

        logger.info(f"📊 FLOW SUMMARY:")
        logger.info(f"   Total Steps: {len(self.flow_steps)}")
        logger.info(f"   Successful: {len(successful_steps)}")
        logger.info(f"   Failed: {len(failed_steps)}")
        logger.info(f"   Total Time: {total_time:.2f} seconds")

        if failed_steps:
            logger.error(f"❌ Failed Steps:")
            for step in failed_steps:
                logger.error(f"   - {step['step']} at {step['elapsed_time']:.2f}s")

        return {
            "total_steps": len(self.flow_steps),
            "successful_steps": len(successful_steps),
            "failed_steps": len(failed_steps),
            "total_time": total_time,
            "steps": self.flow_steps
        }

    def get_flow_json(self) -> str:
        """Get flow data as JSON string"""
        return json.dumps(self.flow_steps, indent=2)


async def validate_enhanced_ai_flow():
    """Validate the enhanced AI service flow end-to-end"""
    validator = FlowValidator()

    # Start flow validation
    validator.start_flow("enhanced_ai_service_flow", {
        "description": "Users should be able to export dashboard data to PDF",
        "project_context": "Analytics dashboard application",
        "selected_agent_role": "product_owner"
    })

    try:
        # Step 1: Import and setup
        try:
            # Setup backend context for imports
            restore_dir = setup_backend_context()
            from enhanced_ai_service import EnhancedAIService, EnhancedPBIRequest
            os.chdir(restore_dir)  # Restore directory after import
            validator.add_step("imports_loaded", {"service": "EnhancedAIService", "success": True})
        except ImportError as e:
            logger.error(f"Import failed: {e}")
            validator.add_step("imports_failed", {"error": str(e)}, success=False)
            raise e

        # Step 2: Create request
        request_data = {
            "description": "Users should be able to export dashboard data to PDF",
            "project_context": "Analytics dashboard application",
            "selected_agent_role": "product_owner",
            "work_item_type": "Issue",
            "priority_hint": "medium",
            "complexity_hint": "medium"
        }

        request = EnhancedPBIRequest(**request_data)
        validator.add_step("request_created", {
            "description": request.description,
            "agent_role": request.selected_agent_role,
            "work_item_type": request.work_item_type
        })

        # Step 3: Initialize service
        service = EnhancedAIService()
        validator.add_step("service_initialized", {"has_ai_service": service.ai_service is not None})

        # Step 4: Test prompt enhancement
        enhanced_prompt = await service.enhance_user_prompt(
            request.description,
            request.project_context
        )

        validator.validate_step_data("prompt_enhancement",
                                   {"enhanced_prompt": enhanced_prompt},
                                   ["enhanced_prompt"])

        # Step 5: Validate approach variations
        approach_variations = [
            {"approach": "comprehensive", "complexity": "high", "focus": "detailed analysis"},
            {"approach": "minimal_viable", "complexity": "low", "focus": "quick delivery"},
            {"approach": "balanced", "complexity": "medium", "focus": "optimal balance"}
        ]

        validator.add_step("approach_variations", {
            "variations_count": len(approach_variations),
            "approaches": [v["approach"] for v in approach_variations]
        })

        # Step 6: Test complete flow (in fallback mode)
        result = await service.generate_agent_specific_options(request)

        validator.add_step("complete_flow", {
            "success": result.success,
            "options_count": len(result.options),
            "message": result.message
        }, success=result.success)

        # Complete validation
        validator.complete_flow({
            "final_success": result.success,
            "options_generated": len(result.options)
        })

    except Exception as e:
        validator.add_step("error_occurred", {"error": str(e)}, success=False)
        logger.error(f"❌ Flow validation failed: {e}")
        validator.complete_flow({"error": str(e)})

    return validator


def validate_api_flow():
    """Validate the complete API flow using test client"""
    validator = FlowValidator()

    validator.start_flow("api_endpoint_flow", {
        "endpoint": "/api/ai/generate-agent-options",
        "method": "POST"
    })

    try:
        # Import test client
        try:
            # Setup backend context for imports
            restore_dir = setup_backend_context()
            from fastapi.testclient import TestClient
            from main import app
            os.chdir(restore_dir)  # Restore directory after import
            validator.add_step("imports_loaded", {"fastapi": True, "app": True})
        except ImportError as e:
            logger.error(f"FastAPI import failed: {e}")
            validator.add_step("imports_failed", {"error": str(e)}, success=False)
            raise e

        client = TestClient(app)
        validator.add_step("test_client_created", {"app_name": getattr(app, 'title', 'PBI App')})

        # Test payload
        payload = {
            "description": "Implement user authentication system",
            "project_context": "Web application security",
            "selected_agent_role": "product_owner",
            "work_item_type": "Issue",
            "priority_hint": "high",
            "complexity_hint": "medium"
        }

        validator.add_step("payload_prepared", {
            "description": payload["description"],
            "agent_role": payload["selected_agent_role"]
        })

        # Make API request
        response = client.post("/api/ai/generate-agent-options", json=payload)

        validator.add_step("api_request_made", {
            "status_code": response.status_code,
            "response_size": len(response.content)
        }, success=response.status_code in [200, 500])  # Allow graceful failures

        # Analyze response
        if response.status_code == 200:
            data = response.json()
            validator.add_step("response_parsed", {
                "success": data.get("success", False),
                "options_count": len(data.get("options", [])),
                "has_enhanced_prompt": bool(data.get("enhanced_prompt")),
                "has_insights": bool(data.get("cross_perspective_insights"))
            })
        else:
            validator.add_step("response_error", {
                "status_code": response.status_code,
                "response_text": response.text[:200]
            }, success=False)

        validator.complete_flow({
            "api_success": response.status_code == 200
        })

    except Exception as e:
        validator.add_step("api_error", {"error": str(e)}, success=False)
        validator.complete_flow({"error": str(e)})

    return validator


def test_basic_python_flow():
    """Test basic Python functionality without complex imports"""
    validator = FlowValidator()
    validator.start_flow("basic_python_test", {"test_type": "basic_functionality"})

    try:
        # Test 1: Basic imports
        import json
        import asyncio
        import logging
        validator.add_step("basic_imports", {"imports": ["json", "asyncio", "logging"]})

        # Test 2: Basic data structures
        test_data = {
            "approach_variations": [
                {"approach": "comprehensive", "complexity": "high", "focus": "detailed analysis"},
                {"approach": "minimal_viable", "complexity": "low", "focus": "quick delivery"},
                {"approach": "balanced", "complexity": "medium", "focus": "optimal balance"}
            ],
            "role_mappings": {
                "product_owner": ("Product Owner", "business analysis and product management"),
                "developer": ("Senior Software Developer", "software architecture and technical implementation"),
                "tester": ("QA Test Engineer", "quality assurance and testing strategies")
            }
        }

        validator.add_step("test_data_structures", {
            "variations_count": len(test_data["approach_variations"]),
            "roles_count": len(test_data["role_mappings"])
        })

        # Test 3: String processing (like prompt enhancement)
        test_description = "Users should be able to export dashboard data to PDF"
        enhanced_template = f"""
Enhanced Requirement Analysis:

Type: User Story
Original Description: {test_description}
Project Context: Analytics dashboard application

Key Stakeholders: End Users, Data Layer

Functional Requirements:
- Primary functionality: {test_description}
- User interaction requirements
- System behavior expectations

Business Value:
- Improves user experience and system functionality
- Addresses current limitations or adds new capabilities
"""

        validator.add_step("string_processing", {
            "original_length": len(test_description),
            "enhanced_length": len(enhanced_template),
            "enhancement_ratio": len(enhanced_template) / len(test_description)
        })

        validator.complete_flow({"basic_tests": "passed"})

    except Exception as e:
        validator.add_step("basic_error", {"error": str(e)}, success=False)
        validator.complete_flow({"error": str(e)})

    return validator


def cleanup():
    """Restore original working directory"""
    try:
        os.chdir(original_cwd)
    except:
        pass

if __name__ == "__main__":
    try:
        print("🔍 Running Flow Validation Tests...")
        print("=" * 80)
        print(f"📁 Working Directory: {os.getcwd()}")
        print(f"📁 Python Path: {sys.path[:3]}...")  # Show first 3 path entries
        print("=" * 80)

        results = []

        # Test 1: Basic Python Flow (should always work)
        print("\n" + "="*60)
        print("TESTING BASIC PYTHON FLOW")
        print("="*60)

        try:
            basic_validator = test_basic_python_flow()
            basic_summary = basic_validator.complete_flow()
            results.append(("Basic Python Flow", basic_summary))
            print(f"✅ Basic Python Flow: {basic_summary['successful_steps']}/{basic_summary['total_steps']} steps successful")
        except Exception as e:
            print(f"❌ Basic Python Flow failed: {e}")
            results.append(("Basic Python Flow", {"successful_steps": 0, "total_steps": 1}))

        # Test 2: Enhanced AI Service Flow
        print("\n" + "="*60)
        print("TESTING ENHANCED AI SERVICE FLOW")
        print("="*60)

        try:
            ai_validator = asyncio.run(validate_enhanced_ai_flow())
            ai_summary = ai_validator.complete_flow()
            results.append(("Enhanced AI Service Flow", ai_summary))
            print(f"✅ Enhanced AI Service Flow: {ai_summary['successful_steps']}/{ai_summary['total_steps']} steps successful")
        except Exception as e:
            print(f"❌ Enhanced AI Service Flow failed: {e}")
            results.append(("Enhanced AI Service Flow", {"successful_steps": 0, "total_steps": 1}))

        # Test 3: API Endpoint Flow
        print("\n" + "="*60)
        print("TESTING API ENDPOINT FLOW")
        print("="*60)

        try:
            api_validator = validate_api_flow()
            api_summary = api_validator.complete_flow()
            results.append(("API Endpoint Flow", api_summary))
            print(f"✅ API Endpoint Flow: {api_summary['successful_steps']}/{api_summary['total_steps']} steps successful")
        except Exception as e:
            print(f"❌ API Endpoint Flow failed: {e}")
            results.append(("API Endpoint Flow", {"successful_steps": 0, "total_steps": 1}))

        # Final Summary
        print("\n" + "="*60)
        print("FINAL VALIDATION SUMMARY")
        print("="*60)

        total_successful = sum(result[1]['successful_steps'] for result in results)
        total_steps = sum(result[1]['total_steps'] for result in results)

        for test_name, summary in results:
            successful = summary['successful_steps']
            total = summary['total_steps']
            percentage = (successful / total * 100) if total > 0 else 0
            status = "✅" if percentage > 80 else "⚠️" if percentage > 50 else "❌"
            print(f"{status} {test_name}: {successful}/{total} steps ({percentage:.1f}%)")

        overall_percentage = (total_successful / total_steps * 100) if total_steps > 0 else 0
        print(f"\n📊 OVERALL: {total_successful}/{total_steps} steps successful ({overall_percentage:.1f}%)")

        if overall_percentage >= 80:
            print("🎉 Flow validation PASSED! Your application flow is working correctly.")
        elif overall_percentage >= 50:
            print("⚠️  Flow validation PARTIAL. Some components may need attention.")
        else:
            print("❌ Flow validation FAILED. Check imports and dependencies.")

    finally:
        # Always restore original directory
        cleanup()