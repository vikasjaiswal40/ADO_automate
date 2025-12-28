#!/usr/bin/env python3
"""Test Azure AI Agents"""
import os
from dotenv import load_dotenv
load_dotenv('.env')

os.environ['AZURE_TENANT_ID'] = os.getenv('AZURE_TENANT_ID', '')
os.environ['AZURE_CLIENT_ID'] = os.getenv('AZURE_CLIENT_ID', '')
os.environ['AZURE_CLIENT_SECRET'] = os.getenv('AZURE_CLIENT_SECRET', '')

from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

endpoint = os.getenv('PROJECT_ENDPOINT')
agent_name = os.getenv('AGENT_NAME', 'test')

print(f'Endpoint: {endpoint}')
print(f'Agent Name: {agent_name}')

try:
    credential = DefaultAzureCredential()
    client = AIProjectClient(endpoint=endpoint, credential=credential)
    print('[OK] Client created')
    
    # Check agents operations
    print('\n=== Agents API ===')
    agents_client = client.agents
    print(f'Agents client type: {type(agents_client)}')
    print(f'Agents methods: {[m for m in dir(agents_client) if not m.startswith("_")][:15]}')
    
    # Try to list agents
    try:
        agents = list(agents_client.list_agents())
        print(f'Found {len(agents)} agents:')
        for a in agents:
            print(f'  - {a.name}: {a.id}')
    except Exception as e:
        print(f'List agents error: {e}')
    
    # Try to get agent by name
    try:
        agent = agents_client.get_agent(agent_id=agent_name)
        print(f'Got agent: {agent}')
    except Exception as e:
        print(f'Get agent error: {str(e)[:100]}')
        
except Exception as e:
    print(f'[ERROR] {e}')
    import traceback
    traceback.print_exc()
