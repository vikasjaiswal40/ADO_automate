# Flow Validation & Test Output Guide

This guide shows you multiple ways to get detailed output from unit tests and validate your application flow.

## 🔍 Quick Reference Commands

### Basic Test Output
```bash
# Show all print statements and detailed output
python -m pytest tests/ -v -s

# Show full error tracebacks
python -m pytest tests/ -v --tb=long

# Run specific test with maximum verbosity
python -m pytest tests/unit/test_03_04_enhanced_ai_prompt_patterns.py -v -s --capture=no

# Run integration tests with output
python -m pytest tests/integration/ -v -s
```

### Specialized Validation Tools
```bash
# Run simple flow validation
python validate_flow_simple.py

# Run comprehensive flow validator (with detailed logging)
PYTHONPATH=. python tools/flow_validator.py

# Run debug validation tests
python -m pytest tests/debug/test_flow_validation.py -v -s
```

## 📊 Different Validation Approaches

### 1. **Unit Test Output Capture**

#### Using `capsys` Fixture
```python
def test_with_output_capture(capsys):
    """Test that captures and analyzes print output"""
    from backend.enhanced_ai_service import EnhancedAIService

    service = EnhancedAIService()
    print("Service initialized")

    result = service._enhance_prompt_fallback("Test", "Context")
    print(f"Result length: {len(result)}")

    # Capture the output
    captured = capsys.readouterr()
    assert "Service initialized" in captured.out
    assert "Result length:" in captured.out
```

#### Using `-s` Flag
```bash
# This shows ALL print statements during test execution
python -m pytest tests/unit/test_basic_flow.py -v -s
```

### 2. **Application Flow Validation**

#### Enhanced AI Service Flow Test
```python
async def validate_enhanced_ai_flow():
    """Complete flow validation with detailed steps"""

    # Step 1: Create request
    request = EnhancedPBIRequest(
        description="Test requirement",
        selected_agent_role="product_owner"
    )
    print(f"✅ Request created: {request.description}")

    # Step 2: Initialize service
    service = EnhancedAIService()
    print(f"✅ Service initialized (AI: {service.ai_service is not None})")

    # Step 3: Enhance prompt
    enhanced = await service.enhance_user_prompt(
        request.description,
        request.project_context
    )
    print(f"✅ Prompt enhanced: {len(enhanced)} chars")

    # Step 4: Generate options
    result = await service.generate_agent_specific_options(request)
    print(f"✅ Options generated: {len(result.options)} options")

    return result
```

### 3. **API Endpoint Validation**

#### Using Test Client with Output
```python
def test_api_with_output(test_client, capsys):
    """Test API endpoint with detailed request/response logging"""

    payload = {
        "description": "Test requirement",
        "selected_agent_role": "product_owner"
    }

    print(f"📤 REQUEST: {json.dumps(payload, indent=2)}")

    response = test_client.post("/api/ai/generate-agent-options", json=payload)

    print(f"📥 RESPONSE: Status {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   Success: {data.get('success')}")
        print(f"   Options: {len(data.get('options', []))}")
        print(f"   Message: {data.get('message')}")

    captured = capsys.readouterr()
    # Now you can analyze the captured output
```

### 4. **Runtime Debug Endpoints**

#### Add Debug Routes to FastAPI
```python
# In backend/main.py, add:
from backend.debug_endpoints import debug_router
app.include_router(debug_router)
```

Then access these endpoints:
- `GET /debug/health` - Service status
- `POST /debug/validate-flow` - Complete flow validation
- `POST /debug/test-prompt-enhancement` - Test prompt enhancement
- `GET /debug/service-info` - Service configuration info

#### Example Usage
```bash
# Start your application
python start_app.py

# Test debug endpoints
curl http://localhost:8000/debug/health
curl -X POST http://localhost:8000/debug/validate-flow -H "Content-Type: application/json" -d '{"description": "Test requirement", "selected_agent_role": "product_owner"}'
```

### 5. **Detailed Logging Validation**

#### Enable Detailed Logging
```python
import logging

# Set up detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# The enhanced AI service already has extensive debug logging
# Look for log messages like:
# - "=== STRUCTURED AGENT REQUEST FOR PRODUCT_OWNER - COMPREHENSIVE ==="
# - "=== AGENT RESPONSE FROM PRODUCT_OWNER - COMPREHENSIVE ==="
# - "=== END AGENT RESPONSE ==="
```

## 🎯 Practical Examples

### Example 1: Debug a Specific Test

```bash
# Run a specific test with full output
python -m pytest tests/unit/test_07_08_pbi_creation_response.py::TestPBICreationToResponseFlow::test_complete_pbi_creation_flow -v -s --tb=long
```

### Example 2: Validate Prompt Enhancement

```python
# Create a simple test script
from backend.enhanced_ai_service import EnhancedAIService

service = EnhancedAIService()
result = service._enhance_prompt_fallback(
    "Users need to export data",
    "Dashboard app"
)

print("=== ENHANCED PROMPT ===")
print(result)
print(f"Length: {len(result)} characters")

# Check for key sections
sections = ["Enhanced Requirement Analysis:", "**Type:**", "**Business Value:**"]
for section in sections:
    found = section in result
    print(f"{section}: {'✅' if found else '❌'}")
```

### Example 3: API Flow Testing

```python
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

# Test payload
payload = {
    "description": "Implement user login feature",
    "selected_agent_role": "product_owner",
    "priority_hint": "high"
}

print("=== API TEST ===")
print(f"Request: {payload}")

response = client.post("/api/ai/generate-agent-options", json=payload)

print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")
```

## 📈 Understanding Test Output

### What to Look For:

#### ✅ **Success Indicators:**
- All tests passing (`76/76 passed`)
- API returning status 200
- Options generated (usually 3 options)
- Enhanced prompts created
- No import errors

#### ⚠️ **Warning Signs:**
- Import errors (`No module named 'X'`)
- Empty options arrays
- Service initialization failures
- Timeout errors

#### 🔍 **Debug Information:**
- Enhanced prompt length (should be 500+ characters)
- Number of options generated (usually 3)
- Agent role mappings working correctly
- Approach variations being applied

### Sample Good Output:
```
✅ Service initialized
✅ Prompt enhanced: 1,247 characters
✅ Options generated: 3 options
   1. Product Owner Story - Confidence: 85%
   2. Technical Task - Confidence: 78%
   3. Quality Assurance - Confidence: 82%
🎉 Flow completed successfully
```

### Sample Problem Output:
```
❌ ERROR: No module named 'agent_service'
❌ Options generated: 0 options
❌ Enhancement failed: Service unavailable
⚠️  Some tests failed - check imports
```

## 🚀 Quick Start Commands

```bash
# 1. Run all tests with output
python -m pytest tests/ -v -s

# 2. Test a specific component
python -m pytest tests/unit/test_03_04_enhanced_ai_prompt_patterns.py -v -s

# 3. Run flow validation
python validate_flow_simple.py

# 4. Check integration
python -m pytest tests/integration/ -v -s

# 5. Debug specific endpoint
python -m pytest tests/unit/test_01_02_frontend_backend_api.py::TestBackendAPIEndpointReception::test_generate_agent_options_endpoint_success -v -s
```

## 📋 Validation Checklist

- [ ] All 76 tests passing
- [ ] Enhanced prompt generation working
- [ ] API endpoints responding correctly
- [ ] Agent role mappings correct
- [ ] Approach variations generating different options
- [ ] No import errors
- [ ] Fallback mechanisms working
- [ ] Response structures valid

Use this guide to systematically validate your PBI creation flow and troubleshoot any issues that arise!