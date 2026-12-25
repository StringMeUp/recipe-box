# Recipe Box on Render's free plan (step 9.2): Postgres, the API and the static site.
# n8n is not here: it runs on n8n Cloud (step 9.3).

locals {
  # One region for all three, so the API reaches the database over Render's private network.
  region   = "frankfurt"
  repo_url = "https://github.com/StringMeUp/recipe-box"
  branch   = "main"
}

# --- Secrets, generated once and kept in the local state --------------------------------
# Letters and digits only, so they are safe in headers and URLs.

resource "random_password" "jwt_secret" {
  length  = 48
  special = false
}

resource "random_password" "ingest_api_key" {
  length  = 40
  special = false
}

resource "random_password" "import_webhook_secret" {
  length  = 40
  special = false
}

resource "random_password" "embed_webhook_secret" {
  length  = 40
  special = false
}

resource "random_password" "ask_webhook_secret" {
  length  = 40
  special = false
}

# --- Database ---------------------------------------------------------------------------
# Applied alone first (terraform apply -target=render_postgres.db) for the role check.

resource "render_postgres" "db" {
  name          = "recipe-box-db"
  plan          = "free"
  region        = local.region
  version       = "17"
  database_name = "recipes"
  database_user = "app"

  # Only the listed addresses reach the database from outside Render (psql and DataGrip from the
  # Mac now, n8n Cloud in 9.3); everyone else is refused before the password. The API is not
  # affected: it uses Render's private network.
  ip_allow_list = [
    for cidr in var.db_allowed_cidrs : {
      cidr_block  = cidr
      description = "allowed"
    }
  ]

  # The project in Render's dashboard owns this; Terraform leaves it as it is.
  lifecycle {
    ignore_changes = [environment_id]
  }
}

# --- API --------------------------------------------------------------------------------

resource "render_web_service" "api" {
  name              = "recipe-box-api"
  plan              = "free"
  region            = local.region
  root_directory    = "backend"
  health_check_path = "/api/health"

  # Migrations first, then the server on the port Render gives.
  start_command = "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT"

  runtime_source = {
    native_runtime = {
      runtime  = "python"
      repo_url = local.repo_url
      branch   = local.branch
      # The embedding model is downloaded into backend/.models/ here, never at request time.
      build_command = "pip install -r requirements.txt && python -m scripts.download_model"
      # Deploys come from CI (step 9.4); until then the "Manual Deploy" button.
      auto_deploy_trigger = "off"
    }
  }

  # CORS_ORIGINS comes from the env group below. N8N_URL is left out until 9.3: empty means
  # no embed call after saving, and "Ask" shows keyword results without an answer.
  env_vars = {
    PYTHON_VERSION       = { value = "3.13.18" }
    DATABASE_URL         = { value = render_postgres.db.connection_info.internal_connection_string }
    JWT_SECRET           = { value = random_password.jwt_secret.result }
    INGEST_API_KEY       = { value = random_password.ingest_api_key.result }
    EMBED_WEBHOOK_SECRET = { value = random_password.embed_webhook_secret.result }
    ASK_WEBHOOK_SECRET   = { value = random_password.ask_webhook_secret.result }
  }

  # The project in Render's dashboard owns this; Terraform leaves it as it is.
  lifecycle {
    ignore_changes = [environment_id]
  }
}

# --- Static site ------------------------------------------------------------------------

resource "render_static_site" "web" {
  name                = "recipe-box-sam"
  repo_url            = local.repo_url
  branch              = local.branch
  root_directory      = "frontend"
  build_command       = "npm ci && npm run build"
  publish_path        = "dist"
  auto_deploy_trigger = "off"

  env_vars = {
    NODE_VERSION = { value = "24" }
    # Baked into the JavaScript at build time: where the browser sends its API calls.
    VITE_API_URL = { value = render_web_service.api.url }
  }

  # React Router handles every path in the browser, so a reload on /recipes/5 gets index.html.
  routes = [
    {
      source      = "/*"
      destination = "/index.html"
      type        = "rewrite"
    }
  ]

  # The project in Render's dashboard owns this; Terraform leaves it as it is.
  lifecycle {
    ignore_changes = [environment_id]
  }
}

# --- CORS -------------------------------------------------------------------------------
# The site needs the API's address and the API needs the site's. Putting CORS_ORIGINS in a
# separate env group, linked after both exist, breaks that loop.

resource "render_env_group" "cors" {
  name = "recipe-box-cors"

  env_vars = {
    CORS_ORIGINS = { value = render_static_site.web.url }
  }
}

resource "render_env_group_link" "cors" {
  env_group_id = render_env_group.cors.id
  service_ids  = [render_web_service.api.id]
}
