#!/usr/bin/env python3
import os
import subprocess
import sys
from pathlib import Path

from watchfiles import watch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
HELM_DIR = PROJECT_ROOT / "infrastructure/helm/user-service"
APP_DIR = PROJECT_ROOT / "app"


def get_kubectl_context() -> str:
    try:
        res = subprocess.run(
            ["kubectl", "config", "current-context"],
            capture_output=True,
            text=True,
            check=True,
        )
        return res.stdout.strip()
    except Exception:
        return ""


def get_minikube_env() -> dict[str, str]:
    """Retrieves Minikube Docker environment variables if active."""
    env = os.environ.copy()
    try:
        res = subprocess.run(
            ["minikube", "docker-env", "--shell", "bash"],
            capture_output=True,
            text=True,
        )
        if res.returncode == 0:
            for line in res.stdout.splitlines():
                if line.startswith("export "):
                    # Export format: export DOCKER_TLS_VERIFY="1"
                    parts = line.replace("export ", "").split("=", 1)
                    if len(parts) == 2:
                        key = parts[0].strip()
                        val = parts[1].strip().strip('"')
                        env[key] = val
    except Exception:
        pass
    return env


def build_and_deploy(context: str, changed_paths: set[str]):
    print("\n--- Change detected! Rebuilding and redeploying ---")

    is_helm_change = any(Path(p).is_relative_to(HELM_DIR) for p in changed_paths)

    is_minikube = "minikube" in context
    is_kind = "kind" in context

    # 1. Build Docker image
    print(f"Building Docker image (target context: {context})...")
    build_env = get_minikube_env() if is_minikube else os.environ.copy()

    try:
        subprocess.run(
            ["docker", "build", "-t", "user-service:latest", "."],
            cwd=str(PROJECT_ROOT),
            env=build_env,
            check=True,
        )
        print("Docker build successful!")
    except subprocess.CalledProcessError as e:
        print(f"Docker build failed: {e}")
        return

    # 2. Load image into Kind if needed
    if is_kind:
        print("Kind cluster detected. Loading Docker image into Kind...")
        try:
            subprocess.run(
                ["kind", "load", "docker-image", "user-service:latest"],
                check=True,
            )
        except subprocess.CalledProcessError as e:
            print(f"Failed to load image into Kind: {e}")
            return

    # 3. If Helm files changed, upgrade Helm release. Otherwise, just restart the deployment.
    if is_helm_change:
        print("Helm templates/values changed. Running helm upgrade...")
        try:
            subprocess.run(
                [
                    "helm",
                    "upgrade",
                    "--install",
                    "user-service",
                    "./infrastructure/helm/user-service",
                    "-f",
                    "./infrastructure/helm/user-service/values.localstack.yaml",
                ],
                cwd=str(PROJECT_ROOT),
                check=True,
            )
            print("Helm release updated successfully!")
        except subprocess.CalledProcessError as e:
            print(f"Helm upgrade failed: {e}")
            return
    else:
        print("App code changed. Restarting deployment to reload pods...")
        try:
            subprocess.run(
                ["kubectl", "rollout", "restart", "deployment/user-service"],
                check=True,
            )
            print("Deployment restart triggered successfully!")
        except subprocess.CalledProcessError as e:
            print(f"Kubectl rollout restart failed: {e}")
            return


def main():
    context = get_kubectl_context()
    if not context:
        print("Error: Could not retrieve active kubectl context. Is Kubernetes running?")
        sys.exit(1)

    print("====================================================")
    print(" Kubernetes Continuous Deployment Active")
    print(f" Cluster Context: {context}")
    print(" Watching folders: 'app/' and 'infrastructure/helm/'")
    print(" Press Ctrl+C to stop.")
    print("====================================================")

    # Watch both directories
    for changes in watch(str(APP_DIR), str(HELM_DIR)):
        changed_paths = {c[1] for c in changes}
        build_and_deploy(context, changed_paths)


if __name__ == "__main__":
    main()
