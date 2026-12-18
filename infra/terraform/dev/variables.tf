variable "subscription_id" {
  description = "Azure subscription to build in. Only needed for plan/apply, not validate."
  type        = string
  default     = null
}

variable "location" {
  description = "Azure region for every resource."
  type        = string
  default     = "westeurope"
}

variable "environment" {
  description = "Environment name, used in names and tags."
  type        = string
  default     = "dev"
}

variable "owner" {
  description = "Who owns these resources (tag), so costs can be traced."
  type        = string
  default     = "zakirullah-dev"
}

variable "monthly_budget_usd" {
  description = "Monthly budget for the dev resource group. An email goes out at 80% and 100%."
  type        = number
  default     = 50
}

variable "budget_alert_emails" {
  description = "Who gets the budget alert emails."
  type        = list(string)
  default     = []
}