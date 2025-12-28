# Agile Work Item Creation
## Structured Templates & Best Practices Guide

---

## Executive Summary

This guide provides comprehensive best practices for creating structured work item templates in Agile environments. Well-defined work items are the foundation of successful Agile delivery, enabling clear communication, accurate estimation, and efficient execution. These templates are designed to work across popular platforms including Jira, Azure DevOps, and other Agile management tools.

---

## Work Item Hierarchy

Understanding the relationship between different work item types is essential for effective backlog management. The standard Agile hierarchy follows this structure:

| Level | Work Item Type | Timeframe |
|-------|----------------|-----------|
| Strategic | Theme / Initiative | Quarters to Years |
| Portfolio | Epic | 2-6 Months (Multiple Sprints) |
| Program | Feature | 1-3 Sprints |
| Team | User Story / Bug | Single Sprint |
| Execution | Task / Sub-task | Hours to Days |

---

## The INVEST Framework

All user stories should follow the INVEST criteria to ensure they are well-structured, actionable, and deliverable:

1. **Independent:** Stories should be self-contained and completable without dependencies on other stories
2. **Negotiable:** Details are open to conversation between stakeholders and the team
3. **Valuable:** Each story must deliver clear value to the customer or end-user
4. **Estimable:** The team should be able to estimate the complexity or effort required
5. **Small:** Stories should be sized to fit within a single sprint
6. **Testable:** Clear acceptance criteria must define when the story is complete

---

## User Story Template

User stories capture requirements from the end-user perspective, providing context and value to the development team.

### Standard Format (Connextra Template)

> **As a** [type of user], **I want to** [perform some action] **so that** [I can achieve some goal/benefit]

### Required Fields

| Field | Description & Guidelines |
|-------|--------------------------|
| **Title** | Short, descriptive summary (50-80 characters). Should convey the user goal. |
| **Description** | Full user story statement using the "As a... I want... So that..." format. |
| **Acceptance Criteria** | 3-7 specific, testable conditions using Given/When/Then or checklist format. |
| **Story Points** | Relative complexity estimate using Fibonacci (1, 2, 3, 5, 8, 13) or T-shirt sizes. |
| **Priority** | Business priority (Critical, High, Medium, Low) based on value and urgency. |
| **Epic Link** | Parent epic this story contributes to for traceability. |

### User Story Example

```
Title: Password reset via email notification

Description: As a registered user, I want to reset my password via email 
so that I can regain access to my account if I forget my credentials.

Acceptance Criteria:
• Given I am on the login page, When I click "Forgot Password", Then I see the reset form
• Given I enter a valid email, When I submit, Then I receive a reset link within 2 minutes
• Given the reset link is clicked, When I enter a new password, Then my password is updated

Story Points: 5
Priority: High
Epic: User Authentication Improvements
```

---

## Acceptance Criteria Formats

Acceptance criteria define the specific conditions that must be met for a story to be considered complete. Choose the format that best fits your team's needs.

### Format 1: Given/When/Then (BDD)

Best for behavior-driven scenarios and automated testing:

```
Given [precondition/context]
When [action taken]
Then [expected result]
```

**Example:**
```
Given I am a logged-in customer with items in my cart
When I click the "Checkout" button
Then I am redirected to the payment page with my cart items displayed
```

### Format 2: Checklist

Best for straightforward verification and compliance scenarios:

- [ ] User can access the feature from the main navigation
- [ ] Data is validated before submission
- [ ] Success message is displayed after completion
- [ ] Error states are handled gracefully

### Acceptance Criteria Best Practices

- **Be specific and testable:** Each criterion should have a clear pass/fail outcome
- **Keep it concise:** Aim for 3-7 criteria per story; more suggests the story should be split
- **Focus on outcomes:** Describe what happens, not how it's implemented
- **Include edge cases:** Cover error handling and boundary conditions
- **Write collaboratively:** Product owner, developers, and testers should all contribute

---

## Epic Template

Epics are large bodies of work that span multiple sprints and contain multiple user stories. They represent significant business initiatives.

### Epic Structure

| Section | Content Guidelines |
|---------|-------------------|
| **Epic Name** | Clear, outcome-focused name understandable by stakeholders |
| **Introduction** | The "why" and "what" — business context and objectives |
| **Hypothesis** | "We believe [this capability] will result in [this outcome]..." |
| **Scope** | What's included and explicitly excluded from this epic |
| **Success Metrics** | KPIs that will measure whether the epic achieved its goals |
| **Acceptance Criteria** | High-level conditions for epic completion |
| **Target Timeline** | Expected completion (2-6 months typical) |

### Epic Template Example

