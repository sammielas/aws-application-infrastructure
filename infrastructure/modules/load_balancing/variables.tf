variable "name" {
  description = "Application infrastructure name"
  type        = string
}

variable "vpc_id" {
  description = "VPC containing the application infrastructure"
  type        = string
}

variable "public_subnet_ids" {
  description = "Public subnets used by the load balancer"
  type        = list(string)

  validation {
    condition     = length(distinct(var.public_subnet_ids)) >= 2
    error_message = "At least two distinct public subnets are required."
  }
}

variable "security_group_id" {
  description = "Security group attached to the load balancer"
  type        = string
}

variable "app_port" {
  description = "Application backend listening port"
  type        = number
  default     = 8080

  validation {
    condition = (
      var.app_port >= 1 &&
      var.app_port <= 65535 &&
      floor(var.app_port) == var.app_port
    )
    error_message = "Application port must be an integer between 1 and 65535."
  }
}

variable "tags" {
  description = "Common resource tags"
  type        = map(string)
  default     = {}
}
