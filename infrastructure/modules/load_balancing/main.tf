resource "aws_lb" "app" {
  #checkov:skip=CKV_AWS_91:Access logging deferred to Checkpoint 3 operational readiness. Local emulator only.
  #checkov:skip=CKV2_AWS_28:WAF association deferred beyond INFRA-108. Required before production exposure. Local emulator only.

  name               = "${var.name}-alb"
  internal           = false
  load_balancer_type = "application"

  security_groups = [var.security_group_id]
  subnets         = var.public_subnet_ids

  enable_deletion_protection = true
  drop_invalid_header_fields = true
  enable_http2               = true

  tags = merge(var.tags, {
    Name = "${var.name}-alb"
  })
}
