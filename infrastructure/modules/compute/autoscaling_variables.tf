variable "private_subnet_ids" {
  description = "Private subnets used by the Auto Scaling Group"
  type        = list(string)

  validation {
    condition     = length(distinct(var.private_subnet_ids)) >= 2
    error_message = "At least two distinct private subnets are required."
  }
}

variable "capacity" {
  description = "Minimum, desired and maximum instance capacity"

  type = object({
    min     = number
    desired = number
    max     = number
  })

  default = {
    min     = 2
    desired = 2
    max     = 4
  }

  validation {
    condition = (
      var.capacity.min >= 2 &&
      var.capacity.min <= var.capacity.desired &&
      var.capacity.desired <= var.capacity.max &&
      floor(var.capacity.min) == var.capacity.min &&
      floor(var.capacity.desired) == var.capacity.desired &&
      floor(var.capacity.max) == var.capacity.max
    )

    error_message = "Capacity must use integers and satisfy 2 <= min <= desired <= max."
  }
}
