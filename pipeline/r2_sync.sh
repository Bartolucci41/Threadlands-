#!/usr/bin/env bash
# Copy map data to the Threadlands data store (Cloudflare R2). Needs R2_ENDPOINT, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY.
# Usage: pipeline/r2_sync.sh detail            (all block-level detail)
#        pipeline/r2_sync.sh detail/mexico-city (one place)
set -euo pipefail
# Paused 2026-12-01 to keep Threadlands at zero cost. Set R2_ENABLED=1 in the workflow to upload again.
if [ "${R2_ENABLED:-0}" != "1" ]; then echo "R2 uploads are paused; skipping."; exit 0; fi
if [ -z "${R2_ENDPOINT:-}" ] || [ -z "${R2_ACCESS_KEY_ID:-}" ]; then echo "R2 is not set up yet; skipping the upload."; exit 0; fi
export AWS_ACCESS_KEY_ID="$R2_ACCESS_KEY_ID" AWS_SECRET_ACCESS_KEY="$R2_SECRET_ACCESS_KEY" AWS_DEFAULT_REGION=auto
BUCKET="${R2_BUCKET:-threadlands-data}"
for p in "$@"; do
  [ -d "data/$p" ] || { echo "no data/$p"; continue; }
  aws s3 sync "data/$p" "s3://$BUCKET/$p" --endpoint-url "$R2_ENDPOINT" --size-only --no-progress \
    --content-type application/json --cache-control "public, max-age=3600"
  echo "Uploaded data/$p to R2."
done
