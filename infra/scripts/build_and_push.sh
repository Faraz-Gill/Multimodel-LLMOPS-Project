#!/usr/bin/env bash
set -euo pipefail

AWS_REGION="${AWS_REGION:-eu-central-1}"
PROJECT_NAME="${PROJECT_NAME:-brand-guardian}"
AWS_ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text)"
REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

# Login to ECR
aws ecr get-login-password --region "$AWS_REGION" | \
  docker login --username AWS --password-stdin "$REGISTRY"

# Build & push API
docker buildx build --platform linux/amd64 -f Dockerfile.api -t "${REGISTRY}/${PROJECT_NAME}-api:latest" --push .

# Build & push UI
docker buildx build --platform linux/amd64 -f Dockerfile.ui -t "${REGISTRY}/${PROJECT_NAME}-ui:latest" --push .

echo "✅ Pushed both images to ${REGISTRY}"