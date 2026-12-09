resource "aws_security_group" "alb" {
  #checkov:skip=CKV2_AWS_5:Checkov 3.4.6 fails to recognise the ALB attachment in HCL and plan scans despite matching planned and API security group IDs. Conditional on deployed attachment verification and mandatory integration tests. Reassess on scanner upgrade or architecture change. Local emulator only.
  name        = "${var.name}-alb-sg"
  description = "Security boundary for the application load balancer"
  vpc_id      = var.vpc_id

  tags = merge(var.tags, {
    Name = "${var.name}-alb-sg"
  })
}

resource "aws_security_group" "app" {
  #checkov:skip=CKV2_AWS_5:Checkov 3.4.6 fails to recognise the verified launch template attachment in HCL and plan scans. Compensating controls are test_launch_template_security and test_instance_network_security in mandatory integration CI. Reassess on scanner upgrade or compute architecture change. Local emulator only.
  name        = "${var.name}-app-sg"
  description = "Security boundary for private application instances"
  vpc_id      = var.vpc_id

  tags = merge(var.tags, {
    Name = "${var.name}-app-sg"
  })
}

resource "aws_vpc_security_group_ingress_rule" "alb_https" {
  security_group_id = aws_security_group.alb.id
  description       = "Allow public HTTPS traffic"
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"

  tags = var.tags
}

resource "aws_vpc_security_group_egress_rule" "alb_to_app" {
  security_group_id            = aws_security_group.alb.id
  referenced_security_group_id = aws_security_group.app.id
  description                  = "Allow ALB traffic to application"
  from_port                    = var.app_port
  to_port                      = var.app_port
  ip_protocol                  = "tcp"

  tags = var.tags
}

resource "aws_vpc_security_group_ingress_rule" "app_from_alb" {
  security_group_id            = aws_security_group.app.id
  referenced_security_group_id = aws_security_group.alb.id
  description                  = "Allow application traffic from ALB only"
  from_port                    = var.app_port
  to_port                      = var.app_port
  ip_protocol                  = "tcp"

  tags = var.tags
}
