# PBI Creation Tool - Test Suite

Comprehensive test suite for the PBI Creation Tool, following the debugging flow analysis from `Docs/DEBUGGING_FLOW_ANALYSIS.md`.

## 📁 Test Structure

```
tests/
├── conftest.py                               # Shared fixtures and configuration
├── requirements-test.txt                     # Test dependencies
├── README.md                                 # This documentation
├── unit/                                     # Unit tests for each flow step
│   ├── test_01_02_frontend_backend_api.py    # Steps 1-2: Frontend & API
│   ├── test_03_04_enhanced_ai_prompt_patterns.py  # Steps 3-4: AI Service & Prompts
│   ├── test_05_06_role_based_agents.py       # Steps 5-6: Agent Processing
│   └── test_07_08_pbi_creation_response.py   # Steps 7-8: PBI Creation & Response
├── integration/                              # Integration tests
│   └── test_end_to_end_flow.py              # Complete flow testing
└── fixtures/                                # Test data fixtures
```

## 🎯 Test Coverage by Flow Steps

### Step 1-2: Frontend Request Initiation & Backend API Reception
**File:** `unit/test_01_02_frontend_backend_api.py`

- ✅ Frontend payload structure validation
- ✅ Backend API endpoint processing
- ✅ EnhancedPBIRequest model validation
- ✅ Error handling and edge cases
- ✅ Complete frontend-to-backend flow

### Step 3-4: Enhanced AI Service Orchestration & Prompt Pattern Enhancement
**File:** `unit/test_03_04_enhanced_ai_prompt_patterns.py`

- ✅ Service orchestration logic
- ✅ Requirement enhancement pattern application
- ✅ AI service call and fallback mechanisms
- ✅ Prompt pattern service integration
- ✅ Enhancement quality validation

### Step 5-6: Role-Based Agent Prompt Generation & Agent Service Response
**File:** `unit/test_05_06_role_based_agents.py`

- ✅ Agent approach variations (comprehensive, minimal, balanced)
- ✅ Role mapping and prompt creation
- ✅ Agent-specific analysis for Product Owner, Developer, Tester
- ✅ Agent request and response structures
- ✅ Role-specific content validation

### Step 7-8: PBI Option Creation & Final Response Assembly
**File:** `unit/test_07_08_pbi_creation_response.py`

- ✅ PBI option creation with approach variations
- ✅ Role configuration mapping and title generation
- ✅ Complete EnhancedPBIOption structure validation
- ✅ Final response assembly and quality checks
- ✅ Cross-perspective insights generation

### End-to-End Integration Testing
**File:** `integration/test_end_to_end_flow.py`

- ✅ Complete API flow from frontend to final response
- ✅ All 8 steps integrated testing
- ✅ Different agent role processing
- ✅ Error handling scenarios
- ✅ Performance benchmarks
- ✅ Debugging scenario validation

## 🚀 Running Tests

### Quick Start

```bash
# Install test dependencies
python run_tests.py --install

# Run all tests with coverage
python run_tests.py --all

# Run specific test categories
python run_tests.py --unit          # Unit tests only
python run_tests.py --integration   # Integration tests only
python run_tests.py --flows         # Flow-specific tests
```

### Advanced Options

```bash
# Comprehensive test suite with all options
python run_tests.py --all

# Run tests with detailed coverage reporting
python run_tests.py --coverage --verbose

# Run tests in parallel (faster execution)
python run_tests.py --parallel

# Run code quality checks on test code
python run_tests.py --quality

# Generate HTML test report
python run_tests.py --report

# Validate test environment
python run_tests.py --validate
```

### Using pytest directly

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=backend --cov=frontend --cov-report=html

# Run specific test file
pytest tests/unit/test_01_02_frontend_backend_api.py -v

# Run specific test class
pytest tests/unit/test_01_02_frontend_backend_api.py::TestFrontendRequestInitiation -v

