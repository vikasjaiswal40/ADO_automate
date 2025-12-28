#!/usr/bin/env python3
"""Test Azure AI Inference with SDK"""
import os
from dotenv import load_dotenv
load_dotenv('.env')

os.environ['AZURE_TENANT_ID'] = os.getenv('AZURE_TENANT_ID', '')
os.environ['AZURE_CLIENT_ID'] = os.getenv('AZURE_CLIENT_ID', '')
os.environ['AZURE_CLIENT_SECRET'] = os.getenv('AZURE_CLIENT_SECRET', '')

from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

endpoint = os.getenv('PROJECT_ENDPOINT')
print(f'Endpoint: {endpoint}')

credential = DefaultAzureCredential()
client = AIProjectClient(endpoint=endpoint, credential=credential)
print('[OK] Client created')

# Check connections 
print('\n=== Connections ===')
try:
    connections = list(client.connections.list())
    print(f'Found {len(connections)} connections:')
    for c in connections:
        print(f'  - {c}')
except Exception as e:
    print(f'Connections error: {e}')

# Check datasets
print('\n=== Telemetry ===')
try:
    tel = client.telemetry
    print(f'Telemetry: {tel}')
except Exception as e:
    print(f'Telemetry error: {e}')

# Try inference via SDK's get_chat_completions_client if available
print('\n=== Inference Test ===')
try:
    # Get the OpenAI client from SDK
    openai_client = client.get_openai_client()
    print(f'OpenAI client: {type(openai_client)}')
    
    # Check base_url
    if hasattr(openai_client, 'base_url'):
        print(f'Base URL: {openai_client.base_url}')
    
    # Try with model param
    resp = openai_client.chat.completions.create(
        model='gpt-4o',
        messages=[{'role': 'user', 'content': 'Say hello'}],
        max_tokens=10
    )
    print(f'SUCCESS: {resp.choices[0].message.content}')
except Exception as e:
    print(f'Inference error: {e}')
