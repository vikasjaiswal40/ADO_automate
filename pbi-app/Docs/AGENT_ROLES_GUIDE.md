# Agent Roles Guide
## Multi-Role AI Assistant for PBI Creation Tool

**Document Version:** 1.0
**Last Updated:** 2025-12-21
**Target Audience:** Development Team, Product Owners, QA Testers

---

## Overview

The PBI Creation Tool now includes a powerful **Agent Assistant** feature that provides role-specific AI guidance from three specialized perspectives:

- **🎯 Product Owner:** Business value, user stories, requirements analysis
- **🛠️ Developer:** Technical implementation, architecture, code design
- **🧪 QA Tester:** Quality assurance, testing strategies, validation

Each agent provides tailored analysis, recommendations, and insights based on their specialized expertise.

---

## How to Access Agent Roles

### 1. **Navigate to Agent Assistant Tab**
- Open the PBI Creation Tool web interface
- Click on the **"🧠 Agent Assistant"** tab (4th tab)

### 2. **Select Your Agent Role**
- Use the **"Choose an agent role"** dropdown in the right sidebar
- Select from: Product Owner, Developer, or QA Tester
- View the role description that appears below the dropdown

### 3. **Choose Interaction Type**
- **Analysis:** Get insights and analysis on requirements or features
- **Creation:** Help with creating new PBIs, stories, or technical designs
- **Review:** Review existing work items or implementation approaches
- **Planning:** Strategic planning and roadmap guidance

---

## Agent Capabilities

### 🎯 **Product Owner Agent**

**Specializes in:**
- 📋 User story creation and refinement
- 💰 Business value assessment
- 🎯 Stakeholder communication
- 🗓️ Product roadmap planning
- ✅ Acceptance criteria definition
- ⚖️ Priority and effort estimation

**Available Tools:**
- `analyze_business_value` - Assess business impact and ROI
- `refine_user_story` - Structure stories using "As a..., I want..., So that..." format
- `create_acceptance_criteria` - Generate Given/When/Then acceptance criteria
- `prioritize_backlog` - Provide prioritization recommendations
- `validate_requirements` - Ensure requirements are complete and testable

**Best Used For:**
- Refining requirement descriptions into proper user stories
- Assessing business value and priority of features
- Creating comprehensive acceptance criteria
- Planning product roadmap and backlog prioritization

### 🛠️ **Developer Agent**

**Specializes in:**
- 🏗️ Technical solution design
- 📐 Code architecture and patterns
- 🔌 API design and implementation
- 🗃️ Database schema design
- ⚡ Performance optimization
- 🔒 Security implementation

**Available Tools:**
- `analyze_technical_complexity` - Assess implementation challenges
- `design_technical_solution` - Create technical implementation approaches
- `create_api_specification` - Design RESTful API endpoints
- `estimate_development_effort` - Provide effort estimates based on complexity
- `identify_dependencies` - Find technical dependencies and blockers
- `review_code_quality` - Evaluate approaches for quality and maintainability

**Best Used For:**
- Analyzing technical feasibility of requirements
- Designing implementation strategies for new features
- Creating API specifications and data models
- Identifying technical risks and dependencies

### 🧪 **QA Tester Agent**

**Specializes in:**
- 🧪 Test case design and execution
- 🤖 Test automation strategies
- ✅ Quality assurance processes
- 🐛 Bug identification and reporting
- 📊 Performance and security testing
- 👥 User acceptance testing

**Available Tools:**
- `create_test_plan` - Develop comprehensive test strategies
- `design_test_cases` - Create positive, negative, and edge case tests
- `validate_api_endpoints` - Design API testing approaches
- `analyze_risk_areas` - Identify high-risk areas requiring thorough testing
- `create_automation_strategy` - Plan automated testing implementation
- `evaluate_test_coverage` - Assess coverage gaps and requirements
- `validate_user_experience` - Evaluate UX and usability aspects

**Best Used For:**
- Creating comprehensive test plans for new features
- Designing test cases and validation scenarios
- Identifying quality risks and testing requirements
- Planning test automation strategies

---

## Usage Examples

### Example 1: Product Owner Analysis

**User Input:** "I need to add a user authentication system to our application"

**Product Owner Response:**
- Refines into proper user story format
- Identifies key user personas (admin, end-user, guest)
- Suggests acceptance criteria covering login, logout, password reset
- Assesses business value and security implications
- Recommends prioritization based on user needs

### Example 2: Developer Technical Analysis

**User Input:** "How should I implement real-time notifications for our Streamlit app?"

**Developer Response:**
- Analyzes technical approaches (WebSockets, Server-Sent Events, polling)
- Considers FastAPI backend integration patterns
- Suggests data models for notification storage
- Identifies performance and scalability considerations
- Recommends implementation strategy following project patterns

### Example 3: QA Testing Strategy

**User Input:** "What testing should I plan for a new PBI creation workflow?"

