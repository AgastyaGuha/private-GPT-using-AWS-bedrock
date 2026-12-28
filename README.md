# Private GPT with AWS Bedrock

A serverless Retrieval-Augmented Generation (RAG) web application deployed with Terraform using Amazon Bedrock Knowledge Bases, AWS Lambda, API Gateway HTTP API (v2), and Amazon S3 static website hosting.

## Architecture

- **Frontend:** Static HTML/CSS/JS hosted directly on Amazon S3 (bypasses CloudFront).
- **API:** Amazon API Gateway v2 (`POST /query`) with CORS enabled.
- **Compute:** AWS Lambda (Python 3.11) querying the Bedrock Knowledge Base and generating answers.
- **AI/RAG:** Amazon Bedrock Managed Knowledge Base (`retrieve()` + `converse()`).

## Important Notes

- **Managed Knowledge Bases:** Managed Bedrock Knowledge Bases do not support `retrieve_and_generate` or `vectorSearchConfiguration`. This Lambda uses the two-step `retrieve()` call with `managedSearchConfiguration` followed by `bedrock-runtime` `converse()`.
- **Model Access:** Your AWS account must have Amazon Bedrock model invocation enabled in your target region for `converse()` to return generated answers (e.g., `apac.amazon.nova-lite-v1:0` or another active inference profile ID).
- **Hosting:** Uses S3 static website hosting directly instead of CloudFront.

## Deployment

1. **Package the Lambda function:**
   ```bash
   cd terraform
   zip -r lambda_function.zip ../lambda/*
