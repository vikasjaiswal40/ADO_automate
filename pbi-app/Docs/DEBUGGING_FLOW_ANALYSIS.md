# PBI Creation Tool - Debugging Flow Analysis

**Document Version:** 1.0
**Last Updated:** 2025-12-23
**Purpose:** Debug and trace requirement flow through prompt and agent services

---

## Overview

This document provides a step-by-step debugging analysis of how user requirement details flow from the frontend through the prompt pattern services and agent services before calling Azure AI Foundry. It includes debugging points, logging statements, and examples to help understand the complete data transformation pipeline.

---

## 🔍 **Complete Request Flow Debugging**

### **High-Level Flow Summary**
```
Frontend Form Input
      ↓
Backend API Endpoint (/api/ai/generate-agent-options)
      ↓
EnhancedAIService.generate_agent_specific_options()
      ↓
1. PromptPatternService.enhance_user_prompt()
   └── Uses REQUIREMENT_ENHANCEMENT pattern
      ↓
2. PromptPatternService.generate_role_based_agent_prompt()
   └── Uses ROLE_BASED_AGENT pattern
      ↓
3. AgentService.simulate_agent_response()
   └── Creates 3 variations (comprehensive, minimal, balanced)
      ↓
4. Azure AI Foundry Call (or fallback)
      ↓
5. PBI Options Creation & Response
```

---

## 🎯 **Step 1: Frontend Request Initiation**

### **Frontend Code (streamlit_app.py:394-397)**
```python
def generate_agent_specific_options(description: str, agent_role: str, project_context: str = None,
                                    work_item_type: str = "Issue", priority: str = "medium",
                                    complexity: str = "medium"):
    payload = {
        "description": description,                    # User requirement text
        "project_context": project_context,           # Optional context
        "selected_agent_role": agent_role,            # "product_owner", "developer", "tester"
        "work_item_type": work_item_type,
        "priority_hint": priority,
        "complexity_hint": complexity
    }

    response = requests.post(
        f"{BACKEND_URL}/api/ai/generate-agent-options",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
```

**🚨 Debug Point 1: Check Frontend Input**
- **What to inspect:** User form input values
- **Browser Console:** Check Network tab for actual payload sent
- **Key Data:** `description`, `selected_agent_role`, `project_context`

**Example Payload:**
```json
{
  "description": "Users should be able to export their dashboard data to PDF format with customizable layouts",
  "project_context": "Analytics dashboard application",
  "selected_agent_role": "product_owner",
  "work_item_type": "Issue",
  "priority_hint": "medium",
  "complexity_hint": "medium"
}
```

---

## 🎯 **Step 2: Backend API Endpoint Reception**

### **Backend Endpoint (main.py:314-327)**
```python
@app.post("/api/ai/generate-agent-options", response_model=EnhancedPBIResponse)
async def generate_agent_specific_options(request: EnhancedPBIRequest):
    try:
        # Set AI service for prompt enhancement if available
        ai_service = get_ai_service()
        enhanced_ai_service.set_ai_service(ai_service)

        result = await enhanced_ai_service.generate_agent_specific_options(request)

        if not result.success:
            raise HTTPException(status_code=500, detail=result.message)

        return result
```

**🚨 Debug Point 2: Check Request Model Validation**
- **What to inspect:** Pydantic model validation and field mapping
- **Log Location:** Backend console logs
- **Validation:** `EnhancedPBIRequest` model fields

**EnhancedPBIRequest Structure:**
```python
class EnhancedPBIRequest(BaseModel):
    description: str                    # "Users should be able to export..."
    project_context: Optional[str]     # "Analytics dashboard application"
    selected_agent_role: str           # "product_owner"
    work_item_type: str = "Issue"      # "Issue"
    priority_hint: str = "medium"      # "medium"
    complexity_hint: str = "medium"    # "medium"
```

---

## 🎯 **Step 3: Enhanced AI Service Orchestration**

