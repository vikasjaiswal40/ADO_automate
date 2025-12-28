#!/usr/bin/env python3
"""Test Azure AI chat completions"""
import os
import requests
from dotenv import load_dotenv
load_dotenv('.env')

os.environ['AZURE_TENANT_ID'] = os.getenv('AZURE_TENANT_ID', '')
os.environ['AZURE_CLIENT_ID'] = os.getenv('AZURE_CLIENT_ID', '')
os.environ['AZURE_CLIENT_SECRET'] = os.getenv('AZURE_CLIENT_SECRET', '')

from azure.identity import DefaultAzureCredential
credential = DefaultAzureCredential()
token = credential.get_token('https://cognitiveservices.azure.com/.default')

endpoint = os.getenv('PROJECT_ENDPOINT')

# Test chat completions with different URL formats
test_urls = [
    f'{endpoint}/openai/chat/completions?api-version=2024-02-15-preview',
    f'{endpoint}/openai/deployments/gpt-4o/chat/completions?api-version=2024-02-15-preview',
]

headers = {'Authorization': f'Bearer {token.token}', 'Content-Type': 'application/json'}
payload = {'model': 'gpt-4o', 'messages': [{'role': 'user', 'content': 'Say hi'}], 'max_tokens': 10}

for url in test_urls:
    short_url = url.split(endpoint)[1]
    print(f'Testing: {short_url}')
    try:
        r = requests.post(url, headers=headers, json=payload, timeout=30)
        print(f'  Status: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            content = data['choices'][0]['message']['content']
            print(f'  SUCCESS: {content}')
        else:
            print(f'  Error: {r.text[:200]}')
    except Exception as e:
        print(f'  Exception: {e}')
