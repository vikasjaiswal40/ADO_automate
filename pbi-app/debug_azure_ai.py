#!/usr/bin/env python3
"""Debug Azure AI connection"""
import os
import sys
import re
import requests

# Add paths
sys.path.insert(0, 'frontend_django')
os.chdir('frontend_django')

# Load env
from dotenv import load_dotenv
load_dotenv('../.env')

print('=== AZURE AI DEBUG ===')
print(f'PROJECT_ENDPOINT: {os.getenv("PROJECT_ENDPOINT")}')
key = os.getenv("PROJECT_API_KEY", "")
print(f'PROJECT_API_KEY: {key[:20]}...' if key else 'PROJECT_API_KEY: NOT SET')
print(f'AZURE_AI_AI_ENDPOINT: {os.getenv("AZURE_AI_AI_ENDPOINT")}')

# Test direct API call
endpoint = os.getenv('PROJECT_ENDPOINT') or os.getenv('AZURE_AI_AI_ENDPOINT')
api_key = os.getenv('PROJECT_API_KEY') or os.getenv('AZURE_AI_AI_API_KEY')
model = 'gpt-4'
api_version = '2025-05-01-preview'

# Normalize endpoint
base_endpoint = re.sub(r'/api/projects/[^/]+/?$', '', endpoint.rstrip('/'))
api_url = f'{base_endpoint}/openai/deployments/{model}/chat/completions?api-version={api_version}'

print(f'\n=== API CALL ===')
print(f'Base endpoint: {base_endpoint}')
print(f'Full URL: {api_url}')

headers = {
    'api-key': api_key,
    'Content-Type': 'application/json',
}

payload = {
    'messages': [{'role': 'user', 'content': 'Say hello in one word'}],
    'max_tokens': 10
}

print(f'\nMaking request...')
try:
    response = requests.post(api_url, headers=headers, json=payload, timeout=30)
    print(f'Status: {response.status_code}')
    print(f'Response: {response.text[:500]}')
except Exception as e:
    print(f'Error: {e}')