```
Epic Name: Mobile Payment Integration

Introduction:
Enable customers to complete purchases using mobile payment methods 
(Apple Pay, Google Pay) to reduce checkout friction and increase conversion rates.

Hypothesis:
We believe that adding mobile payment options will result in a 15% increase 
in mobile checkout completion rates and reduce cart abandonment by 20%.

Scope:
IN SCOPE:
• Apple Pay integration for iOS app and mobile web
• Google Pay integration for Android app and mobile web
• Payment confirmation and receipt generation

OUT OF SCOPE:
• Samsung Pay (future phase)
• Cryptocurrency payments
• Buy Now Pay Later integrations

Success Metrics:
• Mobile checkout completion rate increases from 65% to 80%
• Cart abandonment decreases by 20%
• Average checkout time reduced by 30 seconds

Target Timeline: Q2 2025 (12 weeks)
```

### Epic Sizing Guidelines

1. Ideal epic duration: 2-6 months or 6-12 sprints
2. Should contain 8-15 user stories
3. Epics exceeding 6 months should be split into sequential epics
4. Each PI/iteration should show meaningful progress

---

## Bug/Defect Template

Bug reports should provide all information needed to reproduce, understand, and fix the defect efficiently.

### Required Bug Fields

| Field | Description |
|-------|-------------|
| **Title** | Clear summary: [Component] - [Issue] - [Context] |
| **Steps to Reproduce** | Numbered, specific steps to reliably reproduce the issue |
| **Expected Behavior** | What should happen according to requirements |
| **Actual Behavior** | What actually happens (include error messages) |
| **Environment** | Browser, OS, device, build version, environment (dev/staging/prod) |
| **Severity** | Critical (system down), High (major feature broken), Medium, Low |
| **Priority** | Business priority for fixing (may differ from severity) |
| **Attachments** | Screenshots, screen recordings, console logs |

### Severity Definitions

| Severity | Definition | Example |
|----------|------------|---------|
| **Critical** | System unusable, no workaround, data loss | Application crashes on startup |
| **High** | Major feature broken, difficult workaround | Cannot complete checkout |
| **Medium** | Feature impaired, workaround exists | Search filters not working |
| **Low** | Minor issue, cosmetic, easy workaround | Typo in error message |

### Bug Report Example

```
Title: Checkout - 500 Error when clicking Confirm Order button

Steps to Reproduce:
1. Add any item to cart
2. Proceed to checkout
3. Enter valid payment details
4. Click "Confirm Order"

Expected Behavior:
Order confirmation page displays with order number

Actual Behavior:
500 Internal Server Error is displayed
Console shows: "TypeError: Cannot read property 'id' of undefined"

Environment:
• Browser: Chrome 120.0.6099.109
• OS: Windows 11
• Environment: Production
• Build: v2.4.1
• User Account: test.user@example.com

Severity: Critical
Priority: P1

Attachments:
• screenshot_error.png
• console_log.txt
```

---

## Spike Template

Spikes are time-boxed research activities used to reduce uncertainty, explore technical approaches, or gather information needed for accurate estimation.

### Types of Spikes

- **Technical Spike:** Explore technology options, validate architecture, or investigate integration approaches
- **Functional Spike:** Clarify requirements, prototype user interactions, or validate business assumptions

### Spike Structure

| Field | Description |
|-------|-------------|
| **Title** | SPIKE: [Topic/Question to Answer] |
| **Question(s)** | Specific questions the spike intends to answer |
| **Approach** | How the team will find answers (prototype, research, PoC, etc.) |
| **Time Box** | Maximum hours/days allocated (typically 1-3 days) |
| **Acceptance Criteria** | What defines the spike as complete (decision made, report delivered) |
| **Expected Output** | Documentation, prototype, recommendation, or architectural decision |

### Spike Template Example

```
Title: SPIKE: Evaluate real-time notification technologies

Questions to Answer:
1. Which technology best supports our scale requirements (100K concurrent users)?
2. What are the cost implications of each option?
3. How does each integrate with our existing AWS infrastructure?

Approach:
• Research WebSocket, Server-Sent Events, and Firebase Cloud Messaging
• Build minimal PoC for top 2 candidates
• Load test with simulated traffic
• Document findings and recommendation

Time Box: 3 days (24 hours)

Acceptance Criteria:
• Comparison matrix completed for all 3 technologies
• PoC demonstrates basic pub/sub functionality
• Load test results documented
• Team recommendation with justification

Expected Output:
• Technical decision document
• PoC code repository
• Presentation for team review
```

### Spike Best Practices

1. Always time-box spikes to prevent scope creep
2. Focus on answering a single, specific question
3. Document findings even if the time box expires
4. Use spikes sparingly — overuse extends time to value
5. Make spike outputs demonstrable to the team
6. Don't plan the spike and resulting work in the same sprint (unless very small)

---

## Task/Sub-task Template

