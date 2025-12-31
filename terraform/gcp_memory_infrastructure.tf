# GCP Memory & Context Engineering Infrastructure
# Terraform configuration for HomeView AI production deployment

terraform {
  required_version = ">= 1.5.0"
  
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
  
  backend "gcs" {
    bucket = "homerview-terraform-state"
    prefix = "memory-infrastructure"
  }
}

# Variables
variable "project_id" {
  description = "GCP Project ID"
  type        = string
  default     = "homerview-ai-prod"
}

variable "region" {
  description = "GCP Region"
  type        = string
  default     = "us-central1"
}

variable "environment" {
  description = "Environment (dev, staging, prod)"
  type        = string
  default     = "prod"
}

variable "db_tier" {
  description = "Cloud SQL instance tier"
  type        = string
  default     = "db-custom-2-8192"  # 2 vCPU, 8GB RAM
}

# Provider configuration
provider "google" {
  project = var.project_id
  region  = var.region
}

# Enable required APIs
resource "google_project_service" "required_apis" {
  for_each = toset([
    "sqladmin.googleapis.com",
    "compute.googleapis.com",
    "servicenetworking.googleapis.com",
    "aiplatform.googleapis.com",
    "firestore.googleapis.com",
  ])
  
  service            = each.value
  disable_on_destroy = false
}

# VPC Network
resource "google_compute_network" "homerview_vpc" {
  name                    = "homerview-vpc-${var.environment}"
  auto_create_subnetworks = false
}

# Subnet
resource "google_compute_subnetwork" "homerview_subnet" {
  name          = "homerview-subnet-${var.environment}"
  ip_cidr_range = "10.0.0.0/24"
  region        = var.region
  network       = google_compute_network.homerview_vpc.id
}

# Private IP allocation for Cloud SQL
resource "google_compute_global_address" "private_ip_address" {
  name          = "homerview-sql-private-ip-${var.environment}"
  purpose       = "VPC_PEERING"
  address_type  = "INTERNAL"
  prefix_length = 16
  network       = google_compute_network.homerview_vpc.id
}

# VPC Peering for Cloud SQL
resource "google_service_networking_connection" "private_vpc_connection" {
  network                 = google_compute_network.homerview_vpc.id
  service                 = "servicenetworking.googleapis.com"
  reserved_peering_ranges = [google_compute_global_address.private_ip_address.name]
}

# Cloud SQL PostgreSQL Instance
resource "google_sql_database_instance" "homerview_memory" {
  name             = "homerview-memory-${var.environment}"
  database_version = "POSTGRES_16"
  region           = var.region
  
  depends_on = [google_service_networking_connection.private_vpc_connection]
  
  settings {
    tier              = var.db_tier
    availability_type = var.environment == "prod" ? "REGIONAL" : "ZONAL"
    disk_type         = "PD_SSD"
    disk_size         = 100  # GB
    disk_autoresize   = true
    
    # Backup configuration
    backup_configuration {
      enabled                        = true
      start_time                     = "03:00"
      point_in_time_recovery_enabled = true
      transaction_log_retention_days = 7
      backup_retention_settings {
        retained_backups = 30
      }
    }
    
    # Maintenance window
    maintenance_window {
      day          = 7  # Sunday
      hour         = 3
      update_track = "stable"
    }
    
    # IP configuration
    ip_configuration {
      ipv4_enabled    = false
      private_network = google_compute_network.homerview_vpc.id
      require_ssl     = true
    }
    
    # Database flags for pgvector
    database_flags {
      name  = "cloudsql.enable_pgvector"
      value = "on"
    }
    
    database_flags {
      name  = "max_connections"
      value = "200"
    }
    
    database_flags {
      name  = "shared_buffers"
      value = "262144"  # 256MB in 8KB pages
    }
    
    database_flags {
      name  = "effective_cache_size"
      value = "1048576"  # 1GB in 8KB pages
    }
    
    database_flags {
      name  = "maintenance_work_mem"
      value = "65536"  # 64MB in KB
    }
    
    # Insights configuration
    insights_config {
      query_insights_enabled  = true
      query_string_length     = 1024
      record_application_tags = true
      record_client_address   = true
    }
  }
  
  deletion_protection = var.environment == "prod" ? true : false
}

# Database
resource "google_sql_database" "homerview_memory_db" {
  name     = "homerview_memory"
  instance = google_sql_database_instance.homerview_memory.name
}

# Database user
resource "google_sql_user" "homerview_app_user" {
  name     = "homerview_app"
  instance = google_sql_database_instance.homerview_memory.name
  password = random_password.db_password.result
}

# Random password for database
resource "random_password" "db_password" {
  length  = 32
  special = true
}

# Store password in Secret Manager
resource "google_secret_manager_secret" "db_password" {
  secret_id = "homerview-db-password-${var.environment}"
  
  replication {
    auto {}
  }
}

resource "google_secret_manager_secret_version" "db_password" {
  secret      = google_secret_manager_secret.db_password.id
  secret_data = random_password.db_password.result
}

# Firestore (already exists, just reference)
# No Terraform resource needed - managed separately

# Outputs
output "db_instance_connection_name" {
  description = "Cloud SQL instance connection name"
  value       = google_sql_database_instance.homerview_memory.connection_name
}

output "db_private_ip" {
  description = "Cloud SQL private IP address"
  value       = google_sql_database_instance.homerview_memory.private_ip_address
}

output "db_name" {
  description = "Database name"
  value       = google_sql_database.homerview_memory_db.name
}

output "db_user" {
  description = "Database user"
  value       = google_sql_user.homerview_app_user.name
  sensitive   = true
}

output "db_password_secret" {
  description = "Secret Manager secret name for database password"
  value       = google_secret_manager_secret.db_password.secret_id
}

# Usage instructions
# 
# 1. Initialize Terraform:
#    terraform init
#
# 2. Plan deployment:
#    terraform plan -var="environment=prod"
#
# 3. Apply configuration:
#    terraform apply -var="environment=prod"
#
# 4. Get connection string:
#    terraform output db_instance_connection_name
#
# 5. Connect via Cloud SQL Proxy:
#    cloud-sql-proxy $(terraform output -raw db_instance_connection_name)
#
# 6. Get database password:
#    gcloud secrets versions access latest --secret="homerview-db-password-prod"
#
# 7. Apply schema:
#    psql -h localhost -U homerview_app -d homerview_memory -f ../docs/GCP_ALLOYDB_SCHEMA.sql

