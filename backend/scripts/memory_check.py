"""Does the backend with the embedding model fit Render's free 512 MB?

Run from backend/, with Docker and the local backend running (it reads 50 recipes
from it): python -m scripts.memory_check

It builds a throwaway Linux image of the backend (the model downloaded during the
build, as on Render), runs it with 512 MB and no swap, embeds 50 recipes in batches
of 5 and 10 questions, then reports the container's peak memory (cgroup
memory.peak, file cache included) and the Python process's own peak (VmHWM).
It fails if the container was killed or peaked above 400 MB. The container and
the image are removed afterward.
"""

import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx

BACKEND = Path(__file__).resolve().parents[1]
API_URL = os.environ.get("API_URL", "http://localhost:8000")
NAME = "recipe-box-memory-check"
PORT = 8001
LIMIT_MB = 400

DOCKERFILE = """\
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
COPY scripts scripts
RUN python -m scripts.download_model
# Exec form, so uvicorn is process 1 and its VmHWM is the backend's own peak.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
"""

QUESTIONS = [
    "What can I cook with eggs in 20 minutes?",
    "a quick chicken dinner",
    "something sweet without an oven",
    "vegetarian main course with beans",
    "What can I make with leftover rice?",
    "a light starter for a summer evening",
    "Which dessert uses chocolate?",
    "spicy dish with lamb",
    "easy breakfast for two",
    "fish recipe that takes under 30 minutes",
]


def docker(*args: str, capture: bool = False) -> str:
    result = subprocess.run(
        ["docker", *args], check=True, text=True, capture_output=capture
    )
    return result.stdout.strip() if capture else ""


def recipe_text(recipe: dict) -> str:
    """Roughly the text n8n will build in 8.2: labelled lines, steps left out."""
    lines = [f"Title: {recipe['title']}"]
    if recipe.get("description"):
        lines.append(f"Description: {recipe['description']}")
    lines.append("Ingredients: " + ", ".join(recipe["ingredients"].splitlines()))
    if recipe["tags"]:
        lines.append("Tags: " + ", ".join(recipe["tags"]))
    if recipe.get("cook_minutes"):
        lines.append(f"Cooking time: {recipe['cook_minutes']} minutes")
    return "\n".join(lines)[:8000]


def build_image() -> None:
    with tempfile.TemporaryDirectory() as folder:
        context = Path(folder)
        # Only what the backend needs: no .venv, no .models, no .env.
        shutil.copy(BACKEND / "requirements.txt", context)
        ignore = shutil.ignore_patterns("__pycache__")
        shutil.copytree(BACKEND / "app", context / "app", ignore=ignore)
        shutil.copytree(BACKEND / "scripts", context / "scripts", ignore=ignore)
        (context / "Dockerfile").write_text(DOCKERFILE)
        docker("build", "--tag", NAME, str(context))


def wait_until_up(url: str) -> None:
    for _ in range(60):
        try:
            httpx.get(f"{url}/docs", timeout=2)
            return
        except httpx.TransportError:
            time.sleep(1)
    raise SystemExit("The container didn't start within 60 seconds.")


def main() -> int:
    recipes = httpx.get(f"{API_URL}/api/recipes", params={"limit": 50}).json()["items"]
    if len(recipes) < 50:
        raise SystemExit(f"Need 50 recipes in the local API, found {len(recipes)}.")
    texts = [recipe_text(recipe) for recipe in recipes]

    print("Building the image (the model is downloaded during the build) ...")
    build_image()
    key = secrets.token_hex(16)
    docker(
        "run", "--detach", "--name", NAME,
        "--memory=512m", "--memory-swap=512m",
        "--publish", f"127.0.0.1:{PORT}:8000",
        # Throwaway values: the embedding endpoint needs no database.
        "--env", "DATABASE_URL=postgresql+psycopg://none:none@localhost:5432/none",
        "--env", f"JWT_SECRET={secrets.token_hex(32)}",
        "--env", f"INGEST_API_KEY={key}",
        NAME,
    )
    try:
        url = f"http://127.0.0.1:{PORT}"
        wait_until_up(url)
        headers = {"X-API-Key": key}
        failed = None
        try:
            for start in range(0, 50, 5):
                body = {"texts": texts[start : start + 5], "kind": "document"}
                response = httpx.post(f"{url}/api/embeddings", json=body, headers=headers, timeout=120)
                response.raise_for_status()
                assert all(len(v) == 768 for v in response.json()["embeddings"])
            print("Embedded 50 recipes in batches of 5.")
            for question in QUESTIONS:
                body = {"texts": [question], "kind": "query"}
                response = httpx.post(f"{url}/api/embeddings", json=body, headers=headers, timeout=60)
                response.raise_for_status()
            print("Embedded 10 questions.")
        except (httpx.HTTPError, AssertionError) as error:
            failed = error

        state = json.loads(docker("inspect", "--format", "{{json .State}}", NAME, capture=True))
        killed = state["OOMKilled"] or not state["Running"]
        peak_mb = rss_mb = None
        if not killed:
            peak = docker("exec", NAME, "cat", "/sys/fs/cgroup/memory.peak", capture=True)
            peak_mb = int(peak) / 1024 / 1024
            status = docker("exec", NAME, "cat", "/proc/1/status", capture=True)
            hwm_kb = next(line.split()[1] for line in status.splitlines() if line.startswith("VmHWM"))
            rss_mb = int(hwm_kb) / 1024

        print(f"Container killed: {'yes' if killed else 'no'} (OOMKilled={state['OOMKilled']})")
        if peak_mb is not None:
            print(f"Container peak (memory.peak, file cache included): {peak_mb:.0f} MB")
            print(f"Backend process peak (VmHWM): {rss_mb:.0f} MB")
        if failed:
            print(f"A request failed: {failed}")
        ok = not killed and not failed and peak_mb <= LIMIT_MB
        print(f"Result: {'PASS' if ok else 'FAIL'} (limit {LIMIT_MB} MB of 512 MB)")
        return 0 if ok else 1
    finally:
        subprocess.run(["docker", "rm", "--force", NAME], capture_output=True)
        subprocess.run(["docker", "rmi", NAME], capture_output=True)


if __name__ == "__main__":
    sys.exit(main())
