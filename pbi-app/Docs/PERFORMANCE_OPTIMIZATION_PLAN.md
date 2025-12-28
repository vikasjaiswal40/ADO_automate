# Performance Optimization Plan: Reducing AI API Calls

## Executive Summary

The application is making **excessive AI calls** when generating work items, especially for Epics. This plan outlines how to reduce AI calls from up to **8 calls per request** down to **1 call per request**.

---

## Current State Analysis

### AI Call Flow Diagram

```
User Submits Form (Epic)
         │
         ▼
┌────────────────────────┐
│  AI CALL #1            │  ← Generate Epic with dependencies
│  transform_work_item() │
└──────────┬─────────────┘
           │
           ▼
    Dependencies Found (5 items)
           │
    ┌──────┴──────┐
    │  RECURSIVE  │
    │    LOOP     │
    └──────┬──────┘
           │
    ┌──────┴──────────────────────────────────────────┐
    │                                                  │
    ▼                    ▼                    ▼        │
┌──────────┐      ┌──────────┐      ┌──────────┐      │
│ AI CALL  │      │ AI CALL  │      │ AI CALL  │ ...  │
│    #2    │      │    #3    │      │    #4    │      │
│ Child 1  │      │ Child 2  │      │ Child 3  │      │
└──────────┘      └──────────┘      └──────────┘      │
                                                       │
                              ... up to AI CALL #6-8 ──┘
```

### Problematic Code Location

**File:** `pbi_frontend/services/work_item_transformer_service.py`
**Lines:** 121-144

```python
# RECURSIVE GENERATION FOR EPICS
if request.work_item_type == "Epic" and ai_response.dependencies:
    for dep in ai_response.dependencies:
        # Each iteration = 1 additional AI API call
        child_result = self.transform_work_item(child_request)  # ← PROBLEM
        ai_response.child_items.append(child_result.aiResponse)
```

### Current AI Call Count by Work Item Type

| Work Item Type | AI Calls | Cost Impact |
|----------------|----------|-------------|
| PBI            | 1        | Low         |
| Task           | 1        | Low         |
| Bug            | 1        | Low         |
| Feature        | 1        | Low         |
| **Epic**       | **1 + N** (N=3-7) | **High** |

**Worst Case for Epic:** 8 AI calls (1 Epic + 7 child items)

---

## Frontend Display Analysis

The frontend (`transform.html`) displays:

### For Main Work Item:
- Title
- Description
- Acceptance Criteria (list)

### For Child Items (Epic only):
- Title
- Description (truncated to 2 lines)
- Work Item Type badge

**Key Insight:** The child items displayed on the frontend are **summary cards** - they don't need the full AI-generated acceptance criteria, business justification, or technical details that the recursive calls are generating.

---

## Proposed Solution

### Option 1: Single AI Call with Complete Child Items (Recommended)

**Approach:** Modify the AI prompt to generate complete child items in a single call.

**Changes Required:**
1. Update `_build_refined_prompt()` to request full child item details
2. Update JSON schema to include child items with acceptance criteria
3. Remove recursive `transform_work_item()` calls
4. Parse child items directly from initial AI response

**AI Calls After:** 1 (regardless of work item type)

**Prompt Enhancement:**
```python
if work_item_type == "Epic":
    prompt += """
4. For EPIC work items, generate 3-5 complete child PBIs:
   - Each child must include: title, description, acceptanceCriteria (3-5 items)
   - Format as full work items, not just summaries
   - Include in 'child_items' array in the response
"""
```

**JSON Schema Change:**
```json
{
  "workItemType": "Epic",
  "title": "...",
  "description": "...",
  "acceptanceCriteria": [...],
  "child_items": [
    {
      "workItemType": "PBI",
      "title": "...",
      "description": "...",
      "acceptanceCriteria": ["...", "...", "..."]
    }
  ]
}
```

### Option 2: Remove Child Item Generation Entirely

**Approach:** Only generate the Epic itself. Let users create child items separately.

**Changes Required:**
1. Remove recursive generation code (lines 121-144)
2. Keep dependencies as suggestions only (not generated)
3. Update frontend to show dependencies as "suggested" items

**AI Calls After:** 1

**Trade-off:** Users lose automatic child item generation but gain faster response times.

### Option 3: Lazy Loading / On-Demand Generation

**Approach:** Generate child items only when user clicks "Expand" or "Generate Details".

**Changes Required:**
1. Remove recursive generation
2. Add new AJAX endpoint for generating individual child items
3. Add "Generate Details" button per child item in UI
4. Generate on-demand when user requests

**AI Calls After:** 1 initially, then 1 per child item on-demand

**Trade-off:** More complex UI, but user controls when AI is called.

---

## Recommended Implementation: Option 1

### Step-by-Step Implementation Plan

#### Step 1: Update AI Prompt for Complete Child Items
- Modify `_build_refined_prompt()` method
- Add child item schema to JSON output format
- Request acceptance criteria for each child

#### Step 2: Update Response Models
- Modify `WorkItemAIResponse` to include complete child items
- Update `DependentItem` or create new `ChildWorkItem` model

#### Step 3: Remove Recursive Generation
- Remove lines 121-144 in `work_item_transformer_service.py`
- Parse child items directly from AI response

#### Step 4: Update Frontend Template
- Ensure `transform.html` can display child item acceptance criteria
- Add expandable sections for child item details

#### Step 5: Testing
- Test Epic generation (should be 1 AI call)
- Test PBI/Task/Bug generation (should remain 1 AI call)
- Verify child items have complete data

---

## Expected Results

### Before Optimization

| Metric | Value |
|--------|-------|
| Epic Generation Time | 15-30 seconds |
| AI Calls per Epic | 4-8 |
| AI Calls per PBI | 1 |
| Cost per Epic | 4-8x token cost |

### After Optimization

| Metric | Value |
|--------|-------|
| Epic Generation Time | 3-5 seconds |
| AI Calls per Epic | **1** |
| AI Calls per PBI | 1 |
| Cost per Epic | **1x token cost** |

### Performance Improvement

- **Time Reduction:** 70-85% faster for Epics
- **Cost Reduction:** 75-87% lower AI API costs for Epics
- **Latency Improvement:** Eliminates serial child generation delay

---

## Risk Assessment

| Risk | Mitigation |
|------|------------|
| Larger single prompt may exceed token limits | Limit child items to 5, request concise format |
| AI may generate lower quality child items | Test and tune prompt for quality |
| Breaking change to response format | Version the API, update frontend simultaneously |

---

## Implementation Priority

1. **High Priority:** Implement Option 1 (single AI call)
2. **Medium Priority:** Add response caching for repeated requests
3. **Low Priority:** Add lazy loading for advanced use cases

