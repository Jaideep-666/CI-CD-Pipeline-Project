#!/usr/bin/env bash
set -euo pipefail
url="${1:-http://127.0.0.1:8080}"
# Retry briefly while the freshly deployed container starts.
for attempt in {1..20}; do
  if curl --fail --silent --max-time 3 "$url/health" >/dev/null; then
    break
  fi
  sleep 1
done
status=$(docker inspect --format '{{.State.Status}}' campus-status-app)
[[ "$status" == running ]]
echo "Container: campus-status-app ($status)"
docker inspect --format 'Image ID: {{.Image}}' campus-status-app
docker network inspect --format 'Network: {{.Name}}' campus-status-network
docker port campus-status-app 8080/tcp
home=$(curl --fail --silent --show-error --max-time 5 "$url/")
grep -Fq 'Application is running' <<< "$home"
echo "GET /: HTTP 200; expected homepage text found"
health=$(curl --fail --silent --show-error --max-time 5 "$url/health")
python3 -c 'import json,sys; assert json.loads(sys.argv[1]) == {"status":"ok","service":"campus-status"}' "$health"
echo "GET /health: HTTP 200"
echo "$health"
code=$(curl --silent --show-error --max-time 5 --output /dev/null --write-out '%{http_code}' "$url/missing")
[[ "$code" == 404 ]]
echo "GET /missing: HTTP $code"
echo "Runtime verification passed."
