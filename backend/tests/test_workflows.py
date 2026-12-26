"""The exported n8n workflows run on n8n Cloud, which blocks $env (step 9.3).

They take the ingest key and the webhook secrets from n8n credentials, and the
backend call waits for the free Render API to wake up (Accept: application/json,
a 120 s timeout and retries).
"""

import json
from pathlib import Path

import pytest

N8N = Path(__file__).resolve().parents[2] / "n8n"
LIVE_API = "https://recipe-box-api-ahnr.onrender.com"

# file -> (the Webhook node's credential, the node that calls the backend)
WORKFLOWS = {
    "import-recipes.json": ("Import webhook secret", "Send to backend"),
    "embed-recipes.json": ("Embed webhook secret", "Get vectors"),
    "ask-agent.json": ("Ask webhook secret", "Embed question"),
}


def load(name):
    return json.loads((N8N / name).read_text())


def node(workflow, name):
    return next(n for n in workflow["nodes"] if n["name"] == name)


@pytest.mark.parametrize("name", WORKFLOWS)
def test_no_workflow_reads_env(name):
    assert "$env" not in (N8N / name).read_text()


@pytest.mark.parametrize("name", WORKFLOWS)
def test_the_webhook_checks_its_secret_with_header_auth(name):
    workflow = load(name)
    webhook = node(workflow, "Webhook")

    assert webhook["parameters"]["authentication"] == "headerAuth"
    assert webhook["credentials"] == {"httpHeaderAuth": {"name": WORKFLOWS[name][0]}}
    # The old If check is gone, so nothing else answers for the secret.
    assert all(n["type"] != "n8n-nodes-base.if" for n in workflow["nodes"])


@pytest.mark.parametrize("name", WORKFLOWS)
def test_the_backend_call_uses_the_ingest_key_credential_and_retries(name):
    http = node(load(name), WORKFLOWS[name][1])
    params = http["parameters"]

    assert params["url"].startswith(LIVE_API + "/api/")
    assert params["authentication"] == "genericCredentialType"
    assert params["genericAuthType"] == "httpHeaderAuth"
    assert http["credentials"] == {"httpHeaderAuth": {"name": "Recipe Box ingest key"}}
    assert "X-API-Key" not in json.dumps(params)
    # n8n's default Accept includes text/html, and Render answers that with an instant 503
    # "Application loading" page while the free API sleeps. JSON only makes Render wait.
    assert params["headerParameters"]["parameters"] == [{"name": "Accept", "value": "application/json"}]
    assert http["retryOnFail"] is True
    assert http["maxTries"] == 3
    assert params["options"]["timeout"] == 120_000


@pytest.mark.parametrize("name", WORKFLOWS)
def test_credentials_are_named_without_ids_or_secrets(name):
    for n in load(name)["nodes"]:
        for credential in (n.get("credentials") or {}).values():
            assert set(credential) == {"name"}