---

## Files to Modify

| File | Changes |
|------|---------|
| `work_item_transformer_service.py` | Update prompt, remove recursion, parse child items |
| `azure_ai_service.py` | No changes needed |
| `transform.html` | Optional: Add child item detail expansion |
| `views.py` | No changes needed |

---

## Conclusion

By implementing **Option 1 (Single AI Call)**, we can reduce Epic generation from **8 AI calls to 1 AI call**, resulting in:
- **85% reduction in API costs** for Epic work items
- **80% faster response times** for Epic generation
- **Better user experience** with single loading state

This is a high-impact, low-risk optimization that should be prioritized.

---

## Hierarchy-Based Generation Plan

### Overview

This section outlines a plan to implement **proper Azure DevOps work item hierarchy** for child item generation. The current implementation generates PBIs for all Epic dependencies, but the proper hierarchy should be:

```
Epic
 └── Features (3-5)
      └── PBIs (2-4 per Feature)
           └── Tasks (optional)
```

### Current vs. Proposed Hierarchy

| Selection | Current Behavior | Proposed Behavior |
|-----------|------------------|-------------------|
| **Epic** | Generates PBIs directly | Generate **Epic → Features → PBIs** (full hierarchy) |
| **Feature** | No children generated | Generate **Feature → PBIs** |
| **PBI** | No children | No children (unchanged) |
| **Task** | No children | No children (unchanged) |
| **Bug** | No children | No children (unchanged) |

### Detailed Hierarchy Rules

#### Rule 1: Epic Selection → Generate Full Hierarchy (Epic → Features → PBIs)

When user selects **Epic**:
- Generate 1 **Epic** (parent)
- Generate 3-5 **Feature** work items as direct children of Epic
- For each Feature, generate 2-4 **PBIs** as children
- All items are linked in ADO hierarchy when pushed

```
User Input: "Build a customer loyalty program"
                    │
                    ▼
            ┌───────────────┐
            │     EPIC      │
            │ Customer      │
            │ Loyalty       │
            │ Program       │
            └───────┬───────┘
                    │
    ┌───────────────┼───────────────┐
    ▼               ▼               ▼
┌────────┐   ┌────────┐      ┌────────┐
│Feature │   │Feature │      │Feature │
│Points  │   │Rewards │      │Tier    │
│System  │   │Catalog │      │System  │
└───┬────┘   └───┬────┘      └───┬────┘
    │            │               │
    ▼            ▼               ▼
┌────────┐  ┌────────┐      ┌────────┐
│PBI:    │  │PBI:    │      │PBI:    │
│Earn    │  │Browse  │      │Bronze  │
│Points  │  │Rewards │      │Tier    │
├────────┤  ├────────┤      ├────────┤
│PBI:    │  │PBI:    │      │PBI:    │
│Redeem  │  │Redeem  │      │Silver  │
│Points  │  │Reward  │      │Tier    │
├────────┤  ├────────┤      ├────────┤
│PBI:    │  │PBI:    │      │PBI:    │
│View    │  │Wishlist│      │Gold    │
│Balance │  │        │      │Tier    │
└────────┘  └────────┘      └────────┘
```

**ADO Linking (Epic Flow):**
```
Epic (ID: 100)
 ├── Feature (ID: 101) [Parent: 100]
 │    ├── PBI (ID: 104) [Parent: 101]
 │    ├── PBI (ID: 105) [Parent: 101]
 │    └── PBI (ID: 106) [Parent: 101]
 ├── Feature (ID: 102) [Parent: 100]
 │    ├── PBI (ID: 107) [Parent: 102]
 │    └── PBI (ID: 108) [Parent: 102]
 └── Feature (ID: 103) [Parent: 100]
      ├── PBI (ID: 109) [Parent: 103]
      └── PBI (ID: 110) [Parent: 103]
```

#### Rule 2: Feature Selection → Generate Feature + PBIs

When user selects **Feature**:
- Generate 1 **Feature** (parent)
- Generate 2-4 **PBIs** as direct children of the Feature
- All items are linked in ADO hierarchy when pushed

```
User Input: "Implement user authentication"
                    │
                    ▼
            ┌───────────────┐
            │   FEATURE     │
            │    User       │
            │ Authentication│
            └───────┬───────┘
                    │
    ┌───────┬───────┼───────┬───────┐
    ▼       ▼       ▼       ▼       ▼
┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐
│ PBI: │ │ PBI: │ │ PBI: │ │ PBI: │
│Login │ │Passwd│ │OAuth │ │ 2FA  │
│ Page │ │Reset │ │Integ │ │Setup │
└──────┘ └──────┘ └──────┘ └──────┘
```

**ADO Linking (Feature Flow):**
```
Feature (ID: 200)
 ├── PBI (ID: 201) [Parent: 200]
 ├── PBI (ID: 202) [Parent: 200]
 ├── PBI (ID: 203) [Parent: 200]
 └── PBI (ID: 204) [Parent: 200]
```

---

### Implementation Plan

#### Phase 1: Update Data Models

**File:** `pbi_frontend/services/work_item_transformer_service.py`

**Changes Required:**

1. **Create new response models for hierarchy:**

```python
class ChildPBI(BaseModel):
    """Model for PBI child items."""
    title: str
    description: str
    acceptanceCriteria: List[str] = Field(default_factory=list)


class ChildFeature(BaseModel):
    """Model for Feature child items (generated for Epics).
    Each Feature contains its own child PBIs."""
    title: str
    description: str
    acceptanceCriteria: List[str] = Field(default_factory=list)
    child_pbis: List[ChildPBI] = Field(default_factory=list)  # PBIs under this Feature
```

2. **Update WorkItemAIResponse to support hierarchy:**

```python
class WorkItemAIResponse(BaseModel):
    workItemType: str
    title: str
    description: str
    acceptanceCriteria: List[str]

    # For EPIC: Contains Features, each Feature contains PBIs
    child_features: List[ChildFeature] = Field(default_factory=list)

    # For FEATURE: Contains PBIs directly
    child_pbis: List[ChildPBI] = Field(default_factory=list)

    # Deprecated (keep for backward compatibility)
    dependencies: List[DependentItem] = Field(default_factory=list)
    child_items: List["WorkItemAIResponse"] = Field(default_factory=list)
```

**Hierarchy Data Structure:**

