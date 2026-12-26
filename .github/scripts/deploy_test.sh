#!/usr/bin/env bash
# Tests deploy.sh (step 9.5) with a fake curl first on PATH, so nothing reaches Render.
# Each case sets what the fake answers and checks the exit code and the output.
set -uo pipefail

here=$(cd "$(dirname "$0")" && pwd)
fake_bin=$(mktemp -d)
trap 'rm -rf "$fake_bin"' EXIT

# The fake logs its arguments and answers by URL, the way deploy.sh asks:
# a hook gets "<body>\n<code>", Render's API gets JSON, the health check gets a code.
cat >"$fake_bin/curl" <<'FAKE'
#!/usr/bin/env bash
echo "$*" >>"$CURL_LOG"
case "$*" in
  */deploy/srv-api*) printf '{"deploy":{"id":"dep-api1"}}\n%s' "$HOOK_CODE" ;;
  */deploy/srv-site*) printf '{"deploy":{"id":"dep-site1"}}\n%s' "$HOOK_CODE" ;;
  *api.render.com/v1/services/*) printf '{"status":"%s"}' "$DEPLOY_STATUS" ;;
  */api/health*) printf '%s' "$HEALTH_CODE" ;;
  *) exit 7 ;;
esac
FAKE
chmod +x "$fake_bin/curl"

failures=0

# run_case <name> <expected exit: 0 or 1> <text the output must contain> [VAR=value ...]
run_case() {
  local name=$1 expected=$2 must_contain=$3 output code
  shift 3
  export CURL_LOG
  CURL_LOG=$(mktemp "$fake_bin/log.XXXXXX")  # removed with fake_bin at the end
  output=$(env PATH="$fake_bin:$PATH" \
    API_DEPLOY_HOOK='https://api.render.com/deploy/srv-api?key=HOOKSECRET1' \
    SITE_DEPLOY_HOOK='https://api.render.com/deploy/srv-site?key=HOOKSECRET2' \
    RENDER_API_KEY='KEYSECRET' COMMIT='abc1234' API_URL='https://api.example.com' \
    POLL_SECONDS=0 DEPLOY_TIMEOUT=0 HEALTH_SECONDS=0 HEALTH_TIMEOUT=0 \
    HOOK_CODE=200 DEPLOY_STATUS=live HEALTH_CODE=200 \
    "$@" bash "$here/deploy.sh" 2>&1)
  code=$?
  local problems=()
  [[ $code -eq $expected ]] || problems+=("exit $code, expected $expected")
  [[ $output == *"$must_contain"* ]] || problems+=("output lacks: $must_contain")
  [[ $output == *SECRET* ]] && problems+=("a secret was printed")
  if ((${#problems[@]})); then
    echo "FAIL $name: ${problems[*]}"
    while IFS= read -r line; do echo "    $line"; done <<<"$output"
    failures=$((failures + 1))
  else
    echo "ok   $name"
  fi
}

run_case "both live and healthy" 0 "both services are live"
if ! grep -q 'srv-api?key=HOOKSECRET1&ref=abc1234' "$CURL_LOG" || ! grep -q 'services/srv-site/deploys/dep-site1' "$CURL_LOG"; then
  echo "FAIL the hook gets &ref=<commit> and the status uses the service id from the hook"
  failures=$((failures + 1))
fi
run_case "a failed build fails" 1 "api: the deploy ended as build_failed" DEPLOY_STATUS=build_failed
run_case "a deploy already running fails" 1 "another deploy is already running" HOOK_CODE=202
run_case "a wrong hook fails" 1 "the deploy hook answered 404" HOOK_CODE=404
run_case "a deploy that never finishes fails" 1 "not live after 0 seconds" DEPLOY_STATUS=build_in_progress
run_case "an unhealthy API fails" 1 "did not answer 200" HEALTH_CODE=503

if ((failures)); then
  echo "$failures failed"
  exit 1
fi
echo "all passed"
