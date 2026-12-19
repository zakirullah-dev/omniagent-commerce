locals {
  name = "omniagent-${var.environment}"

  # Every resource gets these tags (plan sec. 14.5: tag everything).
  tags = {
    project     = "omniagent-commerce"
    environment = var.environment
    owner       = var.owner
    managed_by  = "terraform"
  }
}

# A resource group is one folder in Azure that holds everything for dev.
resource "azurerm_resource_group" "main" {
  name     = "rg-${local.name}"
  location = var.location
  tags     = local.tags
}

# Budget alert first (ADR 0012): email when spend reaches 80% and 100% of the budget.
resource "azurerm_consumption_budget_resource_group" "main" {
  name              = "budget-${local.name}"
  resource_group_id = azurerm_resource_group.main.id
  amount            = var.monthly_budget_usd
  time_grain        = "Monthly"

  time_period {
    start_date = "2027-01-01T00:00:00Z"
  }

  notification {
    operator       = "GreaterThan"
    threshold      = 80
    contact_emails = var.budget_alert_emails
  }

  notification {
    operator       = "GreaterThan"
    threshold      = 100
    contact_emails = var.budget_alert_emails
  }
}

# Used to make globally unique names (storage, key vault, redis).
resource "random_string" "suffix" {
  length  = 5
  upper   = false
  special = false
}

data "azurerm_client_config" "current" {}