```python
# EPIC Response Structure
{
    "workItemType": "Epic",
    "title": "Customer Loyalty Program",
    "child_features": [
        {
            "title": "Points System",
            "description": "...",
            "child_pbis": [
                {"title": "Earn Points", "description": "..."},
                {"title": "Redeem Points", "description": "..."}
            ]
        },
        {
            "title": "Rewards Catalog",
            "child_pbis": [...]
        }
    ]
}

# FEATURE Response Structure
{
    "workItemType": "Feature",
    "title": "User Authentication",
    "child_pbis": [
        {"title": "Login Page", "description": "..."},
        {"title": "Password Reset", "description": "..."}
    ]
}
```

---

#### Phase 2: Update AI Prompts

**Changes to `_build_refined_prompt()` method:**

**For Epic type (Full Hierarchy: Epic → Features → PBIs):**
```python
if work_item_type == "Epic":
    prompt += """
4. For EPIC work items, generate a COMPLETE HIERARCHY:

   a) Generate 3-5 FEATURE child items:
      - Each Feature represents a major deliverable within this Epic
      - Each Feature must include: title, description, acceptanceCriteria (2-3 items)
      - Features should be independent but collectively achieve the Epic goal

   b) For EACH Feature, generate 2-4 PBI child items:
      - Each PBI follows "As a [user], I want [goal] so that [benefit]" format
      - Each PBI includes: title, description, acceptanceCriteria (2-3 items)
      - PBIs should be INVEST-compliant

   Structure: Epic contains Features, each Feature contains PBIs.
   Include Features in 'child_features' array, with PBIs nested inside each Feature's 'child_pbis' array.
"""
```

**For Feature type (Feature → PBIs):**
```python
if work_item_type == "Feature":
    prompt += """
4. For FEATURE work items, generate 2-4 PBI child items:
   - Each PBI follows "As a [user], I want [goal] so that [benefit]" format
   - Each PBI includes: title, description, acceptanceCriteria (2-3 items)
   - PBIs should be INVEST-compliant (Independent, Negotiable, Valuable, Estimable, Small, Testable)
   - PBIs should collectively implement the Feature's functionality

   Include in 'child_pbis' array.
"""
```

---

#### Phase 3: Update JSON Schema

**Updated output format in prompt:**

**For EPIC (Full Hierarchy):**
```python
prompt += """
**Output Format** (respond with valid JSON only, no markdown):
{
  "workItemType": "Epic",
  "title": "<refined epic title>",
  "description": "<expanded description>",
  "acceptanceCriteria": ["<criterion 1>", "<criterion 2>", "..."],

  "child_features": [
    {
      "title": "<feature title>",
      "description": "<feature description>",
      "acceptanceCriteria": ["<criterion>", "..."],
      "child_pbis": [
        {
          "title": "<PBI title - user story format>",
          "description": "<PBI description>",
          "acceptanceCriteria": ["<criterion>", "..."]
        },
        {
          "title": "<PBI title>",
          "description": "<PBI description>",
          "acceptanceCriteria": ["<criterion>", "..."]
        }
      ]
    },
    {
      "title": "<another feature>",
      "description": "...",
      "acceptanceCriteria": [...],
      "child_pbis": [...]
    }
  ]
}
"""
```

**For FEATURE:**
```python
prompt += """
**Output Format** (respond with valid JSON only, no markdown):
{
  "workItemType": "Feature",
  "title": "<refined feature title>",
  "description": "<expanded description>",
  "acceptanceCriteria": ["<criterion 1>", "<criterion 2>", "..."],

  "child_pbis": [
    {
      "title": "<PBI title - user story format>",
      "description": "<PBI description>",
      "acceptanceCriteria": ["<criterion>", "..."]
    },
    {
      "title": "<PBI title>",
      "description": "<PBI description>",
      "acceptanceCriteria": ["<criterion>", "..."]
    }
  ]
}
"""
```

**For PBI/Task/Bug (No children):**
```python
prompt += """
**Output Format** (respond with valid JSON only, no markdown):
{
  "workItemType": "<PBI | Task | Bug>",
  "title": "<refined title>",
  "description": "<expanded description>",
  "acceptanceCriteria": ["<criterion 1>", "<criterion 2>", "..."]
}
"""
```

---

#### Phase 4: Update Generation Logic

**Replace recursive generation (lines 121-144) with hierarchy-aware logic:**

```python
# HIERARCHY-BASED GENERATION
if request.work_item_type == "Epic":
    # Epic generates Features (already in single AI call - no recursion needed)
    logger.info(f"Epic '{ai_response.title}' has {len(ai_response.child_features)} child features")
    # child_features already populated from AI response

elif request.work_item_type == "Feature":
    # Feature generates Related Features + PBIs (already in single AI call)
    logger.info(f"Feature '{ai_response.title}' has:")
    logger.info(f"  - {len(ai_response.related_features)} related features")
    logger.info(f"  - {len(ai_response.child_pbis)} child PBIs")
    # Both arrays already populated from AI response
```

**Key Insight:** With proper prompt engineering, the AI can generate all hierarchy items in a **single API call**, maintaining the performance optimization goal of 1 call per request.

---

#### Phase 5: Update Frontend Templates

**File:** `pbi_frontend/templates/pbi_frontend/transform.html`

**Changes Required:**

1. **Add conditional rendering for Epic hierarchy (Epic → Features → PBIs):**

```html
<!-- For Epics: Show Full Hierarchy -->
{% if ai_response.workItemType == "Epic" and ai_response.child_features %}
<div class="hierarchy-section">
    <h4>Generated Hierarchy</h4>
    <p class="hierarchy-summary">
        {{ ai_response.child_features|length }} Features,
        {% with total_pbis=0 %}
        {% for f in ai_response.child_features %}{% with total_pbis=total_pbis|add:f.child_pbis|length %}{% endwith %}{% endfor %}
        {{ total_pbis }} PBIs
        {% endwith %}
    </p>

    {% for feature in ai_response.child_features %}
    <div class="work-item-card feature-card">
        <div class="card-header">
            <span class="badge badge-feature">Feature</span>
            <h5>{{ feature.title }}</h5>
        </div>
        <p>{{ feature.description|truncatewords:30 }}</p>

        <!-- Nested PBIs under this Feature -->
        {% if feature.child_pbis %}
        <div class="nested-pbis">
            <h6>PBIs ({{ feature.child_pbis|length }})</h6>
            {% for pbi in feature.child_pbis %}
            <div class="work-item-card pbi-card nested">
                <span class="badge badge-pbi">PBI</span>
                <strong>{{ pbi.title }}</strong>
                <p>{{ pbi.description|truncatewords:20 }}</p>
                <details>
                    <summary>Acceptance Criteria ({{ pbi.acceptanceCriteria|length }})</summary>
                    <ul>
                    {% for criterion in pbi.acceptanceCriteria %}
                        <li>{{ criterion }}</li>
                    {% endfor %}
                    </ul>
                </details>
            </div>
            {% endfor %}
        </div>
        {% endif %}
    </div>
    {% endfor %}
</div>
{% endif %}

<!-- For Features: Show Feature → PBIs -->
{% if ai_response.workItemType == "Feature" and ai_response.child_pbis %}
<div class="hierarchy-section">
    <h4>Generated PBIs ({{ ai_response.child_pbis|length }})</h4>

    {% for pbi in ai_response.child_pbis %}
    <div class="work-item-card pbi-card">
        <span class="badge badge-pbi">PBI</span>
        <h5>{{ pbi.title }}</h5>
        <p>{{ pbi.description|truncatewords:30 }}</p>
        <details>
            <summary>Acceptance Criteria ({{ pbi.acceptanceCriteria|length }})</summary>
            <ul>
            {% for criterion in pbi.acceptanceCriteria %}
                <li>{{ criterion }}</li>
            {% endfor %}
            </ul>
        </details>
    </div>
    {% endfor %}
</div>
{% endif %}
```