### **Main Orchestrator (enhanced_ai_service.py:240-250)**
```python
async def generate_agent_specific_options(self, request: EnhancedPBIRequest) -> EnhancedPBIResponse:
    try:
        # STEP 1: Enhance the user's prompt using structured patterns
        enhanced_prompt = await self.enhance_user_prompt(
            request.description,           # "Users should be able to export..."
            request.project_context       # "Analytics dashboard application"
        )

        # STEP 2: Generate 3 options from selected agent's perspective
        selected_role = request.selected_agent_role  # "product_owner"
        options = []
        analyses = []
```

**🚨 Debug Point 3: Track Service Orchestration**
- **Log Statement:** Check `enhanced_ai_service.py` logs
- **Key Variables:** `selected_role`, `enhanced_prompt` content

---

## 🔍 **Step 4: Prompt Pattern Enhancement (Critical Debug Section)**

### **4.1: Requirement Enhancement Pattern Application**

**Code Location:** `enhanced_ai_service.py:104-118`
```python
async def enhance_user_prompt(self, description: str, context: str = None) -> str:
    try:
        # Create structured enhancement prompt using Requirement Enhancement Pattern
        prompt_request = PromptRequest(
            pattern_type=PromptPatternType.REQUIREMENT_ENHANCEMENT,  # Key pattern type
            variables={
                "raw_requirement": description,                      # User's original text
                "project_context": context or "General software development project"
            }
        )

        # Generate the structured enhancement prompt
        prompt_response = self.prompt_service.generate_prompt(prompt_request)
```

**🚨 Debug Point 4A: Inspect Prompt Pattern Request**
```python
# DEBUG LOGGING IN CODE:
logger.info(f"=== STRUCTURED ENHANCEMENT PROMPT ===")
logger.info(f"Pattern Used: {prompt_response.pattern_used}")
logger.info(f"Fundamental Statements Applied:")
for i, statement in enumerate(prompt_response.fundamental_statements_applied, 1):
    logger.info(f"  {i}. {statement}")
logger.info(f"Generated Prompt:\n{enhancement_prompt}")
logger.info(f"=== END STRUCTURED ENHANCEMENT PROMPT ===")
```

**What gets generated (prompt_pattern_service.py:192-289):**
```
Pattern: "Requirement Enhancement Pattern"
Fundamental Statements Applied:
1. "You are a requirements engineering expert and business analyst"
2. "Transform and enhance raw requirements into well-structured, comprehensive specifications"
3. "Follow requirements engineering best practices and ensure traceability"
4. "Provide enhanced requirements with stakeholder analysis, functional/non-functional breakdown, and success criteria"

Generated Structured Prompt:
"""
You are a requirements engineering expert and business analyst with extensive experience in software requirements specification.

Your task is to transform and enhance the following raw requirement into a well-structured, comprehensive specification that can be used for detailed analysis and implementation planning.

Original Raw Requirement:
"Users should be able to export their dashboard data to PDF format with customizable layouts"

Project Context: Analytics dashboard application

Enhancement Guidelines:
- Apply requirements engineering best practices
- Ensure requirements are specific, measurable, achievable, relevant, and time-bound (SMART)
- Identify and document assumptions and dependencies
- Consider both functional and non-functional aspects
- Maintain traceability to business objectives

Please enhance this requirement by providing:

1. **Requirement Classification:** [Type, Priority, Complexity]
2. **Stakeholder Analysis:** [Primary/secondary stakeholders, user personas]
3. **Enhanced Requirement Statement:** [Refined description, eliminated ambiguity]
4. **Functional Requirements Breakdown:** [Core functionality, user interactions, system behavior]
5. **Non-Functional Requirements:** [Performance, security, usability, compatibility]
6. **Business Value Proposition:** [Business objectives, benefits, success metrics]
7. **Technical Considerations:** [Integration, data handling, constraints, architecture]
8. **Acceptance Criteria Preview:** [Validation scenarios, success/failure conditions]
9. **Dependencies and Assumptions:** [External/internal dependencies, key assumptions]
10. **Risk Assessment:** [Implementation risks, business risks, mitigation strategies]

Enhanced Requirement Analysis:
"""
```

