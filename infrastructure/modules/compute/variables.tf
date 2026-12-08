variable "name" {
  description = "Name prefix for application compute resources"
  type        = string
}

variable "ami_id" {
  description = "AMI ID used by application instances"
  type        = string
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.micro"
}

variable "security_group_id" {
  description = "Security group ID for application instances"
  type        = string
}

variable "root_device_name" {
  description = "Root device name of the selected AMI"
  type        = string
  default     = "/dev/xvda"
}

variable "root_volume_size" {
  description = "Root EBS volume size in GiB"
  type        = number
  default     = 10

  validation {
    condition = (
      var.root_volume_size >= 8 &&
      floor(var.root_volume_size) == var.root_volume_size
    )
    error_message = "Root volume size must be an integer of at least 8 GiB."
  }
}

variable "tags" {
  description = "Common resource tags"
  type        = map(string)
  default     = {}
}
