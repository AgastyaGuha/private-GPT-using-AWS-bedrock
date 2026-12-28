import json
import os
import boto3

REGION = os.environ.get("AWS_REGION_NAME", "ap-south-1")
KNOWLEDGE_BASE_ID = os.environ["KNOWLEDGE_BASE_ID"]
MODEL_ID = os.environ.get("MODEL_ID", "apac.amazon.nova-lite-v1:0")

bedrock_agent_runtime = boto3.client("bedrock-agent-runtime", region_name=REGION)
bedrock_runtime = boto3.client("bedrock-runtime", region_name=REGION)


def handler(event, context):
    headers = {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type",
        "Access-Control-Allow-Methods": "POST,OPTIONS",
    }

    try:
        body = json.loads(event.get("body") or "{}")
        query = body.get("query", "").strip()

        if not query:
            return {
                "statusCode": 400,
                "headers": headers,
                "body": json.dumps({"error": "Query is required"}),
            }

        retrieve_response = bedrock_agent_runtime.retrieve(
            knowledgeBaseId=KNOWLEDGE_BASE_ID,
            retrievalQuery={"text": query},
            retrievalConfiguration={
                "managedSearchConfiguration": {"numberOfResults": 5}
            },
        )

        results = retrieve_response.get("retrievalResults", [])
        context_chunks = []
        citations = []

        for item in results:
            text = item.get("content", {}).get("text", "")
            if text:
                context_chunks.append(text)
            citations.append(
                {
                    "text": text[:200],
                    "location": item.get("location", {}),
                }
            )

        context_text = (
            "\n\n".join(context_chunks)
            if context_chunks
            else "No relevant documents found."
        )

        prompt = (
            "You are a helpful assistant. Answer the user's question using only the provided context.\n\n"
            f"Context:\n{context_text}\n\n"
            f"Question: {query}"
        )

        invoke_response = bedrock_runtime.converse(
            modelId=MODEL_ID,
            messages=[{"role": "user", "content": [{"text": prompt}]}],
            inferenceConfig={"maxTokens": 512, "temperature": 0.2},
        )

        answer = invoke_response["output"]["message"]["content"][0]["text"]

        return {
            "statusCode": 200,
            "headers": headers,
            "body": json.dumps({"answer": answer, "citations": citations}),
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": headers,
            "body": json.dumps({"error": str(e)}),
        }