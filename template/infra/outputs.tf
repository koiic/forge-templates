output "github_variables" {
  description = "Set these as variables of the GitHub environment called production."
  value = {
    AWS_REGION = var.region
    AWS_ROLE   = aws_iam_role.deploy.arn
    CLUSTER    = module.eks.cluster_name
    IMAGE      = aws_ecr_repository.app.repository_url
  }
}

output "database_address" {
  value = aws_db_instance.app.address
}

output "database_owner_secret" {
  description = "Secrets Manager entry with the owner's password, needed once during setup."
  value       = one(aws_db_instance.app.master_user_secret[*].secret_arn)
}
