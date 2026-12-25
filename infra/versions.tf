# Which Terraform providers this folder uses (step 9.2). The lock file pins their exact versions.
terraform {
  required_version = ">= 1.9"

  required_providers {
    render = {
      source  = "render-oss/render"
      version = "~> 1.9"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.7"
    }
  }
}

# Reads RENDER_API_KEY and RENDER_OWNER_ID from the shell, so neither is in a file.
provider "render" {}
