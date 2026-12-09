module "load_balancing" {
  source = "./modules/load_balancing"

  name              = "application-dev"
  vpc_id            = module.networking.vpc_id
  public_subnet_ids = values(module.networking.public_subnet_ids)
  security_group_id = module.security.alb_security_group_id
  app_port          = 8080
  certificate_arn   = var.certificate_arn

  tags = {
    Environment = "dev"
    Project     = "application-infrastructure"
    ManagedBy   = "Terraform"
  }

  depends_on = [module.security]
}
