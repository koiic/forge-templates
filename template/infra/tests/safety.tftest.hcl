# Checks the settings that would hurt most if someone changed them. Uses no AWS account.
mock_provider "aws" {
  mock_data "aws_availability_zones" {
    defaults = { names = ["a", "b", "c"] }
  }
  mock_data "aws_iam_policy_document" {
    defaults = { json = "{}" }
  }
  mock_data "aws_partition" {
    defaults = { partition = "aws", dns_suffix = "amazonaws.com" }
  }
  mock_data "aws_caller_identity" {
    defaults = { account_id = "123456789012", arn = "arn:aws:iam::123456789012:user/test" }
  }
  mock_data "aws_iam_session_context" {
    defaults = { issuer_arn = "arn:aws:iam::123456789012:user/test" }
  }
  mock_resource "aws_eks_cluster" {
    defaults = {
      arn                   = "arn:aws:eks:eu-west-1:123456789012:cluster/test"
      identity              = [{ oidc = [{ issuer = "https://oidc.example.com" }] }]
      certificate_authority = [{ data = "dGVzdA==" }]
    }
  }
  mock_resource "aws_iam_policy" {
    defaults = { arn = "arn:aws:iam::123456789012:policy/test" }
  }
  mock_resource "aws_iam_role" {
    defaults = { arn = "arn:aws:iam::123456789012:role/test" }
  }
}

variables {
  name              = "test"
  region            = "eu-west-1"
  github_repository = "owner/app"
}

mock_provider "tls" {
  mock_data "tls_certificate" {
    defaults = { certificates = [{ sha1_fingerprint = "0" }] }
  }
}
mock_provider "time" {}
mock_provider "null" {}
mock_provider "cloudinit" {}

run "database_is_private_and_protected" {
  command = plan

  assert {
    condition     = !aws_db_instance.app.publicly_accessible && aws_db_instance.app.storage_encrypted
    error_message = "The database must be private and encrypted."
  }
  assert {
    condition     = aws_db_instance.app.deletion_protection && !aws_db_instance.app.skip_final_snapshot
    error_message = "The production database must be hard to delete by accident."
  }
  assert {
    condition     = aws_db_instance.app.multi_az && aws_db_instance.app.backup_retention_period >= 7
    error_message = "Production needs a standby and at least a week of backups."
  }
}

run "only_the_production_environment_can_deploy" {
  command = plan

  assert {
    condition = anytrue([
      for condition in data.aws_iam_policy_document.github.statement[0].condition :
      condition.test == "StringEquals" && contains(condition.values, "repo:owner/app:environment:production")
    ])
    error_message = "The deploy role must be limited to one repository and environment."
  }
}

run "wildcard_repositories_are_rejected" {
  command = plan
  variables {
    github_repository = "owner/*"
  }
  expect_failures = [var.github_repository]
}
