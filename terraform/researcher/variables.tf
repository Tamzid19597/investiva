variable "aws_region" {
  description = "AWS region for resources"
  type        = string
}

variable "openai_api_key" {
  description = "OpenAI API key for the researcher agent"
  type        = string
  sensitive   = true
}

variable "gemini_api_key" {
  description = "Gemini API key for the researcher agent"
  type        = string
  sensitive   = true
}

variable "investiva_api_endpoint" {
  description = "Investiva API endpoint from Step 3"
  type        = string
}

variable "investiva_api_key" {
  description = "Investiva API key from Step 3"
  type        = string
  sensitive   = true
}

variable "scheduler_enabled" {
  description = "Enable automated research scheduler"
  type        = bool
  default     = false
}