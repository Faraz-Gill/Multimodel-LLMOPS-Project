#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../terraform"

terraform init
terraform plan -out=tfplan
terraform apply -auto-approve tfplan

echo "✅ Infrastructure applied."
echo "Re-run 'aws ecs update-service --force-new-deployment' if you just pushed new images."

# Force ECS to pull the new images
CLUSTER="brand-guardian-cluster"
aws ecs update-service --cluster "$CLUSTER" --service brand-guardian-api --force-new-deployment --region eu-central-1 >/dev/null
aws ecs update-service --cluster "$CLUSTER" --service brand-guardian-ui  --force-new-deployment --region eu-central-1 >/dev/null
echo "✅ Services restarted with new images."