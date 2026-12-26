variable "db_allowed_cidrs" {
  description = "Addresses allowed to reach the database from outside Render, such as your own IP as \"1.2.3.4/32\". Set in terraform.tfvars, which git ignores."
  type        = list(string)

  validation {
    condition = length(var.db_allowed_cidrs) > 0 && alltrue([
      for cidr in var.db_allowed_cidrs : can(cidrhost(cidr, 0)) && cidr != "0.0.0.0/0"
    ])
    error_message = "List at least one address with its range, such as \"1.2.3.4/32\", and not 0.0.0.0/0."
  }
}

variable "jwt_secret" {
  description = "Signs the login tokens (JWT_SECRET on the API). At least 32 characters. Set in terraform.tfvars, which git ignores."
  type        = string
  sensitive   = true
}

variable "ingest_api_key" {
  description = "INGEST_API_KEY on the API; the same value in n8n Cloud's \"Recipe Box ingest key\" credential. Set in terraform.tfvars, which git ignores."
  type        = string
  sensitive   = true
}

variable "embed_webhook_secret" {
  description = "EMBED_WEBHOOK_SECRET on the API; the same value in n8n Cloud's \"Embed webhook secret\" credential. Set in terraform.tfvars, which git ignores."
  type        = string
  sensitive   = true
}

variable "ask_webhook_secret" {
  description = "ASK_WEBHOOK_SECRET on the API; the same value in n8n Cloud's \"Ask webhook secret\" credential. Set in terraform.tfvars, which git ignores."
  type        = string
  sensitive   = true
}
