# AKS: the Kubernetes cluster that will run our services (gateway, model stub, ...).
resource "azurerm_kubernetes_cluster" "main" {
  name                      = "aks-${local.name}"
  location                  = azurerm_resource_group.main.location
  resource_group_name       = azurerm_resource_group.main.name
  dns_prefix                = local.name
  sku_tier                  = "Free"
  oidc_issuer_enabled       = true
  workload_identity_enabled = true
  tags                      = local.tags

  default_node_pool {
    name           = "system"
    vm_size        = "Standard_B2s" # small, cheap machine
    node_count     = 1
    vnet_subnet_id = azurerm_subnet.aks.id
  }

  # Manual = we choose the machines ourselves (no automatic node provisioning).
  node_provisioning_profile {
    mode = "Manual"
  }

  identity {
    type = "SystemAssigned"
  }

  network_profile {
    network_plugin      = "azure"
    network_plugin_mode = "overlay"
    service_cidr        = "10.20.0.0/16"
    dns_service_ip      = "10.20.0.10"
  }
}