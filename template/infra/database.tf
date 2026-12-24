resource "aws_security_group" "database" {
  name_prefix = "${var.name}-database-"
  description = "Postgres, reachable only from the cluster"
  vpc_id      = module.vpc.vpc_id

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_vpc_security_group_ingress_rule" "database" {
  security_group_id            = aws_security_group.database.id
  description                  = "Postgres from the cluster"
  referenced_security_group_id = module.eks.cluster_primary_security_group_id
  from_port                    = 5432
  to_port                      = 5432
  ip_protocol                  = "tcp"
}

resource "aws_db_parameter_group" "app" {
  name_prefix = "${var.name}-"
  family      = "postgres18"

  parameter {
    name  = "rds.force_ssl"
    value = "1"
  }

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_db_instance" "app" {
  identifier     = var.name
  engine         = "postgres"
  engine_version = "18"
  instance_class = "db.t4g.small"

  # Only for setup. AWS creates, stores and rotates this password. The app has its own user.
  username                    = "owner"
  manage_master_user_password = true

  storage_type          = "gp3"
  allocated_storage     = 20
  max_allocated_storage = 200
  storage_encrypted     = true

  db_subnet_group_name   = module.vpc.database_subnet_group_name
  vpc_security_group_ids = [aws_security_group.database.id]
  parameter_group_name   = aws_db_parameter_group.app.name
  publicly_accessible    = false
  multi_az               = var.production

  backup_retention_period      = 14
  copy_tags_to_snapshot        = true
  performance_insights_enabled = true
  auto_minor_version_upgrade   = true
  deletion_protection          = var.production
  skip_final_snapshot          = !var.production
  final_snapshot_identifier    = "${var.name}-final"
}