2. **Add CSS for hierarchy display:**

```css
/* Badges */
.badge-epic { background-color: #ff6b35; }     /* Orange */
.badge-feature { background-color: #6f42c1; }  /* Purple */
.badge-pbi { background-color: #17a2b8; }      /* Cyan */

/* Cards */
.hierarchy-section {
    margin-top: 20px;
    padding: 15px;
    background: #f8f9fa;
    border-radius: 8px;
}

.feature-card {
    border-left: 4px solid #6f42c1;
    margin-bottom: 15px;
    padding: 15px;
    background: white;
}

.pbi-card {
    border-left: 4px solid #17a2b8;
    margin-bottom: 10px;
    padding: 12px;
    background: white;
}

.pbi-card.nested {
    margin-left: 20px;
    background: #f8f9fa;
}

.nested-pbis {
    margin-top: 15px;
    padding-left: 10px;
    border-left: 2px dashed #dee2e6;
}

.hierarchy-summary {
    color: #6c757d;
    font-size: 0.9em;
    margin-bottom: 15px;
}
```

3. **Visual hierarchy indicator:**

```
┌─────────────────────────────────────────────┐
│ EPIC: Customer Loyalty Program              │
├─────────────────────────────────────────────┤
│                                             │
│  ┌─ Feature: Points System ───────────────┐ │
│  │                                        │ │
│  │   ├─ PBI: Earn Points                  │ │
│  │   ├─ PBI: Redeem Points                │ │
│  │   └─ PBI: View Balance                 │ │
│  └────────────────────────────────────────┘ │
│                                             │
│  ┌─ Feature: Rewards Catalog ─────────────┐ │
│  │                                        │ │
│  │   ├─ PBI: Browse Rewards               │ │
│  │   └─ PBI: Redeem Reward                │ │
│  └────────────────────────────────────────┘ │
│                                             │
└─────────────────────────────────────────────┘
```

---

#### Phase 6: Update ADO Integration for Hierarchy

**File:** `pbi_frontend/services/ado_service.py`

**Changes Required for Push to Azure DevOps:**

1. **Create hierarchical work items with proper linking:**

```python
def create_epic_with_hierarchy(self, epic_data: dict) -> dict:
    """
    Create Epic with full hierarchy: Epic → Features → PBIs
    All items are linked using parent-child relationships.

    Returns dict with all created work item IDs.
    """
    created_items = {
        'epic': None,
        'features': [],
        'pbis': []
    }

    # Step 1: Create the Epic (no parent)
    epic_result = self.create_work_item({
        'title': epic_data['title'],
        'description': epic_data['description'],
        'work_item_type': 'Epic',
        'acceptance_criteria': epic_data.get('acceptanceCriteria', [])
    })
    epic_id = epic_result.work_item_id
    created_items['epic'] = epic_id

    # Step 2: Create Features linked to Epic
    for feature in epic_data.get('child_features', []):
        feature_result = self.create_work_item({
            'title': feature['title'],
            'description': feature['description'],
            'work_item_type': 'Feature',
            'acceptance_criteria': feature.get('acceptanceCriteria', []),
            'parent_id': epic_id  # Link to Epic
        })
        feature_id = feature_result.work_item_id
        created_items['features'].append(feature_id)

        # Step 3: Create PBIs linked to this Feature
        for pbi in feature.get('child_pbis', []):
            pbi_result = self.create_work_item({
                'title': pbi['title'],
                'description': pbi['description'],
                'work_item_type': 'Product Backlog Item',
                'acceptance_criteria': pbi.get('acceptanceCriteria', []),
                'parent_id': feature_id  # Link to Feature
            })
            created_items['pbis'].append(pbi_result.work_item_id)

    return created_items


def create_feature_with_pbis(self, feature_data: dict) -> dict:
    """
    Create Feature with PBIs: Feature → PBIs
    All items are linked using parent-child relationships.

    Returns dict with all created work item IDs.
    """
    created_items = {
        'feature': None,
        'pbis': []
    }

    # Step 1: Create the Feature (no parent)
    feature_result = self.create_work_item({
        'title': feature_data['title'],
        'description': feature_data['description'],
        'work_item_type': 'Feature',
        'acceptance_criteria': feature_data.get('acceptanceCriteria', [])
    })
    feature_id = feature_result.work_item_id
    created_items['feature'] = feature_id

    # Step 2: Create PBIs linked to Feature
    for pbi in feature_data.get('child_pbis', []):
        pbi_result = self.create_work_item({
            'title': pbi['title'],
            'description': pbi['description'],
            'work_item_type': 'Product Backlog Item',
            'acceptance_criteria': pbi.get('acceptanceCriteria', []),
            'parent_id': feature_id  # Link to Feature
        })
        created_items['pbis'].append(pbi_result.work_item_id)

    return created_items
```

2. **Update existing `create_work_item` to handle parent linking:**

```python
def create_work_item(self, work_item: dict) -> ADOResponse:
    """Create a work item with optional parent link."""

    operations = [
        {"op": "add", "path": "/fields/System.Title", "value": work_item['title']},
        {"op": "add", "path": "/fields/System.Description", "value": work_item['description']},
        # ... other fields
    ]

    # Add parent link if specified
    parent_id = work_item.get('parent_id')
    if parent_id:
        operations.append({
            "op": "add",
            "path": "/relations/-",
            "value": {
                "rel": "System.LinkTypes.Hierarchy-Reverse",  # Child to Parent
                "url": f"{self.organization_url}/_apis/wit/workItems/{parent_id}"
            }
        })

    # Make API call...
```

3. **ADO Link Types Reference:**