### **4.2: AI Service Call or Fallback**

**Code Location:** `enhanced_ai_service.py:132-148`
```python
# Step 2: Process the enhancement prompt
if self.ai_service and self.ai_service.is_available():
    # Use real AI service if available
    enhanced_result = await self._call_ai_for_enhancement(enhancement_prompt)
else:
    # Use intelligent fallback analysis
    enhanced_result = self._enhance_prompt_fallback(description, context)
```

**🚨 Debug Point 4B: Check AI Service Availability**
```python
# DEBUG LOGGING:
logger.info(f"=== ENHANCED REQUIREMENT RESULT ===")
logger.info(enhanced_result)
logger.info(f"=== END ENHANCED REQUIREMENT RESULT ===")
```

**Fallback Enhancement Example (enhanced_ai_service.py:150-219):**
```python
Enhanced Requirement Analysis:

**Type:** Feature Development
**Original Description:** Users should be able to export their dashboard data to PDF format with customizable layouts
**Project Context:** Analytics dashboard application

**Key Stakeholders:** End Users, User Interface

**Functional Requirements:**
- Primary functionality: Users should be able to export their dashboard data to PDF format with customizable layouts
- User interaction requirements
- System behavior expectations

**Non-Functional Requirements:**
- Performance considerations
- Security requirements
- Usability standards
- Compatibility needs

**Business Value:**
- Improves user experience and system functionality
- Addresses current limitations or adds new capabilities
- Supports business objectives and user needs

**Technical Considerations:**
- Integration with existing systems
- Data handling and validation
- Error handling and edge cases
- Testing and quality assurance

**Success Criteria:**
- Feature works as described
- Meets quality standards
- Passes acceptance criteria
- User feedback is positive
```

---

## 🎯 **Step 5: Role-Based Agent Prompt Generation**

### **5.1: Agent Approach Variations**

**Code Location:** `enhanced_ai_service.py:257-262`
```python
# Create 3 different approaches/variations from the same role perspective
approach_variations = [
    {"approach": "comprehensive", "complexity": "high", "focus": "detailed analysis"},
    {"approach": "minimal_viable", "complexity": "low", "focus": "quick delivery"},
    {"approach": "balanced", "complexity": "medium", "focus": "optimal balance"}
]
```

### **5.2: Structured Role-Based Prompt Creation**

**Code Location:** `enhanced_ai_service.py:265-301`
```python
for i, variation in enumerate(approach_variations):
    # Step 1: Generate structured role-based prompt using prompt patterns
    role_mapping = {
        "product_owner": ("Product Owner", "business analysis and product management"),
        "developer": ("Senior Software Developer", "software architecture and technical implementation"),
        "tester": ("QA Test Engineer", "quality assurance and testing strategies")
    }

    persona, domain = role_mapping.get(selected_role, ...)

    # Create approach-specific task description
    task_description = f"analyze the enhanced requirement and create a {variation['approach']} {persona.lower()} work item with {variation['focus']}"

    # Enhanced prompt with approach context
    approach_enhanced_prompt = f"""{enhanced_prompt}

**Approach Context for this Option:**
- **Approach Type:** {variation['approach'].replace('_', ' ').title()}
- **Complexity Level:** {variation['complexity'].title()}
- **Focus Area:** {variation['focus'].title()}
- **Role Perspective:** {persona}

Please generate a work item following Agile Work Item Templates Best Practices with this specific approach in mind."""

    # Create structured role-based agent prompt
    structured_prompt_response = self.prompt_service.generate_role_based_agent_prompt(
        persona=persona,                    # "Product Owner"
        domain=domain,                      # "business analysis and product management"
        task=task_description,              # "analyze the enhanced requirement and create a comprehensive..."
        context=f"PBI Creation Tool - {request.project_context} - {variation['approach'].title()} Approach",
        user_input=approach_enhanced_prompt # The enhanced requirement + approach context
    )
```