# Run specific test method
pytest tests/unit/test_01_02_frontend_backend_api.py::TestFrontendRequestInitiation::test_frontend_payload_structure -v
```

## 📊 Test Coverage Goals

- **Unit Tests**: 90%+ coverage
- **Integration Tests**: 70%+ coverage
- **Overall**: 80%+ coverage

Current test files provide comprehensive coverage of:
- All 8 debugging flow steps
- Error handling scenarios
- Edge cases and validation
- Performance considerations
- Role-specific processing

## 🧪 Test Data and Fixtures

### Shared Fixtures (`conftest.py`)

- `sample_frontend_payload` - Frontend request payload
- `sample_enhanced_pbi_request` - Backend request model
- `sample_enhanced_prompt` - Enhanced requirement analysis
- `sample_approach_variations` - Agent approach configurations
- `sample_agent_response` - Agent analysis response
- `sample_enhanced_pbi_option` - Complete PBI option
- Mock services for all external dependencies

### Mock Strategy

- **Azure AI Service**: Mocked for consistent testing
- **Prompt Pattern Service**: Mocked with realistic patterns
- **Agent Service**: Mocked with role-specific responses
- **External APIs**: Fully mocked to avoid dependencies

## 🔧 Debugging Test Failures

### Common Test Scenarios

1. **Import Errors**
   ```bash
   # Ensure backend modules are importable
   export PYTHONPATH="${PYTHONPATH}:$(pwd)"
   python -c "import backend.main"
   ```

2. **Missing Dependencies**
   ```bash
   # Install test requirements
   pip install -r tests/requirements-test.txt
   ```

3. **Coverage Issues**
   ```bash
   # Check which lines are not covered
   pytest --cov=backend --cov-report=term-missing
   ```

### Debugging Specific Flows

Use the flow-specific test runner to isolate issues:

```bash
# Test specific flow step
python run_tests.py --flows

# Run with verbose output for debugging
pytest tests/unit/test_01_02_frontend_backend_api.py -v -s
```

## 📋 Test Quality Standards

### Test Naming Convention
- Files: `test_##_##_descriptive_name.py` (following flow steps)
- Classes: `TestDescriptiveFeatureName`
- Methods: `test_specific_behavior_being_tested`

### Test Structure (AAA Pattern)
```python
def test_specific_behavior(self, fixture):
    # Arrange - Set up test data
    test_data = create_test_data()

    # Act - Execute the behavior
    result = system_under_test.method(test_data)

    # Assert - Verify the outcome
    assert result.success is True
    assert expected_behavior_occurred
```

### Assertion Guidelines
- Use specific assertions over generic ones
- Include meaningful error messages
- Test both positive and negative cases
- Verify data structure completeness

## 🔄 Continuous Integration

### Pre-commit Checks
```bash
# Run full test suite before committing
python run_tests.py --all

# Quick validation
python run_tests.py --unit --quality
```

### Test Automation Commands
```bash
# For CI/CD pipeline
python run_tests.py --all --parallel --report
```

## 📚 Related Documentation

- `Docs/DEBUGGING_FLOW_ANALYSIS.md` - Complete flow analysis
- `.claude/rules/testing-guidelines.md` - Testing best practices
- `.claude/rules/python-style.md` - Code style guidelines
- `Docs/APPLICATION_FLOW.md` - System architecture

## 🤝 Contributing Tests

When adding new features:

1. **Follow the flow structure** - Map new features to existing flow steps
2. **Add corresponding tests** - Unit tests for logic, integration for flows
3. **Update fixtures** - Add new test data to `conftest.py`
4. **Maintain coverage** - Ensure 80%+ coverage is maintained
5. **Document scenarios** - Update this README with new test scenarios

### Test Checklist for New Features

- [ ] Unit tests for core logic
- [ ] Integration tests for API endpoints
- [ ] Error handling tests
- [ ] Edge case validation
- [ ] Performance consideration tests
- [ ] Documentation updated
- [ ] Test coverage maintained

## 🎯 Future Test Enhancements

- **Performance Testing**: Add load testing for high-volume scenarios
- **Security Testing**: Add security validation tests
- **Database Testing**: Add tests when database layer is introduced
- **Multi-project Testing**: Add tests for Azure DevOps multi-project support
- **UI Testing**: Add Streamlit frontend testing with Selenium

---

**Generated Test Suite for PBI Creation Tool**
*Comprehensive testing following debugging flow analysis*

*Last Updated: 2025-12-24*