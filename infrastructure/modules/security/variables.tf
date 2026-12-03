variable "name" {
  description = "Name prefix for application security groups"
  type        = string
}

variable "vpc_id" {
  description = "ID of the VPC hosting the application"
  type        = string
}

variable "app_port" {
  description = "TCP port used by the application"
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
