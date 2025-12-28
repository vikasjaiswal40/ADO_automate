#!/usr/bin/env python3
"""Test serverless model inference"""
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
headers = {'Authorization': f'Bearer {token.token}', 'Content-Type': 'application/json'}
payload = {'messages': [{'role': 'user', 'content': 'Say hi'}], 'max_tokens': 10}

# Try different serverless URL formats
urls = [
    f'{endpoint}/models/gpt-4o/chat/completions?api-version=2024-02-15-preview',
    f'{endpoint}/models/gpt-4o-mini/chat/completions?api-version=2024-02-15-preview',
    f'{endpoint}/v1/chat/completions',
    f'{endpoint}/chat/completions?api-version=2024-02-15-preview',
]

for url in urls:
    short_url = url.replace(endpoint, '')
    try:
        r = requests.post(url, headers=headers, json=payload, timeout=15)
        print(f'{short_url}:')
        print(f'  Status: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            content = data['choices'][0]['message']['content']
            print(f'  SUCCESS: {content}')
        else:
            print(f'  Error: {r.text[:100]}')
    except Exception as e:
        print(f'  Exception: {e}')
