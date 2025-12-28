#!/usr/bin/env python3
"""
Debug Azure AI Foundry connection using the new azure-ai-projects SDK.
Based on the sample code provided.

Prerequisites:
    pip install --pre azure-ai-projects>=2.0.0b1
    pip install azure-identity
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv('.env')

# Get configuration from environment
AZURE_CLIENT_ID = os.getenv('AZURE_CLIENT_ID')
AZURE_CLIENT_SECRET = os.getenv('AZURE_CLIENT_SECRET')
AZURE_TENANT_ID = os.getenv('AZURE_TENANT_ID')
PROJECT_ENDPOINT = os.getenv('PROJECT_ENDPOINT')
PROJECT_API_KEY = os.getenv('PROJECT_API_KEY')
AGENT_NAME = os.getenv('AGENT_NAME', 'test')

print("=" * 60)
print("AZURE AI FOUNDRY DEBUG")
print("=" * 60)

# Print configuration (masked)
print("\n=== Configuration ===")
print(f"AZURE_CLIENT_ID: {AZURE_CLIENT_ID[:10]}..." if AZURE_CLIENT_ID else "AZURE_CLIENT_ID: NOT SET")
print(f"AZURE_CLIENT_SECRET: {AZURE_CLIENT_SECRET[:10]}..." if AZURE_CLIENT_SECRET else "AZURE_CLIENT_SECRET: NOT SET")
print(f"AZURE_TENANT_ID: {AZURE_TENANT_ID[:10]}..." if AZURE_TENANT_ID else "AZURE_TENANT_ID: NOT SET")
print(f"PROJECT_ENDPOINT: {PROJECT_ENDPOINT}" if PROJECT_ENDPOINT else "PROJECT_ENDPOINT: NOT SET")
print(f"PROJECT_API_KEY: {PROJECT_API_KEY[:20]}..." if PROJECT_API_KEY else "PROJECT_API_KEY: NOT SET")
print(f"AGENT_NAME: {AGENT_NAME}")

# Set Azure credentials for DefaultAzureCredential
if AZURE_CLIENT_ID and AZURE_CLIENT_SECRET and AZURE_TENANT_ID:
    os.environ['AZURE_CLIENT_ID'] = AZURE_CLIENT_ID
    os.environ['AZURE_CLIENT_SECRET'] = AZURE_CLIENT_SECRET
    os.environ['AZURE_TENANT_ID'] = AZURE_TENANT_ID
    print("\n[INFO] Azure AD credentials set in environment")

# Test 1: Try with DefaultAzureCredential
print("\n" + "=" * 60)
print("TEST 1: DefaultAzureCredential + AIProjectClient")
print("=" * 60)

try:
    from azure.identity import DefaultAzureCredential, ClientSecretCredential
    from azure.ai.projects import AIProjectClient
    
    # Construct the full project endpoint
    myEndpoint = f"{PROJECT_ENDPOINT}/api/projects/proj-default"
    print(f"Using endpoint: {myEndpoint}")
    
    # Try DefaultAzureCredential first
    print("\nAttempting DefaultAzureCredential...")
    try:
        credential = DefaultAzureCredential()
        project_client = AIProjectClient(
            endpoint=myEndpoint,
            credential=credential,
        )
        print("[OK] AIProjectClient created with DefaultAzureCredential")
        
        # Try to get the agent
        print(f"\nAttempting to get agent: {AGENT_NAME}")
        agent = project_client.agents.get(agent_name=AGENT_NAME)
        print(f"[OK] Retrieved agent: {agent.name}")
        
        # Get OpenAI client
        print("\nGetting OpenAI client...")
        openai_client = project_client.get_openai_client()
        print("[OK] OpenAI client obtained")
        
        # Test response
        print("\nTesting agent response...")
        response = openai_client.responses.create(
            input=[{"role": "user", "content": "Tell me what you can help with."}],
            extra_body={"agent": {"name": agent.name, "type": "agent_reference"}},
        )
        print(f"[OK] Response output: {response.output_text}")
        
    except Exception as e:
        print(f"[ERROR] DefaultAzureCredential failed: {type(e).__name__}: {e}")
        
        # Try ClientSecretCredential as fallback
        print("\n--- Fallback: Trying ClientSecretCredential ---")
        try:
            credential = ClientSecretCredential(
                tenant_id=AZURE_TENANT_ID,
                client_id=AZURE_CLIENT_ID,
                client_secret=AZURE_CLIENT_SECRET
            )
            project_client = AIProjectClient(
                endpoint=myEndpoint,
                credential=credential,
            )
            print("[OK] AIProjectClient created with ClientSecretCredential")
            
            # Try to get the agent
            print(f"\nAttempting to get agent: {AGENT_NAME}")
            agent = project_client.agents.get(agent_name=AGENT_NAME)
            print(f"[OK] Retrieved agent: {agent.name}")
            
        except Exception as e2:
            print(f"[ERROR] ClientSecretCredential also failed: {type(e2).__name__}: {e2}")

except ImportError as e:
    print(f"[ERROR] Missing required package: {e}")
    print("\nPlease install required packages:")
    print("  pip install --pre azure-ai-projects>=2.0.0b1")
    print("  pip install azure-identity")

# Test 2: Try with API Key authentication (AzureKeyCredential)
print("\n" + "=" * 60)
print("TEST 2: API Key Authentication")
print("=" * 60)

try:
    from azure.core.credentials import AzureKeyCredential
    from azure.ai.projects import AIProjectClient
    
    myEndpoint = f"{PROJECT_ENDPOINT}/api/projects/proj-default"
    print(f"Using endpoint: {myEndpoint}")
    print(f"Using API key: {PROJECT_API_KEY[:20]}...")
    
    # Try API key credential
    credential = AzureKeyCredential(PROJECT_API_KEY)
    project_client = AIProjectClient(
        endpoint=myEndpoint,
        credential=credential,
    )
    print("[OK] AIProjectClient created with AzureKeyCredential")
    
    # Try to get the agent
    print(f"\nAttempting to get agent: {AGENT_NAME}")
    agent = project_client.agents.get(agent_name=AGENT_NAME)
    print(f"[OK] Retrieved agent: {agent.name}")
    
    # Get OpenAI client
    print("\nGetting OpenAI client...")
    openai_client = project_client.get_openai_client()
    print("[OK] OpenAI client obtained")
    
    # Test response
    print("\nTesting agent response...")
    response = openai_client.responses.create(
        input=[{"role": "user", "content": "Hello, what can you help with?"}],
        extra_body={"agent": {"name": agent.name, "type": "agent_reference"}},
    )
    print(f"[OK] Response output: {response.output_text}")
    
except Exception as e:
    print(f"[ERROR] API Key auth failed: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

# Test 3: Direct REST API call
print("\n" + "=" * 60)
print("TEST 3: Direct REST API Call")
print("=" * 60)

try:
    import requests
    
    # List agents via REST API
    list_url = f"{PROJECT_ENDPOINT}/assistants?api-version=2024-12-01-preview"
    headers = {
        "api-key": PROJECT_API_KEY,
        "Content-Type": "application/json"
    }
    
    print(f"Calling: {list_url}")
    response = requests.get(list_url, headers=headers, timeout=30)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"[OK] Found {len(data.get('data', []))} agents")
        for agent in data.get('data', []):
            print(f"  - {agent.get('name', 'unnamed')} (id: {agent.get('id', 'N/A')})")
    else:
        print(f"[ERROR] Response: {response.text[:500]}")
        
except Exception as e:
    print(f"[ERROR] REST API call failed: {e}")

# Test 4: Get agent by ID via REST
print("\n" + "=" * 60)
print("TEST 4: Get Agent Details via REST")
print("=" * 60)

try:
    import requests
    
    # First, find the agent ID by listing
    list_url = f"{PROJECT_ENDPOINT}/assistants?api-version=2024-12-01-preview"
    headers = {
        "api-key": PROJECT_API_KEY,
        "Content-Type": "application/json"
    }
    
    response = requests.get(list_url, headers=headers, timeout=30)
    if response.status_code == 200:
        data = response.json()
        agents = data.get('data', [])
        
        # Find our agent
        target_agent = None
        for agent in agents:
            if agent.get('name') == AGENT_NAME:
                target_agent = agent
                break
        
        if target_agent:
            agent_id = target_agent.get('id')
            print(f"[OK] Found agent '{AGENT_NAME}' with ID: {agent_id}")
            
            # Get agent details
            agent_url = f"{PROJECT_ENDPOINT}/assistants/{agent_id}?api-version=2024-12-01-preview"
            print(f"Calling: {agent_url}")
            
            detail_response = requests.get(agent_url, headers=headers, timeout=30)
            print(f"Status: {detail_response.status_code}")
            
            if detail_response.status_code == 200:
                agent_data = detail_response.json()
                print(f"[OK] Agent details:")
                print(f"  Name: {agent_data.get('name')}")
                print(f"  ID: {agent_data.get('id')}")
                print(f"  Model: {agent_data.get('model')}")
                print(f"  Instructions: {agent_data.get('instructions', '')[:100]}...")
            else:
                print(f"[ERROR] {detail_response.text[:500]}")
        else:
            print(f"[WARNING] Agent '{AGENT_NAME}' not found. Available agents:")
            for agent in agents:
                print(f"  - {agent.get('name', 'unnamed')}")
    else:
        print(f"[ERROR] Could not list agents: {response.text[:500]}")
        
except Exception as e:
    print(f"[ERROR] {e}")

print("\n" + "=" * 60)
print("DEBUG COMPLETE")
print("=" * 60)
