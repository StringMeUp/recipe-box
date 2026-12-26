#!/usr/bin/env bash
# Deploys one commit to Render and waits until it's live (step 9.5).
# CI runs it after the tests pass on main. It never prints a hook URL or the key.
#
# Needs: API_DEPLOY_HOOK, SITE_DEPLOY_HOOK (Render deploy hook URLs), RENDER_API_KEY
# (read-only: deploy status), COMMIT (the SHA to deploy), API_URL (the live API).
set -euo pipefail

POLL_SECONDS=${POLL_SECONDS:-15}
DEPLOY_TIMEOUT=${DEPLOY_TIMEOUT:-1200}  # 20 minutes for both builds
HEALTH_SECONDS=${HEALTH_SECONDS:-10}
HEALTH_TIMEOUT=${HEALTH_TIMEOUT:-300}   # 5 minutes for the API to wake up

# To stderr, so the message shows even inside $(...); ::error:: marks it red on GitHub.
fail() {
  echo "::error::$1" >&2
  exit 1
}

# Starts a deploy of $COMMIT and prints "<service id> <deploy id>".
trigger() {
  local name=$1 hook=$2 answer code body deploy_id service_id
  # The hook URL already has ?key=..., so the commit goes on with &ref=.
  answer=$(curl -sS -X POST -w '\n%{http_code}' "${hook}&ref=${COMMIT}") || fail "$name: the deploy hook could not be reached"
  code=${answer##*$'\n'}
  body=${answer%$'\n'*}
  if [[ $code == 202 ]]; then
    fail "$name: another deploy is already running on Render. Wait for it, then re-run this job."
  elif [[ $code != 200 ]]; then
    fail "$name: the deploy hook answered $code"
  fi
  deploy_id=$(jq -r '.deploy.id' <<<"$body")
  # The service id is the srv-... part of the hook URL, so it needs no secret of its own.
  service_id=$(sed -E 's#.*/deploy/(srv-[A-Za-z0-9]+).*#\1#' <<<"$hook")
  echo "$name: deploy $deploy_id started for $COMMIT" >&2
  echo "$service_id $deploy_id"
}

deploy_status() {
  curl -sSf -H "Authorization: Bearer ${RENDER_API_KEY}" -H 'Accept: application/json' \
    "https://api.render.com/v1/services/$1/deploys/$2" | jq -r '.status'
}

# Waits until the deploy is live; fails when it fails or takes too long.
wait_live() {
  local name=$1 service_id=$2 deploy_id=$3 deadline=$((SECONDS + DEPLOY_TIMEOUT)) status
  while true; do
    status=$(deploy_status "$service_id" "$deploy_id") || fail "$name: Render's API refused the status request (check CI_RENDER_API_KEY)"
    echo "$name: $status"
    case $status in
      live) return 0 ;;
      build_failed | update_failed | pre_deploy_failed | canceled | deactivated)
        fail "$name: the deploy ended as $status. The last live version keeps running." ;;
    esac
    ((SECONDS < deadline)) || fail "$name: not live after $DEPLOY_TIMEOUT seconds (last status: $status)"
    sleep "$POLL_SECONDS"
  done
}

wait_healthy() {
  local deadline=$((SECONDS + HEALTH_TIMEOUT)) code
  while true; do
    # Accept: application/json makes Render hold the request while the API wakes up.
    code=$(curl -s -o /dev/null -w '%{http_code}' -m 60 -H 'Accept: application/json' "$API_URL/api/health" || true)
    echo "health: $code"
    [[ $code == 200 ]] && return 0
    ((SECONDS < deadline)) || fail "GET $API_URL/api/health did not answer 200 within $HEALTH_TIMEOUT seconds"
    sleep "$HEALTH_SECONDS"
  done
}

# A plain assignment, so a failed trigger stops the whole script (set -e).
api=$(trigger api "$API_DEPLOY_HOOK")
site=$(trigger site "$SITE_DEPLOY_HOOK")
read -r api_service api_deploy <<<"$api"
read -r site_service site_deploy <<<"$site"
wait_live api "$api_service" "$api_deploy"
wait_live site "$site_service" "$site_deploy"
wait_healthy
echo "Deployed $COMMIT: both services are live and the API is healthy."
