variable "db_allowed_cidrs" {
  description = "Addresses allowed to reach the database from outside Render, such as your own IP as \"1.2.3.4/32\". Set in terraform.tfvars, which git ignores."
  type        = list(string)

  validation {
    condition = length(var.db_allowed_cidrs) > 0 && alltrue([
      for cidr in var.db_allowed_cidrs : can(cidrhost(cidr, 0)) && cidr != "0.0.0.0/0"
    ])
    error_message = "List at least one address with its range, such as \"1.2.3.4/32\", and not 0.0.0.0/0."
  }
}