Tasks break down user stories into specific, actionable work items. They represent the technical execution required to complete a story.

### Task Fields

| Field | Description |
|-------|-------------|
| **Title** | Action-oriented description starting with a verb |
| **Description** | Technical details, implementation notes, or requirements |
| **Parent Story** | Link to the user story this task supports |
| **Estimated Hours** | Time estimate (typically 1-8 hours; >8 hours suggests splitting) |
| **Remaining Work** | Hours remaining (updated daily for burndown tracking) |
| **Assignee** | Team member responsible for completing the task |

### Common Task Types

| Type | Example |
|------|---------|
| **Development** | "Implement password reset API endpoint" |
| **Testing** | "Write unit tests for password validation" |
| **Design** | "Create wireframes for reset flow" |
| **Documentation** | "Update API documentation" |
| **DevOps** | "Configure email service in staging" |
| **Code Review** | "Review PR for authentication module" |

### Task Best Practices

1. **Start with a verb:** Create, Implement, Configure, Write, Update, Fix
2. **Keep tasks small:** 1-8 hours; split larger tasks
3. **One assignee per task:** Promotes accountability
4. **Update remaining work daily:** Enables accurate burndown charts
5. **Link to parent story:** Maintains traceability

---

## Definition of Done (DoD)

The Definition of Done is a shared checklist that must be met before any work item can be considered complete. It ensures consistent quality across all deliverables.

### Story-Level Definition of Done

- [ ] All acceptance criteria have been met and verified
- [ ] Code has been peer reviewed and approved
- [ ] Unit tests written and passing with adequate coverage (≥80%)
- [ ] Integration tests passing in CI/CD pipeline
- [ ] No critical or high-severity bugs outstanding
- [ ] Documentation updated (API docs, user guides as needed)
- [ ] Feature deployed to staging environment
- [ ] Cross-browser/device testing completed (if applicable)
- [ ] Accessibility requirements met (WCAG 2.1 AA)
- [ ] Product Owner has accepted the story

### Sprint-Level Definition of Done

- [ ] All committed stories meet story-level DoD
- [ ] Sprint increment is potentially shippable
- [ ] Sprint retrospective completed
- [ ] Sprint review/demo conducted
- [ ] Backlog refined for next sprint

### Epic-Level Definition of Done

- [ ] All child stories completed and meet DoD
- [ ] Success metrics measured and documented
- [ ] Stakeholder sign-off obtained
- [ ] Release documentation complete
- [ ] Post-release monitoring in place

### Key Principles

1. **Transparency:** Everyone understands what "done" means
2. **Consistency:** Applied uniformly across all stories
3. **Quality:** Ensures releasable increment every sprint
4. **Evolution:** Review and improve the DoD during retrospectives
5. **Ownership:** The team collectively owns and enforces the DoD

---

## Quick Reference Card

| Work Item | Key Format | Must Include |
|-----------|------------|--------------|
| **User Story** | As a... I want... So that... | Acceptance Criteria, Story Points |
| **Epic** | Hypothesis + Scope + Metrics | Success Criteria, Timeline |
| **Bug** | Steps + Expected + Actual | Environment, Severity, Screenshots |
| **Spike** | Question + Approach + Output | Time Box, Expected Deliverable |
| **Task** | Verb + Object + Context | Parent Story, Hour Estimate |

---

## Template Checklist

Use this checklist when creating work items:

### User Story Checklist
- [ ] Follows "As a... I want... So that..." format
- [ ] Has 3-7 testable acceptance criteria
- [ ] Sized to complete in one sprint
- [ ] Linked to parent epic
- [ ] Estimated with story points
- [ ] Meets INVEST criteria

### Bug Report Checklist
- [ ] Has clear, descriptive title
- [ ] Steps to reproduce are numbered and specific
- [ ] Expected vs. actual behavior documented
- [ ] Environment details included
- [ ] Severity and priority assigned
- [ ] Screenshots/logs attached

### Spike Checklist
- [ ] Specific question(s) defined
- [ ] Approach documented
- [ ] Time box set (and respected)
- [ ] Expected output defined
- [ ] Results will be demonstrable

---

## Platform-Specific Notes

### Jira
- Use "Story" issue type for user stories
- Configure custom fields for acceptance criteria
- Use "Epic Link" field for hierarchy
- Labels and components for categorization

### Azure DevOps
- Agile process: User Story, Bug, Task, Epic, Feature
- Scrum process: Product Backlog Item, Bug, Task, Epic, Feature
- Use "Acceptance Criteria" field (HTML supported)
- Area Paths for team assignment

### GitHub Issues
- Use issue templates for consistency
- Labels for work item types
- Milestones for sprints/releases
- Projects for kanban boards

---

*Document Version: 1.0*  
*Last Updated: December 2024*
