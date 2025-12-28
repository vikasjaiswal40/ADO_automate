---
paths: frontend/**/*.py
---

# Streamlit Frontend Development Guidelines

## Page Configuration and Layout

- **Configure page settings** at the top of the main script
- **Use descriptive page titles** and appropriate emojis for visual appeal
- **Set layout to 'wide'** for better space utilization
- **Configure sidebar** for status information and navigation

### Page Setup Pattern
```python
st.set_page_config(
    page_title="PBI Creation Tool",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)
```

## Session State Management

- **Use session state** to persist data between interactions
- **Initialize session state variables** safely
- **Clear session state** after successful operations
- **Use descriptive names** for session state keys

### Session State Pattern
```python
# Initialize session state
if 'generated_options' not in st.session_state:
    st.session_state.generated_options = []

if 'backend_connected' not in st.session_state:
    st.session_state.backend_connected = False

# Clear after successful operation
if success:
    st.session_state.generated_options = []
    st.rerun()
```

## User Interface Design

- **Use tabs** for organizing different functionalities
- **Implement status indicators** for system health
- **Provide clear feedback** for user actions
- **Use columns** for better layout organization
- **Include help text** for complex forms

### UI Organization Pattern
```python
# Status sidebar
with st.sidebar:
    st.header("System Status")
    if backend_connected:
        st.success("✅ Backend Connected")
    else:
        st.error("❌ Backend Offline")

# Main content with tabs
tab1, tab2, tab3 = st.tabs(["AI-Powered Creation", "Manual Creation", "View PBIs"])

with tab1:
    st.header("AI-Powered PBI Creation")
    # AI generation interface
```

## Error Handling and User Feedback

- **Display errors** in user-friendly format using st.error()
- **Show success messages** with st.success()
- **Use st.warning()** for important information
- **Provide specific error details** for debugging (in development)

### Error Display Pattern
```python
try:
    result, error = api_call_function()
    if error:
        st.error(f"❌ {error}")
    else:
        st.success("✅ Operation completed successfully!")
except Exception as e:
    if st.secrets.get("DEBUG", False):
        st.error(f"Debug: {str(e)}")
    else:
        st.error("An unexpected error occurred. Please try again.")
```

## API Integration

- **Use requests** for HTTP calls to backend
- **Set appropriate timeouts** for API calls
- **Handle connection errors** gracefully
- **Cache API responses** where appropriate using st.cache_data

### API Call Pattern
```python
@st.cache_data(ttl=300)  # Cache for 5 minutes
def get_work_item_types():
    """Get available work item types from backend."""
    try:
        response = requests.get(
            f"{BACKEND_URL}/api/ado/work-item-types",
            timeout=10
        )
        if response.status_code == 200:
            return response.json().get("work_item_types", [])
        return []
    except requests.RequestException:
        return []

def create_pbi_in_backend(pbi_data):
    """Create PBI via backend API."""
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/pbi/create",
            json=pbi_data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )

        if response.status_code == 200:
            return response.json(), None
        else:
            error_detail = response.json().get("detail", "Unknown error")
            return None, f"Error: {error_detail}"
    except requests.RequestException as e:
        return None, f"Connection error: {str(e)}"
```

## Form Design and Validation

- **Use descriptive labels** for form inputs
- **Provide help text** for complex fields
- **Validate inputs** before sending to backend
- **Use appropriate input types** (text_area for long text, number_input for numbers)

### Form Pattern
```python
with st.form("pbi_creation_form"):
    title = st.text_input(
        "Title *",
        help="Brief, descriptive title for the PBI"
    )

    description = st.text_area(
        "Description *",
        height=100,
        help="Detailed description of the requirement"
    )

    priority = st.selectbox(
        "Priority",
        options=[1, 2, 3, 4],
        format_func=lambda x: {1: "High", 2: "Medium", 3: "Low", 4: "Lowest"}[x],
        index=1  # Default to Medium
    )

    submitted = st.form_submit_button("Create PBI")

    if submitted:
        if not title or not description:
            st.error("Title and description are required")
        elif len(description) < 10:
            st.error("Description must be at least 10 characters")
        else:
            # Process form submission
```

## Performance Optimization

- **Use st.cache_data** for expensive operations
- **Cache API responses** with appropriate TTL
- **Minimize API calls** by storing results in session state
- **Use st.empty()** for dynamic content updates

### Caching Pattern
```python
@st.cache_data(ttl=60)  # Cache for 1 minute
def check_backend_status():
    """Check if backend is available."""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

# Use cached function
backend_status = check_backend_status()
```

## Dynamic Content Updates

- **Use st.rerun()** to refresh the app after state changes
- **Use st.empty()** containers for dynamic content
- **Update session state** before calling st.rerun()

### Dynamic Update Pattern
```python
# Create empty container
status_container = st.empty()

# Update content dynamically
if st.button("Refresh Status"):
    with status_container:
        with st.spinner("Checking status..."):
            status = check_backend_status()
            if status:
                st.success("✅ Backend is healthy")
            else:
                st.error("❌ Backend is unavailable")
```

## Data Display

- **Use st.dataframe()** for tabular data with search and sort
- **Use st.table()** for simple, static tables
- **Format data appropriately** before display
- **Provide export options** where useful

### Data Display Pattern
```python
if work_items:
    # Create DataFrame for better display
    df = pd.DataFrame(work_items)

    # Display with filtering
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "id": "Work Item ID",
            "title": "Title",
            "state": "Status",
            "work_item_type": "Type"
        }
    )
else:
    st.info("No work items found")
```

## Configuration and Constants

- **Define constants** at the top of the file
- **Use environment variables** for configuration where possible
- **Provide fallback values** for missing configuration

### Configuration Pattern
```python
import os

# Configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))

# Constants
DEFAULT_WORK_ITEM_TYPE = "Issue"
MAX_DESCRIPTION_LENGTH = 5000
```