**🚨 Debug Point 5: Role-Based Prompt Pattern Generation**
```python
# DEBUG LOGGING IN CODE:
logger.info(f"=== STRUCTURED AGENT REQUEST FOR {selected_role.upper()} - {variation['approach'].upper()} ===")
logger.info(f"Persona: {persona}")
logger.info(f"Domain: {domain}")
logger.info(f"Approach: {variation['approach']}")
logger.info(f"Pattern Used: {structured_prompt_response.pattern_used}")
logger.info(f"Fundamental Statements Applied:")
for stmt_idx, statement in enumerate(structured_prompt_response.fundamental_statements_applied, 1):
    logger.info(f"  {stmt_idx}. {statement}")
logger.info(f"Generated Structured Prompt:\n{structured_prompt_response.prompt}")
logger.info(f"=== END STRUCTURED AGENT REQUEST ===")
```

### **5.3: Role-Based Agent Prompt Pattern (prompt_pattern_service.py:364-482)**

**For Product Owner Role, Comprehensive Approach:**
```
Pattern: "Role-Based AI Agent"
Fundamental Statements Applied:
1. "You are a Product Owner with expertise in business analysis and product management"
2. "Your task is to analyze the enhanced requirement and create a comprehensive product owner work item with detailed analysis"
3. "You are working within the context of: PBI Creation Tool - Analytics dashboard application - Comprehensive Approach"
4. "You must follow these guidelines: [INVEST criteria, User Story format, acceptance criteria, etc.]"
5. "Provide your response in this format: [structured work item format with story points, priority, etc.]"

Generated Structured Prompt:
"""
Act as a Product Owner with expertise in business analysis and product management.

Your task is to analyze the enhanced requirement and create a comprehensive product owner work item with detailed analysis.

Context: PBI Creation Tool - Analytics dashboard application - Comprehensive Approach

Guidelines you must follow:
- Follow INVEST criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable)
- Use proper User Story format: "As a [type of user], I want to [perform action] so that [achieve goal]"
- Write 3-7 specific, testable acceptance criteria using Given/When/Then format
- Ensure business value is clear and measurable
- Size stories to fit within a single sprint
- Link to parent Epic for traceability
- Prioritize based on business value and urgency (Critical, High, Medium, Low)

Expected Response Format:
**Work Item Type:** [User Story/Epic/Feature]
**Title:** [50-80 characters, user goal focused]
**User Story (Connextra Format):**
As a [type of user], I want to [perform action] so that [achieve goal]
**Business Value & Context:** [Why this is important, ROI, strategic alignment]
**Acceptance Criteria (Given/When/Then):**
• Given [precondition], When [action], Then [expected result]
• Given [precondition], When [action], Then [expected result]
• Given [precondition], When [action], Then [expected result]
**Story Points:** [Fibonacci: 1,2,3,5,8,13]
**Priority:** [Critical/High/Medium/Low]
**Epic Link:** [Parent epic this contributes to]

User Input: [ENHANCED REQUIREMENT WITH APPROACH CONTEXT - the full enhanced prompt from Step 4]

Please provide your Product Owner analysis:
"""
```

---

## 🎯 **Step 6: Agent Service Response Simulation**

### **6.1: Agent Request Creation**

**Code Location:** `enhanced_ai_service.py:319-334`
```python
# Step 2: Create agent request with structured prompt
agent_request = AgentRequest(
    role=selected_role,                        # "product_owner"
    user_input=structured_prompt_response.prompt,  # The complete structured prompt from step 5
    interaction_type="creation",               # Type of interaction
    context={
        "original_description": request.description,
        "project_context": request.project_context,
        "work_item_type": request.work_item_type,
        "priority_hint": request.priority_hint,
        "complexity_hint": request.complexity_hint,
        "structured_prompt_used": True,
        "pattern_applied": structured_prompt_response.pattern_used,
        "approach_variation": variation
    }
)

# Get agent analysis
agent_response = self.agent_service.simulate_agent_response(agent_request)
```

