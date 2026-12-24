terraform {
  required_version = ">= 1.13"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.75"
    }
  }

  # The state can contain secrets, so keep it in a private, encrypted, versioned bucket:
  # tofu init -backend-config="bucket=YOUR-BUCKET" -backend-config="region=YOUR-REGION"
  backend "s3" {
    key          = "app.tfstate"
    encrypt      = true
    use_lockfile = true # Stops two people from changing things at once.
  }
}

provider "aws" {
  region = var.region

  default_tags {
    tags = { project = var.name, managed-by = "opentofu" }
  }
}
