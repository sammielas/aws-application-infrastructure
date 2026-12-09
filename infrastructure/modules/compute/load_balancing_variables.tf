variable "target_group_arns" {
  description = "Target groups managed by the Auto Scaling Group"
  type        = set(string)
  default     = []
}
