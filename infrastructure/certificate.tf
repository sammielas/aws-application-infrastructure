variable "certificate_arn" {
  description = "ARN of the externally provisioned ACM certificate"
  type        = string

  validation {
    condition = can(regex(
      "^arn:aws:acm:us-east-1:000000000000:certificate/[0-9a-f-]+$",
      var.certificate_arn
    ))
    error_message = "Certificate must belong to the local emulator account in us-east-1."
  }
}
