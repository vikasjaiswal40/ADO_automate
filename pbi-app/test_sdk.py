#!/usr/bin/env python3
"""Test Azure AI Foundry SDK"""
import os
from dotenv import load_dotenv
load_dotenv('.env')

from azure.ai.projects import AIProjectClient
from azure.core.credentials import AzureKeyCredential

endpoint = os.getenv('PROJECT_ENDPOINT')
api_key = os.getenv('PROJECT_API_KEY')

client = AIProjectClient(endpoint=endpoint, credential=AzureKeyCredential(api_key))

# Try to list deployments
print('=== Checking Deployments ===')
try:
    deployments = list(client.deployments.list())
    print(f'Found {len(deployments)} deployments:')
    for d in deployments:
        print(f'  - {d}')
except Exception as e:
    print(f'Error listing deployments: {e}')

# Try get_openai_client
print('\n=== Testing OpenAI Client ===')
try:
    openai_client = client.get_openai_client()
    print(f'OpenAI client type: {type(openai_client)}')
    
    # Try a completion with different models
    for model in ['gpt-4o-mini', 'gpt-4o', 'gpt-4', 'gpt-35-turbo']:
        try:
            resp = openai_client.chat.completions.create(
                model=model,
                messages=[{'role': 'user', 'content': 'Say hi'}],
                max_tokens=5
            )
            print(f'SUCCESS with model {model}: {resp.choices[0].message.content}')
            break
        except Exception as me:
            err_msg = str(me)[:100]
            print(f'Model {model} failed: {err_msg}')
except Exception as e:
    print(f'Error: {e}')