### **6.2: Agent Role-Specific Analysis**

**Code Location:** `agent_service.py:102-147`
```python
def simulate_agent_response(self, request: AgentRequest) -> AgentResponse:
    try:
        role_config = get_role_by_name(request.role)

        # Generate role-specific analysis
        analysis = self._analyze_by_role(request, role_config)

        return AgentResponse(
            role=request.role,                          # "product_owner"
            role_display_name=role_config.display_name, # "Product Owner"
            response=analysis['response'],               # Role-specific analysis text
            recommendations=analysis['recommendations'], # List of recommendations
            tools_used=analysis['tools_used'],          # List of tools used
            follow_up_questions=analysis['follow_up_questions'],
            success=True,
            message="Analysis completed successfully"
        )
```

**🚨 Debug Point 6: Agent Response Analysis**
```python
# DEBUG LOGGING IN CODE:
logger.info(f"=== AGENT RESPONSE FROM {selected_role.upper()} - {variation['approach'].upper()} ===")
logger.info(f"Success: {agent_response.success}")
logger.info(f"Response: {agent_response.response}")
logger.info(f"Recommendations: {agent_response.recommendations}")
logger.info(f"Tools Used: {agent_response.tools_used}")
logger.info(f"=== END AGENT RESPONSE ===")
```

**Product Owner Analysis Example (agent_service.py:149-207):**
```python
def _product_owner_analysis(self, request: AgentRequest) -> Dict[str, Any]:
    user_input_lower = request.user_input.lower()

    recommendations = []
    tools_used = []

    # Business value analysis
    if any(keyword in user_input_lower for keyword in ['feature', 'user', 'customer', 'business']):
        tools_used.append('analyze_business_value')
        recommendations.append("Conduct thorough business value analysis")
        recommendations.append("Define clear success metrics")

    response = f"""
**Product Owner Analysis:**

From a business perspective, I've analyzed your request: "{request.user_input[:100]}..."

**Business Value Assessment:**
- This feature/requirement appears to align with user-centered design principles
- Consider the target user personas and their specific needs
- Evaluate the business impact and ROI potential

**User Story Recommendations:**
- Ensure the story follows the standard format: "As a [user type], I want [functionality], so that [business value]"
- Validate that the story is valuable, estimable, small, and testable (VEST criteria)

**Next Steps:**
1. Define clear acceptance criteria with specific scenarios
2. Identify and prioritize based on business value
3. Consider dependencies with existing features
4. Plan for user validation and feedback collection
"""

    follow_up_questions = [
        "Who is the primary user for this feature?",
        "What business goal does this support?",
        "How will we measure success?",
        "What are the key acceptance criteria?"
    ]

    return {
        'response': response,
        'recommendations': recommendations,
        'tools_used': tools_used,
        'follow_up_questions': follow_up_questions
    }
```

---

## 🎯 **Step 7: PBI Option Creation from Agent Response**

### **7.1: Option Creation with Approach Variation**

**Code Location:** `enhanced_ai_service.py:350-353`
```python
# Generate PBI option based on agent response with approach variation
pbi_option = self._create_pbi_option_from_agent_with_approach(
    agent_response, request, i + 1, variation
)
options.append(pbi_option)
```

### **7.2: PBI Option Structure Creation**

