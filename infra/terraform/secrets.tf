resource "aws_secretsmanager_secret" "app" {
  name = "${var.project_name}/app-secrets"
  tags = local.tags
}

resource "aws_secretsmanager_secret_version" "app" {
  secret_id = aws_secretsmanager_secret.app.id
  secret_string = jsonencode({
    USE_LOCAL_MOCK                     = "true"
    GROQ_API_KEY                       = var.groq_api_key
    GROQ_MODEL                         = var.groq_model
    AZURE_OPENAI_ENDPOINT              = var.azure_openai_endpoint
    AZURE_OPENAI_API_KEY               = var.azure_openai_api_key
    AZURE_OPENAI_API_VERSION           = var.azure_openai_api_version
    AZURE_OPENAI_DEPLOYMENT            = var.azure_openai_deployment
    AZURE_SEARCH_ENDPOINT              = var.azure_search_endpoint
    AZURE_SEARCH_API_KEY               = var.azure_search_api_key
    AZURE_SEARCH_INDEX_NAME            = var.azure_search_index_name
    STORAGE_BACKEND                    = "s3"
    S3_BUCKET                          = aws_s3_bucket.uploads.bucket
    AWS_REGION                         = var.aws_region
  })
}