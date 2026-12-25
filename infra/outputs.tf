# Plain: the live addresses.
output "api_url" {
  value = render_web_service.api.url
}

output "site_url" {
  value = render_static_site.web.url
}

# Sensitive: hidden in terraform's own output; read one with terraform output -raw <name>.
output "database_external_url" {
  description = "For psql from the Mac (role check now, n8n_rag in 9.3)."
  value       = render_postgres.db.connection_info.external_connection_string
  sensitive   = true
}

output "ingest_api_key" {
  description = "For n8n Cloud's Header Auth credential (9.3)."
  value       = random_password.ingest_api_key.result
  sensitive   = true
}

output "import_webhook_secret" {
  description = "For n8n Cloud's import webhook (9.3). The API doesn't use it."
  value       = random_password.import_webhook_secret.result
  sensitive   = true
}

output "embed_webhook_secret" {
  description = "Same value in n8n Cloud's embed webhook credential (9.3)."
  value       = random_password.embed_webhook_secret.result
  sensitive   = true
}

output "ask_webhook_secret" {
  description = "Same value in n8n Cloud's ask webhook credential (9.3)."
  value       = random_password.ask_webhook_secret.result
  sensitive   = true
}