| Relationship | Link Type | Direction |
|--------------|-----------|-----------|
| Epic → Feature | `System.LinkTypes.Hierarchy-Forward` | Parent to Child |
| Feature → PBI | `System.LinkTypes.Hierarchy-Forward` | Parent to Child |
| PBI → Feature | `System.LinkTypes.Hierarchy-Reverse` | Child to Parent |
| Feature → Epic | `System.LinkTypes.Hierarchy-Reverse` | Child to Parent |

4. **Batch creation for performance:**

```python
def create_hierarchy_batch(self, hierarchy_data: dict) -> dict:
    """
    Create entire hierarchy in optimized batch.
    Uses Azure DevOps batch API for fewer HTTP calls.
    """
    # Option A: Sequential creation (simpler, more reliable)
    # Option B: Batch API with $batch endpoint (faster, more complex)

    # For MVP, use sequential creation
    if hierarchy_data['workItemType'] == 'Epic':
        return self.create_epic_with_hierarchy(hierarchy_data)
    elif hierarchy_data['workItemType'] == 'Feature':
        return self.create_feature_with_pbis(hierarchy_data)
    else:
        # PBI/Task/Bug - single item, no children
        result = self.create_work_item(hierarchy_data)
        return {'work_item_id': result.work_item_id}
```

---

#### Phase 7: Edit Work Items Before Push to ADO

**Overview:**
Users must be able to review and edit any AI-generated work item before pushing to Azure DevOps. This includes editing the parent item (Epic/Feature) and all child items (Features/PBIs).

**User Flow:**

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI GENERATES HIERARCHY                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    REVIEW & EDIT SCREEN                          │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │ EPIC: Customer Loyalty Program              [Edit] [Delete] ││
│  │ Description: ...                                            ││
│  │ Acceptance Criteria: ...                                    ││
│  └─────────────────────────────────────────────────────────────┘│
│                                                                  │
│  ┌─ Feature: Points System ─────────────────── [Edit] [Delete] ┐│
│  │   ├─ PBI: Earn Points ──────────────────── [Edit] [Delete]  ││
│  │   ├─ PBI: Redeem Points ────────────────── [Edit] [Delete]  ││
│  │   └─ [+ Add PBI]                                            ││
│  └──────────────────────────────────────────────────────────────┘│
│                                                                  │
│  ┌─ Feature: Rewards Catalog ───────────────── [Edit] [Delete] ┐│
│  │   ├─ PBI: Browse Rewards ───────────────── [Edit] [Delete]  ││
│  │   └─ [+ Add PBI]                                            ││
│  └──────────────────────────────────────────────────────────────┘│
│                                                                  │
│  [+ Add Feature]                                                 │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────────┐│
│  │  [Cancel]                      [Push All to Azure DevOps]   ││
│  └──────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
```

**1. Frontend: Edit Modal Component**

**File:** `pbi_frontend/templates/pbi_frontend/transform.html`

```html
<!-- Edit Modal -->
<div id="editModal" class="modal" style="display:none;">
    <div class="modal-content">
        <div class="modal-header">
            <h3>Edit <span id="editItemType"></span></h3>
            <button class="close-btn" onclick="closeEditModal()">&times;</button>
        </div>
        <div class="modal-body">
            <form id="editWorkItemForm">
                <input type="hidden" id="editItemPath" name="itemPath">

                <div class="form-group">
                    <label for="editTitle">Title *</label>
                    <input type="text" id="editTitle" name="title" required>
                </div>

                <div class="form-group">
                    <label for="editDescription">Description *</label>
                    <textarea id="editDescription" name="description" rows="4" required></textarea>
                </div>

                <div class="form-group">
                    <label>Acceptance Criteria</label>
                    <div id="editAcceptanceCriteria">
                        <!-- Dynamic list of criteria -->
                    </div>
                    <button type="button" onclick="addCriterion()">+ Add Criterion</button>
                </div>
            </form>
        </div>
        <div class="modal-footer">
            <button class="btn btn-secondary" onclick="closeEditModal()">Cancel</button>
            <button class="btn btn-primary" onclick="saveEdit()">Save Changes</button>
        </div>
    </div>
</div>
```

**2. Frontend: JavaScript for Edit/Delete/Add Operations**

**File:** `pbi_frontend/static/js/hierarchy_editor.js`

```javascript
// Store the editable hierarchy data
let hierarchyData = null;

// Initialize with AI response
function initializeHierarchy(aiResponse) {
    hierarchyData = JSON.parse(JSON.stringify(aiResponse)); // Deep clone
    renderHierarchy();
}

// ============== EDIT OPERATIONS ==============

function openEditModal(itemPath) {
    const item = getItemByPath(itemPath);
    if (!item) return;

    document.getElementById('editItemPath').value = itemPath;
    document.getElementById('editItemType').textContent = getItemType(itemPath);
    document.getElementById('editTitle').value = item.title;
    document.getElementById('editDescription').value = item.description;

    // Populate acceptance criteria
    const acContainer = document.getElementById('editAcceptanceCriteria');
    acContainer.innerHTML = '';
    (item.acceptanceCriteria || []).forEach((criterion, idx) => {
        acContainer.innerHTML += `
            <div class="criterion-row">
                <input type="text" name="criterion_${idx}" value="${escapeHtml(criterion)}">
                <button type="button" onclick="removeCriterion(this)">×</button>
            </div>
        `;
    });

    document.getElementById('editModal').style.display = 'block';
}

function saveEdit() {
    const itemPath = document.getElementById('editItemPath').value;
    const item = getItemByPath(itemPath);
    if (!item) return;

    // Update item with form values
    item.title = document.getElementById('editTitle').value;
    item.description = document.getElementById('editDescription').value;

    // Collect acceptance criteria
    const criteria = [];
    document.querySelectorAll('#editAcceptanceCriteria input').forEach(input => {
        if (input.value.trim()) {
            criteria.push(input.value.trim());
        }
    });
    item.acceptanceCriteria = criteria;

    closeEditModal();
    renderHierarchy();
    markAsModified(itemPath);
}

function closeEditModal() {
    document.getElementById('editModal').style.display = 'none';
}

// ============== DELETE OPERATIONS ==============

function deleteItem(itemPath) {
    if (!confirm('Are you sure you want to delete this item and all its children?')) {
        return;
    }

    const pathParts = itemPath.split('.');

    if (pathParts.length === 1) {
        // Deleting root item - not allowed
        alert('Cannot delete the root item.');
        return;
    }

    // Navigate to parent and remove child
    const parentPath = pathParts.slice(0, -1).join('.');
    const childKey = pathParts[pathParts.length - 1];
    const parent = getItemByPath(parentPath);

    if (childKey.startsWith('child_features[')) {
        const idx = parseInt(childKey.match(/\[(\d+)\]/)[1]);
        parent.child_features.splice(idx, 1);
    } else if (childKey.startsWith('child_pbis[')) {
        const idx = parseInt(childKey.match(/\[(\d+)\]/)[1]);
        parent.child_pbis.splice(idx, 1);
    }

    renderHierarchy();
}

