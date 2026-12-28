variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "ap-south-1"
}

variable "knowledge_base_id" {
  description = "Amazon Bedrock managed Knowledge Base ID"
  type        = string
}

variable "model_id" {
  description = "Amazon Bedrock model or inference profile ID for Converse"
  type        = string
  default     = "apac.amazon.nova-lite-v1:0"
}