**Code Location:** `enhanced_ai_service.py:394-482`
```python
def _create_pbi_option_from_agent(self, agent_response, request: EnhancedPBIRequest, option_id: int) -> EnhancedPBIOption:

    role_configs = {
        "product_owner": {
            "perspective": "Product Owner",
            "type": PBIOptionType.STORY,              # "story"
            "effort_format": "story points",
            "labels": ["user-story", "business-value", "requirements"],
            "priority_boost": True
        },
        "developer": {
            "perspective": "Technical Lead",
            "type": PBIOptionType.TASK,               # "task"
            "effort_format": "development days",
            "labels": ["development", "implementation", "technical"],
            "priority_boost": False
        },
        "tester": {
            "perspective": "QA Engineer",
            "type": PBIOptionType.TASK,               # "task"
            "effort_format": "testing effort",
            "labels": ["quality-assurance", "testing", "validation"],
            "priority_boost": False
        }
    }

    config = role_configs.get(agent_response.role, role_configs["product_owner"])

    # Generate title based on role perspective
    title_prefixes = {
        "product_owner": "User Story:",
        "developer": "Implement:",
        "tester": "Validate:"
    }

    base_title = self._extract_title_from_description(request.description)
    title = f"{title_prefixes.get(agent_response.role, '')} {base_title}"

    # Create the final PBI option
    return EnhancedPBIOption(
        id=option_id,
        agent_role=agent_response.role,                    # "product_owner"
        agent_perspective=config["perspective"],           # "Product Owner"
        type=config["type"],                              # PBIOptionType.STORY
        title=title,                                      # "User Story: Dashboard PDF Export"
        description=request.description,                   # Original description
        priority=priority,                                # PBIPriority.MEDIUM
        effort=effort,                                    # "5 story points"
        labels=config["labels"] + [request.work_item_type.lower()],
        acceptance_criteria=acceptance_criteria,           # Generated criteria list
        suggested_role=config["perspective"],
        confidence=confidence_score,                      # 85-95 based on role match
        reasoning=agent_response.response[:200],          # Truncated agent analysis
        technical_considerations=technical_considerations, # Role-specific considerations
        business_value=business_value,                    # Business value assessment
        risk_factors=risk_factors                         # Risk assessment
    )
```

---

## 🎯 **Step 8: Final Response Assembly**

### **8.1: Response Creation**

**Code Location:** `enhanced_ai_service.py:374-381`
```python
return EnhancedPBIResponse(
    enhanced_prompt=enhanced_prompt,                    # Full enhanced requirement from step 4
    options=options,                                   # List of 3 EnhancedPBIOption objects
    primary_agent_analysis=primary_analysis,          # Primary agent's detailed analysis
    cross_perspective_insights=f"Each option represents a different approach from the {persona} perspective: Comprehensive (detailed analysis), Minimal Viable (quick delivery), and Balanced (optimal balance). All options follow Agile Work Item Templates Best Practices with INVEST criteria.",
    success=True,
    message=f"Generated {len(options)} PBI options using different approaches from {persona} perspective"
)
```

---

## 🔧 **Debugging Commands and Log Monitoring**

### **1. Backend Log Monitoring**
```bash
# Follow backend logs in real-time
tail -f /mnt/c/Users/shaya/AI_Project/pythonProject/pbi-app/backend/logs/app.log

# Or monitor console output when running start_app.py
python start_app.py | tee debug_log.txt
```

### **2. Key Log Patterns to Search For**
```bash
# Search for specific debugging sections
grep -A 10 "=== STRUCTURED ENHANCEMENT PROMPT ===" debug_log.txt
grep -A 10 "=== STRUCTURED AGENT REQUEST ===" debug_log.txt
grep -A 10 "=== AGENT RESPONSE FROM ===" debug_log.txt
grep -A 5 "=== ENHANCED REQUIREMENT RESULT ===" debug_log.txt
```

### **3. API Testing with curl**
```bash
# Test the complete flow
curl -X POST "http://localhost:8000/api/ai/generate-agent-options" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Users should be able to export dashboard data to PDF",
    "project_context": "Analytics dashboard",
    "selected_agent_role": "product_owner",
    "work_item_type": "Issue",
    "priority_hint": "medium",
    "complexity_hint": "medium"
  }' | jq .
```