// ============== ADD OPERATIONS ==============

function addFeature() {
    if (!hierarchyData.child_features) {
        hierarchyData.child_features = [];
    }

    hierarchyData.child_features.push({
        title: 'New Feature',
        description: 'Enter feature description...',
        acceptanceCriteria: ['Given..., When..., Then...'],
        child_pbis: []
    });

    renderHierarchy();
    // Open edit modal for new feature
    openEditModal(`child_features[${hierarchyData.child_features.length - 1}]`);
}

function addPBI(featurePath) {
    const feature = getItemByPath(featurePath);
    if (!feature.child_pbis) {
        feature.child_pbis = [];
    }

    feature.child_pbis.push({
        title: 'New PBI',
        description: 'As a user, I want... so that...',
        acceptanceCriteria: ['Given..., When..., Then...']
    });

    renderHierarchy();
    // Open edit modal for new PBI
    const pbiPath = `${featurePath}.child_pbis[${feature.child_pbis.length - 1}]`;
    openEditModal(pbiPath);
}

// ============== HELPER FUNCTIONS ==============

function getItemByPath(path) {
    if (!path || path === 'root') return hierarchyData;

    const parts = path.split('.');
    let current = hierarchyData;

    for (const part of parts) {
        const match = part.match(/(\w+)\[(\d+)\]/);
        if (match) {
            current = current[match[1]][parseInt(match[2])];
        } else {
            current = current[part];
        }
    }

    return current;
}

function getItemType(path) {
    if (!path || path === 'root') return hierarchyData.workItemType;
    if (path.includes('child_features')) {
        return path.includes('child_pbis') ? 'PBI' : 'Feature';
    }
    if (path.includes('child_pbis')) return 'PBI';
    return hierarchyData.workItemType;
}

function renderHierarchy() {
    // Re-render the entire hierarchy view
    const container = document.getElementById('hierarchyContainer');
    container.innerHTML = generateHierarchyHTML(hierarchyData);
}

function markAsModified(itemPath) {
    const element = document.querySelector(`[data-path="${itemPath}"]`);
    if (element) {
        element.classList.add('modified');
    }
}
```

**3. Frontend: Editable Work Item Cards**

```html
<!-- Editable Epic Card -->
<div class="work-item-card epic-card editable" data-path="root">
    <div class="card-header">
        <span class="badge badge-epic">Epic</span>
        <h4 class="editable-title" id="epic-title">{{ ai_response.title }}</h4>
        <div class="card-actions">
            <button class="btn-icon" onclick="openEditModal('root')" title="Edit">
                <i class="icon-edit"></i>
            </button>
        </div>
    </div>
    <p class="editable-description">{{ ai_response.description|truncatewords:50 }}</p>
</div>

<!-- Editable Feature Card Template -->
{% for feature in ai_response.child_features %}
<div class="work-item-card feature-card editable" data-path="child_features[{{ forloop.counter0 }}]">
    <div class="card-header">
        <span class="badge badge-feature">Feature</span>
        <h5>{{ feature.title }}</h5>
        <div class="card-actions">
            <button class="btn-icon" onclick="openEditModal('child_features[{{ forloop.counter0 }}]')" title="Edit">
                <i class="icon-edit"></i>
            </button>
            <button class="btn-icon btn-danger" onclick="deleteItem('child_features[{{ forloop.counter0 }}]')" title="Delete">
                <i class="icon-delete"></i>
            </button>
        </div>
    </div>

    <!-- Nested PBIs -->
    <div class="nested-pbis">
        {% for pbi in feature.child_pbis %}
        <div class="work-item-card pbi-card editable" data-path="child_features[{{ forloop.parentloop.counter0 }}].child_pbis[{{ forloop.counter0 }}]">
            <div class="card-header">
                <span class="badge badge-pbi">PBI</span>
                <strong>{{ pbi.title }}</strong>
                <div class="card-actions">
                    <button class="btn-icon" onclick="openEditModal('child_features[{{ forloop.parentloop.counter0 }}].child_pbis[{{ forloop.counter0 }}]')" title="Edit">
                        <i class="icon-edit"></i>
                    </button>
                    <button class="btn-icon btn-danger" onclick="deleteItem('child_features[{{ forloop.parentloop.counter0 }}].child_pbis[{{ forloop.counter0 }}]')" title="Delete">
                        <i class="icon-delete"></i>
                    </button>
                </div>
            </div>
        </div>
        {% endfor %}
        <button class="btn-add" onclick="addPBI('child_features[{{ forloop.counter0 }}]')">
            + Add PBI
        </button>
    </div>
</div>
{% endfor %}

<button class="btn-add-feature" onclick="addFeature()">+ Add Feature</button>

<!-- Push to ADO Button -->
<div class="action-buttons">
    <button class="btn btn-secondary" onclick="cancelAndReset()">Cancel</button>
    <button class="btn btn-primary" onclick="pushToADO()">
        Push All to Azure DevOps
    </button>
</div>
```

**4. CSS for Editable Cards**

```css
/* Editable card styles */
.work-item-card.editable {
    position: relative;
    transition: box-shadow 0.2s;
}

.work-item-card.editable:hover {
    box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}

.work-item-card.modified {
    border-left-color: #ffc107;
    background-color: #fffef5;
}

.work-item-card.modified::after {
    content: 'Modified';
    position: absolute;
    top: 5px;
    right: 5px;
    font-size: 0.7em;
    color: #856404;
    background: #fff3cd;
    padding: 2px 6px;
    border-radius: 3px;
}

/* Card actions */
.card-actions {
    display: flex;
    gap: 5px;
    margin-left: auto;
}

.btn-icon {
    background: transparent;
    border: 1px solid #dee2e6;
    border-radius: 4px;
    padding: 5px 8px;
    cursor: pointer;
    transition: all 0.2s;
}

.btn-icon:hover {
    background: #f8f9fa;
}

.btn-icon.btn-danger:hover {
    background: #dc3545;
    color: white;
    border-color: #dc3545;
}

/* Add buttons */
.btn-add, .btn-add-feature {
    background: transparent;
    border: 2px dashed #dee2e6;
    border-radius: 6px;
    padding: 10px 15px;
    color: #6c757d;
    cursor: pointer;
    width: 100%;
    margin-top: 10px;
    transition: all 0.2s;
}

.btn-add:hover, .btn-add-feature:hover {
    border-color: #007bff;
    color: #007bff;
    background: #f0f7ff;
}

