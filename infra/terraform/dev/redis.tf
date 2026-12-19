# Azure Managed Redis. The older "Azure Cache for Redis" is being retired (Sept 2028),
# so we start on its replacement. Balanced_B0 is the smallest size.
resource "azurerm_managed_redis" "main" {
  name                      = "redis-${local.name}-${random_string.suffix.result}"
  resource_group_name       = azurerm_resource_group.main.name
  location                  = azurerm_resource_group.main.location
  sku_name                  = "Balanced_B0"
  high_availability_enabled = false
  tags                      = local.tags

  default_database {
    access_keys_authentication_enabled = false # sign in with Azure identity, not a shared key
    eviction_policy                    = "NoEviction"
  }
}