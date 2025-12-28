#!/usr/bin/env python3
"""Test Azure AI with DefaultAzureCredential"""
import os
from dotenv import load_dotenv
load_dotenv('.env')

# Set Azure AD credentials
os.environ['AZURE_TENANT_ID'] = os.getenv('AZURE_TENANT_ID', '')
os.environ['AZURE_CLIENT_ID'] = os.getenv('AZURE_CLIENT_ID', '')
os.environ['AZURE_CLIENT_SECRET'] = os.getenv('AZURE_CLIENT_SECRET', '')

from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

endpoint = os.getenv('PROJECT_ENDPOINT')

print(f'Endpoint: {endpoint}')
print(f'Tenant: {os.getenv("AZURE_TENANT_ID")}')
print(f'Client: {os.getenv("AZURE_CLIENT_ID")}')

try:
    credential = DefaultAzureCredential()
    print('[OK] DefaultAzureCredential created')
    
    client = AIProjectClient(endpoint=endpoint, credential=credential)
    print('[OK] AIProjectClient created')
    
    # Get OpenAI client
    openai_client = client.get_openai_client()
    print(f'[OK] OpenAI client: {type(openai_client)}')
    
    # Try a completion
    for model in ['gpt-4o-mini', 'gpt-4o', 'gpt-4']:
        try:
            resp = openai_client.chat.completions.create(
                model=model,
                messages=[{'role': 'user', 'content': 'Say hello'}],
                max_tokens=10
            )
            print(f'[SUCCESS] Model {model}: {resp.choices[0].message.content}')
            print(f'\n*** WORKING MODEL: {model} ***')
            break
        except Exception as me:
            print(f'Model {model}: {str(me)[:80]}')
except Exception as e:
    print(f'[ERROR] {e}')
    import traceback
    traceback.print_exc()