/* Modal styles */
.modal {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0,0,0,0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
}

.modal-content {
    background: white;
    border-radius: 8px;
    width: 90%;
    max-width: 600px;
    max-height: 80vh;
    overflow-y: auto;
}

.modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 15px 20px;
    border-bottom: 1px solid #dee2e6;
}

.modal-body {
    padding: 20px;
}

.modal-footer {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    padding: 15px 20px;
    border-top: 1px solid #dee2e6;
}

/* Form styles */
.form-group {
    margin-bottom: 15px;
}

.form-group label {
    display: block;
    margin-bottom: 5px;
    font-weight: 500;
}

.form-group input,
.form-group textarea {
    width: 100%;
    padding: 8px 12px;
    border: 1px solid #ced4da;
    border-radius: 4px;
}

.criterion-row {
    display: flex;
    gap: 10px;
    margin-bottom: 8px;
}

.criterion-row input {
    flex: 1;
}
```

**5. Backend: API Endpoint for Push with Edits**

**File:** `pbi_frontend/views.py`

```python
@login_required
@require_http_methods(["POST"])
def push_hierarchy_to_ado(request):
    """
    Push the edited hierarchy to Azure DevOps.
    Expects JSON body with the complete (possibly edited) hierarchy.
    """
    try:
        data = json.loads(request.body)
        hierarchy_data = data.get('hierarchy')

        if not hierarchy_data:
            return JsonResponse({'error': 'No hierarchy data provided'}, status=400)

        # Validate the hierarchy structure
        validation_result = validate_hierarchy(hierarchy_data)
        if not validation_result['valid']:
            return JsonResponse({'error': validation_result['message']}, status=400)

        # Get ADO service
        ado_service = get_ado_service()

        # Create hierarchy in ADO based on work item type
        work_item_type = hierarchy_data.get('workItemType')

        if work_item_type == 'Epic':
            result = ado_service.create_epic_with_hierarchy(hierarchy_data)
        elif work_item_type == 'Feature':
            result = ado_service.create_feature_with_pbis(hierarchy_data)
        else:
            result = ado_service.create_work_item(hierarchy_data)

        return JsonResponse({
            'success': True,
            'message': 'Hierarchy pushed to Azure DevOps successfully',
            'created_items': result
        })

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.error(f"Error pushing hierarchy to ADO: {e}")
        return JsonResponse({'error': str(e)}, status=500)


def validate_hierarchy(data: dict) -> dict:
    """Validate the hierarchy data before pushing to ADO."""
    errors = []

    # Validate root item
    if not data.get('title'):
        errors.append('Root item must have a title')
    if not data.get('description'):
        errors.append('Root item must have a description')

    # Validate Features (for Epic)
    for i, feature in enumerate(data.get('child_features', [])):
        if not feature.get('title'):
            errors.append(f'Feature {i+1} must have a title')

        # Validate PBIs under Feature
        for j, pbi in enumerate(feature.get('child_pbis', [])):
            if not pbi.get('title'):
                errors.append(f'Feature {i+1} > PBI {j+1} must have a title')

    # Validate PBIs (for Feature)
    for i, pbi in enumerate(data.get('child_pbis', [])):
        if not pbi.get('title'):
            errors.append(f'PBI {i+1} must have a title')

    return {
        'valid': len(errors) == 0,
        'message': '; '.join(errors) if errors else 'Valid'
    }
```

**6. Frontend: Push to ADO Function**

```javascript
async function pushToADO() {
    // Validate before pushing
    const validation = validateHierarchy(hierarchyData);
    if (!validation.valid) {
        alert('Validation Error:\n' + validation.errors.join('\n'));
        return;
    }

    // Confirm push
    const itemCount = countItems(hierarchyData);
    if (!confirm(`Push ${itemCount} work items to Azure DevOps?`)) {
        return;
    }

    // Show loading
    showLoading('Pushing to Azure DevOps...');

    try {
        const response = await fetch('/api/push-hierarchy/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken()
            },
            body: JSON.stringify({ hierarchy: hierarchyData })
        });

        const result = await response.json();

        if (result.success) {
            showSuccess(`Successfully created ${itemCount} work items in Azure DevOps!`);
            // Optionally redirect to work items list
            // window.location.href = '/work-items/';
        } else {
            showError('Failed to push to ADO: ' + result.error);
        }
    } catch (error) {
        showError('Network error: ' + error.message);
    } finally {
        hideLoading();
    }
}

function countItems(data) {
    let count = 1; // Root item

    (data.child_features || []).forEach(feature => {
        count += 1; // Feature
        count += (feature.child_pbis || []).length; // PBIs
    });

    count += (data.child_pbis || []).length; // Direct PBIs (for Feature type)

    return count;
}

function validateHierarchy(data) {
    const errors = [];

    if (!data.title?.trim()) errors.push('Root item must have a title');
    if (!data.description?.trim()) errors.push('Root item must have a description');

    (data.child_features || []).forEach((f, i) => {
        if (!f.title?.trim()) errors.push(`Feature ${i+1} must have a title`);
        (f.child_pbis || []).forEach((p, j) => {
            if (!p.title?.trim()) errors.push(`Feature ${i+1} > PBI ${j+1} must have a title`);
        });
    });

    (data.child_pbis || []).forEach((p, i) => {
        if (!p.title?.trim()) errors.push(`PBI ${i+1} must have a title`);
    });

    return { valid: errors.length === 0, errors };
}
```

**7. URL Route**

**File:** `pbi_frontend/urls.py`

```python
urlpatterns = [
    # ... existing routes
    path('api/push-hierarchy/', views.push_hierarchy_to_ado, name='push_hierarchy'),
]
```

---

### API Call Analysis (Post-Implementation)

| Selection | Current Calls | After Implementation | Items Created |
|-----------|---------------|----------------------|---------------|
| Epic | 1 + N (N=3-7) | **1 AI call** | 1 Epic + 3-5 Features + 6-20 PBIs |
| Feature | 1 | **1 AI call** | 1 Feature + 2-4 PBIs |
| PBI | 1 | 1 | 1 PBI |
| Task | 1 | 1 | 1 Task |
| Bug | 1 | 1 | 1 Bug |

**Result:** Maintains the 1-call-per-request optimization while generating full hierarchy.

**ADO API Calls (when pushing to Azure DevOps):**

| Selection | ADO API Calls | Description |
|-----------|---------------|-------------|
| Epic | 1 + F + (F × P) | 1 Epic + F Features + P PBIs per Feature |
| Feature | 1 + P | 1 Feature + P PBIs |
| PBI/Task/Bug | 1 | Single work item |

*Example: Epic with 4 Features and 3 PBIs each = 1 + 4 + 12 = 17 ADO API calls*

---

### Testing Plan

#### Unit Tests

1. **Test Epic generates full hierarchy (Epic → Features → PBIs):**
```python
def test_epic_generates_full_hierarchy():
    request = WorkItemTransformRequest(
        work_item_type="Epic",
        description="Build customer loyalty program"
    )
    response = service.transform_work_item(request)

    # Epic should have Features
    assert len(response.aiResponse.child_features) >= 3
    assert len(response.aiResponse.child_features) <= 5

    # Each Feature should have PBIs
    for feature in response.aiResponse.child_features:
        assert feature.title
        assert feature.description
        assert len(feature.child_pbis) >= 2
        assert len(feature.child_pbis) <= 4

        # Each PBI should have required fields
        for pbi in feature.child_pbis:
            assert pbi.title
            assert pbi.description
            assert len(pbi.acceptanceCriteria) >= 2
