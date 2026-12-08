resource "aws_launch_template" "app" {
  name          = "${var.name}-app"
  image_id      = var.ami_id
  instance_type = var.instance_type

  update_default_version = true

  network_interfaces {
    associate_public_ip_address = false

    security_groups = [
      var.security_group_id
    ]
  }

  metadata_options {
    http_endpoint = "enabled"
    http_tokens   = "required"
  }

  block_device_mappings {
    device_name = var.root_device_name

    ebs {
      encrypted             = true
      volume_size           = var.root_volume_size
      volume_type           = "gp3"
      delete_on_termination = true
    }
  }

  tag_specifications {
    resource_type = "instance"

    tags = merge(var.tags, {
      Name = "${var.name}-app"
    })
  }

  tags = merge(var.tags, {
    Name = "${var.name}-app"
  })
}
