module "compute" {
  source = "./modules/compute"

  name               = "application-dev"
  ami_id             = "ami-00000000000000025"
  instance_type      = "t3.micro"
  security_group_id  = module.security.app_security_group_id
  private_subnet_ids = values(module.networking.private_subnet_ids)
  root_device_name   = "/dev/xvda"
  root_volume_size   = 10

  target_group_arns = [
    module.load_balancing.target_group_arn
  ]

  capacity = {
    min     = 2
    desired = 2
    max     = 4
  }

  tags = {
    Environment = "dev"
    Project     = "application-infrastructure"
    ManagedBy   = "Terraform"
  }

  depends_on = [
    module.security,
    module.load_balancing
  ]
}