**QA Tester Response:**
- Creates comprehensive test plan covering UI, API, and integration testing
- Designs test cases for positive/negative scenarios
- Identifies risk areas (Azure API failures, validation errors)
- Suggests automation strategy using pytest framework
- Plans user acceptance testing scenarios

---

## Using the Interface

### **Basic Interaction Flow:**

1. **Select Role** → Choose Product Owner, Developer, or QA Tester
2. **Enter Question** → Describe your requirement or question
3. **Add Context** (Optional) → Provide business or technical context
4. **Get Response** → Receive role-specific analysis and recommendations

### **Response Sections:**

- **📝 Analysis:** Detailed analysis from the agent's perspective
- **🎯 Recommendations:** Actionable recommendations and next steps
- **🔧 Analysis Tools Used:** Shows which specialized tools were used
- **❓ Follow-up Questions:** Suggested questions to consider further

### **Optional Context Fields:**

- **Business Context:** Business goals, user needs, market requirements
- **Technical Context:** Current tech stack, constraints, dependencies

---

## Integration with PBI Creation

### **Workflow Integration:**

1. **Start with Agent Analysis** → Get role-specific insights on your requirement
2. **Refine Requirements** → Use agent recommendations to improve your PBI description
3. **Create PBI** → Use the refined information in the main PBI creation tabs
4. **Validate Approach** → Switch agent roles to get different perspectives

### **Cross-Role Validation:**

- Start with **Product Owner** for business analysis
- Switch to **Developer** for technical feasibility
- Finish with **QA Tester** for testing strategy
- Create well-rounded PBI with all perspectives considered

---

## Technical Implementation

### **Backend Architecture:**

```
config/agent_roles.py          # Role definitions and prompts
backend/agent_service.py       # Service for role-based interactions
backend/main.py                # Agent API endpoints
frontend/streamlit_app.py      # Agent UI interface
```

### **API Endpoints:**

- `GET /api/agent/roles` - Get available agent roles
- `POST /api/agent/interact` - Interact with specific agent role
- `POST /api/agent/generate-prompt` - Generate role-specific prompts
- `POST /api/agent/execute-tool` - Execute specific agent tools

### **Key Models:**

```python
class AgentRequest:
    role: str                    # agent role (product_owner, developer, tester)
    user_input: str              # user's question or requirement
    interaction_type: str        # analysis, creation, review, planning
    context: Dict               # optional business/technical context
    pbi_data: Dict              # optional existing PBI data

class AgentResponse:
    role: str                   # agent role used
    response: str               # main analysis response
    recommendations: List[str]   # actionable recommendations
    tools_used: List[str]       # tools used in analysis
    follow_up_questions: List[str]  # suggested follow-up questions
    success: bool               # operation success status
```

---

## Best Practices

### **For Product Owners:**
- Use the Product Owner agent to validate business value and user stories
- Leverage acceptance criteria generation for comprehensive PBIs
- Get prioritization recommendations based on business impact

### **For Developers:**
- Start with technical complexity analysis before committing to timelines
- Use API specification tools for consistent design patterns
- Validate implementation approaches against current architecture

### **For QA Testers:**
- Create test plans early in the PBI planning process
- Use risk analysis to focus testing efforts effectively
- Plan automation strategy alongside development work

### **For Team Collaboration:**
- Use different agent perspectives to validate approaches
- Share agent responses in team discussions for alignment
- Combine insights from multiple roles for comprehensive PBI creation

---

## Troubleshooting

### **Common Issues:**

**"Failed to load agent roles"**
- Ensure backend is running on localhost:8000
- Check API connectivity in the System Status sidebar

**"Agent interaction failed"**
- Verify your input contains sufficient detail
- Check that the selected role is valid
- Try refreshing the page and retrying

**"No response from agent"**
- Ensure you've entered a question in the text area
- Select a valid agent role before submitting
- Check backend logs for error details

### **Getting Support:**
- Check the System Status sidebar for service connectivity
- Review browser developer console for frontend errors
- Check FastAPI backend logs for detailed error messages

---

## Future Enhancements

### **Planned Features:**
- **Integration with Real AI Services** - Connect to Azure OpenAI or other AI providers
- **Agent Memory** - Agents remember previous interactions within a session
- **Custom Agent Configuration** - Allow teams to customize agent behaviors
- **Multi-Agent Collaboration** - Agents can consult each other for comprehensive analysis
- **Template Libraries** - Pre-built templates for common scenarios

### **Advanced Capabilities:**
- **PBI Auto-Generation** - Agents can directly create PBIs from analysis
- **Workflow Integration** - Agents guide users through complete PBI creation workflows
- **Quality Gates** - Agents validate PBIs before creation in Azure DevOps
- **Analytics Dashboard** - Track agent usage and effectiveness

---

**Need Help?**

For questions about using the Agent Roles feature, please:
1. Check this documentation first
2. Review the System Status in the application sidebar
3. Consult the main APPLICATION_FLOW.md documentation
4. Contact your development team for technical support

*This feature is designed to enhance your PBI creation workflow with intelligent, role-specific assistance. Experiment with different agent perspectives to get the most comprehensive insights for your requirements!*