### **4. Debug Endpoint Usage**
```bash
# Use the debug endpoint to see prompt generation process
curl -X POST "http://localhost:8000/api/debug/show-prompts" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Users should be able to export dashboard data to PDF",
    "selected_agent_role": "product_owner"
  }' | jq .
```

---

## 🚨 **Common Debugging Scenarios**

### **Scenario 1: No Options Generated**

**Symptoms:** Empty options array in response
**Debug Steps:**
1. Check if `enhanced_ai_service.py` receives the request properly
2. Verify `selected_agent_role` is valid ("product_owner", "developer", "tester")
3. Look for exceptions in prompt pattern generation
4. Check agent service availability

**Key Log Patterns:**
```
ERROR:enhanced_ai_service:Error generating option for product_owner with comprehensive approach
ERROR:prompt_pattern_service:Error generating prompt
```

### **Scenario 2: Generic/Poor Quality Options**

**Symptoms:** Options lack detail or use fallback content
**Debug Steps:**
1. Check if Azure AI service is available and responding
2. Verify prompt enhancement is working (look for "AI-Enhanced Analysis" vs fallback)
3. Check agent role configuration and analysis logic
4. Validate that approach variations are being applied correctly

**Key Log Patterns:**
```
INFO:enhanced_ai_service:Azure AI client unavailable, using fallback generation
WARNING:azure_ai_service:Using fallback template generation
```

### **Scenario 3: Prompt Pattern Errors**

**Symptoms:** Pattern generation fails or returns empty prompts
**Debug Steps:**
1. Verify required pattern variables are provided
2. Check PromptPatternType enum values
3. Validate template string formatting

**Key Log Patterns:**
```
ERROR:prompt_pattern_service:Missing required variables: ['persona', 'domain']
ERROR:enhanced_ai_service:Failed to generate structured prompt for product_owner
```

---

## 📊 **Performance Debugging**

### **Response Time Breakdown**
```
Total Request Time: ~3-8 seconds

Breakdown:
- Frontend → Backend:           ~50-100ms
- Request Validation:           ~10-20ms
- Prompt Enhancement:           ~100-300ms
- Role Prompt Generation (3x):  ~200-500ms
- Agent Analysis (3x):          ~300-800ms
- Option Creation (3x):         ~100-200ms
- Response Assembly:            ~50-100ms
- Azure AI Calls (if enabled):  ~2000-6000ms
```

### **Bottleneck Identification**
```bash
# Add timing logs to key functions
import time
start_time = time.time()
# ... function logic ...
logger.info(f"Function completed in {time.time() - start_time:.2f} seconds")
```

---

## 💡 **Tips for Effective Debugging**

### **1. Enable Comprehensive Logging**
Add this to the top of `enhanced_ai_service.py`:
```python
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
)
```

### **2. Use Structured Debug Data**
```python
debug_context = {
    "request_id": str(uuid.uuid4()),
    "user_description": request.description[:100],
    "selected_role": request.selected_agent_role,
    "timestamp": datetime.utcnow().isoformat()
}
logger.info(f"DEBUG_CONTEXT: {json.dumps(debug_context)}")
```

### **3. Frontend Debugging**
```javascript
// In browser console, monitor Streamlit's network requests
// Look for the /api/ai/generate-agent-options calls
// Check request payload and response data
```

### **4. Prompt Pattern Inspection**
```python
# Add to enhanced_ai_service.py for pattern debugging
def debug_prompt_patterns(self):
    """Debug utility to inspect all available patterns."""
    patterns = self.prompt_service.list_available_patterns()
    for pattern in patterns:
        logger.info(f"Pattern: {pattern['name']} - Type: {pattern['type']} - Variables: {pattern['variables']}")
```

---

**End of Debugging Flow Analysis**

This document provides comprehensive debugging guidance for tracing requirement details through the complete PBI creation pipeline. Use the debug points and logging patterns to identify issues and understand the data transformation process at each step.