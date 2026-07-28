terraform {
  required_version = ">= 1.6.0"
  required_providers {
    kubernetes = {source = "hashicorp/kubernetes", version = "~> 2.30"}
  }
}
provider "kubernetes" {config_path = pathexpand("~/.kube/config")}
resource "kubernetes_namespace" "employee_portal" {
  metadata {name = "employee-portal-tf"}
}
output "namespace" {value = kubernetes_namespace.employee_portal.metadata[0].name}
