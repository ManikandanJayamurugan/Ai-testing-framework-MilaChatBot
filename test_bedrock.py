import boto3
import json

# Credentials are automatically picked up from environment variables
# (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_SESSION_TOKEN)
client = boto3.client(
    service_name="bedrock-runtime",
    region_name="us-east-2"
)

model_id = "arn:aws:bedrock:us-east-2:127572836257:inference-profile/global.anthropic.claude-sonnet-4-5-20250929-v1:0"

body = {
    "anthropic_version": "bedrock-2023-05-31",
    "max_tokens": 100,
    "messages": [
        {
            "role": "user",
            "content": "Hello from goml cross-account role!"
        }
    ]
}

response = client.invoke_model(
    modelId=model_id,
    body=json.dumps(body)
)

result = json.loads(response["body"].read())
print(result["content"][0]["text"])