resource "aws_autoscaling_group" "app" {
  name                = "${var.name}-app"
  min_size            = var.capacity.min
  desired_capacity    = var.capacity.desired
  max_size            = var.capacity.max
  vpc_zone_identifier = var.private_subnet_ids
  health_check_type   = "EC2"
  target_group_arns   = var.target_group_arns

  launch_template {
    id      = aws_launch_template.app.id
    version = tostring(aws_launch_template.app.latest_version)
  }

  dynamic "tag" {
    for_each = merge(var.tags, {
      Name = "${var.name}-app"
    })

    content {
      key                 = tag.key
      value               = tag.value
      propagate_at_launch = true
    }
  }
}
