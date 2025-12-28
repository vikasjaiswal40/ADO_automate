# PBI Creation Tool

A web application for creating Product Backlog Items (PBIs) using Azure OpenAI and Azure DevOps integration. Built with FastAPI backend and Streamlit frontend.

## Features

- 🤖 **AI-Powered PBI Generation**: Use Azure OpenAI to generate complete PBIs from simple descriptions
- 📋 **Manual PBI Creation**: Create PBIs manually with full control over all fields
- 🔗 **Azure DevOps Integration**: Automatically create PBIs in your Azure DevOps project
- 📊 **PBI Management**: View and manage existing PBIs from your project
- ⚡ **Real-time Status**: Monitor Azure DevOps and OpenAI connection status

## Architecture

```
pbi-app/
├── backend/           # FastAPI backend
│   ├── main.py       # Main FastAPI application
│   ├── ado_service.py # Azure DevOps integration
│   └── openai_service.py # Azure OpenAI integration
├── frontend/          # Streamlit frontend
│   └── streamlit_app.py # Main Streamlit application
├── config/           # Configuration management
│   └── config.py     # Configuration classes and settings
├── .env             # Environment variables
└── requirements.txt  # Python dependencies
```

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- Azure DevOps organization and project
- Azure DevOps Personal Access Token (PAT)
- Azure OpenAI service (optional, has fallback)

### 1. Clone and Install Dependencies

```bash
cd pbi-app
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy the `.env.example` file to `.env` and update the values:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
# Azure DevOps Configuration
ADO_ORGANIZATION_URL=https://dev.azure.com/your-organization/
ADO_PROJECT=YourProject
ADO_PAT_TOKEN=your_pat_token_here

# Azure OpenAI Configuration (optional)
AZURE_OPENAI_API_KEY=your_openai_api_key_here
AZURE_OPENAI_ENDPOINT=https://your-openai-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_MODEL=gpt-4

# Application Configuration
DEBUG=True
BACKEND_HOST=localhost
BACKEND_PORT=8000
```

### 3. Start the Backend

```bash
cd backend
python main.py
```

The FastAPI backend will start at http://localhost:8000

### 4. Start the Frontend

In a new terminal:

```bash
cd frontend
streamlit run streamlit_app.py
```

The Streamlit frontend will start at http://localhost:8501

## Usage

### Creating PBIs with AI

1. Navigate to the "🚀 Create PBI" tab
2. Enter your requirement description
3. Select the appropriate type, priority, and complexity
4. Optionally provide project context
5. Choose "🔍 Preview PBI" to see the generated PBI first, or "🚀 Generate & Create" to create it directly

### Manual PBI Creation

1. Navigate to the "📋 Manual PBI" tab
2. Fill in all the required fields manually
3. Click "📤 Create PBI" to create it in Azure DevOps

### Viewing Existing PBIs

1. Navigate to the "📊 View PBIs" tab
2. Click "🔄 Refresh PBI List" to load the latest PBIs from your project
3. Expand any PBI to view its details

## API Endpoints

The FastAPI backend provides the following endpoints:

- `GET /` - Root endpoint with basic info
- `GET /health` - Health check
- `GET /api/ado/connection-test` - Test Azure DevOps connection
- `POST /api/pbi/create` - Create a PBI manually
- `GET /api/pbi/list` - List existing PBIs
- `POST /api/openai/generate-pbi` - Generate PBI with AI
- `POST /api/openai/generate-and-create-pbi` - Generate and create PBI in one step
- `GET /api/openai/status` - Check Azure OpenAI service status

## Configuration Details

### Azure DevOps Setup

1. Go to Azure DevOps: https://dev.azure.com/
2. Navigate to your organization and project
3. Create a Personal Access Token (PAT) with the following permissions:
   - Work Items: Read & Write
   - Project and Team: Read

### Azure OpenAI Setup (Optional)

1. Create an Azure OpenAI resource in the Azure portal
2. Deploy a GPT-4 model
3. Get the API key and endpoint from the resource
4. Update the configuration in `.env`

Note: If Azure OpenAI is not configured, the application will use fallback templates for PBI generation.

## Troubleshooting

### Backend Connection Issues

- Ensure the FastAPI backend is running on the correct port
- Check firewall settings for port 8000
- Verify the BACKEND_URL in the Streamlit app matches your backend location

### Azure DevOps Connection Issues

- Verify your PAT token has the correct permissions
- Check that the organization URL and project name are correct
- Ensure your PAT token hasn't expired

### Azure OpenAI Issues

- Verify your API key and endpoint are correct
- Check that your Azure OpenAI deployment is active
- Ensure you have sufficient quota for API calls

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black .
isort .
flake8 .
```

## License

This project is licensed under the MIT License.