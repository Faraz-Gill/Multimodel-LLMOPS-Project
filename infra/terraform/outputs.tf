output "alb_dns_name" {
  value = aws_lb.main.dns_name
}

output "ui_url" {
  value = "http://${aws_lb.main.dns_name}"
}

output "api_url" {
  value = "http://${aws_lb.main.dns_name}/api"
}

output "ecr_api_repo" {
  value = aws_ecr_repository.api.repository_url
}

output "ecr_ui_repo" {
  value = aws_ecr_repository.ui.repository_url
}

output "s3_bucket" {
  value = aws_s3_bucket.uploads.bucket
}