variable "aws_region" {
  default = "eu-central-1"
}

variable "project_name" {
  default = "brand-guardian"
}

variable "environment" {
  default = "prod"
}

variable "container_cpu" {
  default = 512  # 0.5 vCPU
}

variable "container_memory" {
  default = 1024 # 1 GB
}

variable "ui_cpu" {
  default = 256
}

variable "ui_memory" {
  default = 512
}

variable "desired_count_api" {
  default = 1
}

variable "desired_count_ui" {
  default = 1
}

variable "groq_api_key" {
  sensitive = true
  type      = string
}

variable "groq_model" {
  default = "llama-3.3-70b-versatile"
}

variable "azure_openai_endpoint" {
  default = ""
}
variable "azure_openai_api_key" {
  default   = ""
  sensitive = true
}
variable "azure_openai_deployment" {
  default = ""
}
variable "azure_openai_api_version" {
  default = "2024-02-01"
}
variable "azure_search_endpoint" {
  default = ""
}
variable "azure_search_api_key" {
  default   = ""
  sensitive = true
}
variable "azure_search_index_name" {
  default = ""
}