```

2. **Test Feature generates PBIs:**
```python
def test_feature_generates_pbis():
    request = WorkItemTransformRequest(
        work_item_type="Feature",
        description="Implement user authentication"
    )
    response = service.transform_work_item(request)

    # Feature should have PBIs directly
    assert len(response.aiResponse.child_pbis) >= 2
    assert len(response.aiResponse.child_pbis) <= 4

    for pbi in response.aiResponse.child_pbis:
        assert pbi.title
        assert pbi.description
        # User story format check
        assert "As a" in pbi.description or "user" in pbi.description.lower()
```

3. **Test PBI/Task/Bug have no children:**
```python
@pytest.mark.parametrize("work_item_type", ["PBI", "Task", "Bug"])
def test_leaf_items_no_children(work_item_type):
    request = WorkItemTransformRequest(
        work_item_type=work_item_type,
        description="Test work item"
    )
    response = service.transform_work_item(request)

    assert len(response.aiResponse.child_features) == 0
    assert len(response.aiResponse.child_pbis) == 0
```

#### Integration Tests

1. **Test ADO linking for Epic hierarchy:**
```python
def test_ado_epic_hierarchy_linking():
    epic_data = {
        'title': 'Test Epic',
        'description': 'Test',
        'child_features': [
            {
                'title': 'Feature 1',
                'description': 'Test',
                'child_pbis': [
                    {'title': 'PBI 1', 'description': 'Test'}
                ]
            }
        ]
    }

    result = ado_service.create_epic_with_hierarchy(epic_data)

    # Verify all items created
    assert result['epic'] is not None
    assert len(result['features']) == 1
    assert len(result['pbis']) == 1

    # Verify linking (fetch and check parent)
    feature = ado_service.get_work_item(result['features'][0])
    assert feature.parent_id == result['epic']

    pbi = ado_service.get_work_item(result['pbis'][0])
    assert pbi.parent_id == result['features'][0]
```

2. **Test ADO linking for Feature hierarchy:**
```python
def test_ado_feature_hierarchy_linking():
    feature_data = {
        'title': 'Test Feature',
        'description': 'Test',
        'child_pbis': [
            {'title': 'PBI 1', 'description': 'Test'},
            {'title': 'PBI 2', 'description': 'Test'}
        ]
    }

    result = ado_service.create_feature_with_pbis(feature_data)

    # Verify all items created and linked
    assert result['feature'] is not None
    assert len(result['pbis']) == 2

    for pbi_id in result['pbis']:
        pbi = ado_service.get_work_item(pbi_id)
        assert pbi.parent_id == result['feature']
```

3. **Verify single AI call per request**
4. **Verify proper JSON parsing for nested hierarchy schema**

---

### Migration & Backward Compatibility

1. **Keep `dependencies` and `child_items` fields** in response model (deprecated but functional)
2. **Add feature flag** to toggle between old and new behavior:
   ```python
   USE_HIERARCHY_GENERATION = os.getenv("USE_HIERARCHY_GENERATION", "true") == "true"
   ```
3. **Gradual rollout** - test with Epics first, then enable for Features

---

### Files to Modify (Summary)

| File | Changes |
|------|---------|
| `work_item_transformer_service.py` | New models, updated prompts, hierarchy logic |
| `ado_service.py` | Parent-child link creation, hierarchy push methods |
| `transform.html` | Hierarchy display, edit modal, action buttons |
| `static/js/hierarchy_editor.js` | **NEW** - Edit/delete/add operations, push to ADO |
| `static/css/style.css` | Badge styles, editable cards, modal styles |
| `views.py` | New `push_hierarchy_to_ado` endpoint, validation |
| `urls.py` | New route for push-hierarchy API |
| `tests/test_transformer.py` | Hierarchy generation tests |
| `tests/test_hierarchy_editor.py` | **NEW** - Edit/delete/add operation tests |

---

### Risk Assessment

| Risk | Impact | Mitigation |
|------|--------|------------|
| AI generates wrong hierarchy level | Medium | Clear prompt instructions, validation |
| Token limit exceeded with nested items | Low | Limit children to 5 Features or 4 PBIs |
| Breaking existing Epic generation | High | Feature flag, backward-compatible models |
| Frontend rendering issues | Medium | Conditional rendering, graceful fallback |
| User loses edits on page refresh | Medium | Auto-save to localStorage, unsaved changes warning |
| Validation errors on push | Low | Client-side validation before push, clear error messages |
| Partial push failure (some items created) | High | Transaction-like behavior, rollback option, clear status |

---

### Implementation Priority

1. **Phase 1-3 (High):** Models + Prompts + Schema (Core functionality)
2. **Phase 4 (High):** Generation logic update
3. **Phase 5 (High):** Frontend templates with hierarchy display
4. **Phase 6 (High):** ADO integration for hierarchical push
5. **Phase 7 (High):** Edit/Delete/Add functionality before push
6. **Testing (Critical):** All phases require corresponding tests

---

### Summary of Edit Functionality

**User Capabilities:**

| Action | Scope | Description |
|--------|-------|-------------|
| **Edit** | Any item | Modify title, description, acceptance criteria |
| **Delete** | Features, PBIs | Remove items (with children) |
| **Add Feature** | Epic only | Add new Feature under Epic |
| **Add PBI** | Features | Add new PBI under a Feature |
| **Push** | All | Send edited hierarchy to Azure DevOps |

**User Flow:**

```
1. User inputs description → AI generates hierarchy
2. User reviews generated items
3. User can:
   - Edit any item (Epic, Feature, PBI)
   - Delete unwanted items
   - Add missing Features or PBIs
4. User clicks "Push All to Azure DevOps"
5. System validates and creates all items with proper linking
```
