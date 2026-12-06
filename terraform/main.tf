terraform {
  required_version = ">= 1.6.0, < 2.0.0"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {
  host = var.docker_host
}

variable "docker_host" {
  description = "Docker daemon socket on the deployment machine."
  type        = string
  default     = "unix:///var/run/docker.sock"
}

variable "image_id" {
  description = "ID of the application image built before Terraform runs."
  type        = string
}

resource "docker_network" "app" {
  name = "campus-status-network"
}

resource "docker_container" "app" {
  name  = "campus-status-app"
  image = var.image_id

  networks_advanced {
    name = docker_network.app.name
  }

  ports {
    internal = 8080
    external = 8080
    ip       = "127.0.0.1"
  }
}

output "container_name" {
  value = docker_container.app.name
}

output "network_name" {
  value = docker_network.app.name
}

output "application_url" {
  value = "http://127.0.0.1:8080"
}
