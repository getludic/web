#!/usr/bin/env bash
# Build the Docker image and push it: scripts/push_image.sh <image>
#
# The base images come from public registries with anonymous limits shared by all
# GitHub runners ("toomanyrequests"), so a failed build is tried again after 30,
# 60 and 120 seconds. A build that is really broken fails after the last attempt.
set -euo pipefail

image=$1

for pause in 30 60 120 0; do
  # --provenance=false: Lambda doesn't accept OCI attestation manifests.
  # --platform linux/amd64: must match aws_lambda_function.architectures.
  if docker buildx build \
    --platform linux/amd64 \
    --provenance=false \
    --push \
    -t "$image" \
    .; then
    exit 0
  fi
  if [ "$pause" -gt 0 ]; then
    echo "::warning::The build failed, next attempt in $pause seconds"
    sleep "$pause"
  fi
done

echo "::error::The build failed in all attempts"
exit 1
