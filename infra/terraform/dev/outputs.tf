output "resource_group_name" {
  value = azurerm_resource_group.main.name
}

output "postgres_host" {
  value = azurerm_postgresql_flexible_server.main.fqdn
}

output "redis_host" {
  value = azurerm_managed_redis.main.hostname
}

output "key_vault_uri" {
  value = azurerm_key_vault.main.vault_uri
}

output "aks_cluster_name" {
  value = azurerm_kubernetes_cluster.main.name
}