# /// script
# dependencies = [
#   "openai>=1.0",
#   "azure-core>=1.30",
#   "azure-identity",
# ]
# ///
"""
deploy_model.py — Deploy fine-tuned models on Microsoft Foundry via ARM REST API.

Supports all model families with correct format/SKU mapping.

Usage:
  python deploy_model.py --model-id "ft:gpt-4.1-mini-2025-04-14:..." --name "my-ft-eval" --capacity 100
  python deploy_model.py --model-id "ft:gpt-oss-20b:..." --name "oss-eval" --format Microsoft --sku GlobalStandard
  python deploy_model.py --delete --name "my-ft-eval"
  python deploy_model.py --list
"""

import os
from urllib.parse import quote
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except (AttributeError, OSError):
    pass  # Stream not reconfigurable (older Python or non-tty); default encoding is fine
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HelpOnErrorParser

from azure.core import PipelineClient
from azure.core.exceptions import AzureError, ServiceRequestError, ServiceResponseError
from azure.core.pipeline.policies import BearerTokenCredentialPolicy
from azure.core.rest import HttpRequest
from azure.identity import AzureCliCredential

# Default Azure resource coordinates — override with env vars or args
DEFAULT_SUB = os.environ.get("AZURE_SUBSCRIPTION_ID", "")
DEFAULT_RG = os.environ.get("AZURE_RESOURCE_GROUP", "")
DEFAULT_ACCOUNT = os.environ.get("AZURE_COGSERVICES_ACCOUNT", "")

# Model format auto-detection rules
FORMAT_RULES = [
    (lambda m: "oss-20b" in m.lower() or "oss20b" in m.lower(), "Microsoft", "GlobalStandard"),
    (lambda m: "ministral" in m.lower() or "mistral" in m.lower(), "Mistral AI", "GlobalStandard"),
    (lambda m: "llama" in m.lower() or "meta" in m.lower(), "Meta", "GlobalStandard"),
    (lambda m: "qwen" in m.lower() or "alibaba" in m.lower(), "Alibaba", "GlobalStandard"),
    (lambda m: True, "OpenAI", "Standard"),  # Default fallback
]


def arm_client():
    """Use the signed-in Azure CLI on PATH. Omit redirect and retry policies."""
    endpoint = "https://management.azure.com"
    auth = BearerTokenCredentialPolicy(AzureCliCredential(process_timeout=30), endpoint + "/.default")
    return PipelineClient(base_url=endpoint, policies=[auth])


def arm_url(sub, rg, account, deploy_name=None):
    """Build the ARM REST API URL."""
    def segment(value):
        if not value or value in {".", ".."} or any(c in value for c in "/\\?#%"):
            raise ValueError("Expected one Azure resource name per path segment")
        return quote(value, safe="")

    base = (f"https://management.azure.com/subscriptions/{segment(sub)}"
            f"/resourceGroups/{segment(rg)}"
            f"/providers/Microsoft.CognitiveServices/accounts/{segment(account)}"
            f"/deployments")
    if deploy_name is not None:
        base += f"/{segment(deploy_name)}"
    return base + "?api-version=2024-10-01"


def detect_format(model_id):
    """Auto-detect model format and SKU from model ID."""
    for check, fmt, sku in FORMAT_RULES:
        if check(model_id):
            return fmt, sku
    return "OpenAI", "Standard"


def create_deployment(client, sub, rg, account, name, model_id, model_format, sku, capacity):
    """Create a deployment via ARM REST API."""
    url = arm_url(sub, rg, account, name)

    body = {
        "sku": {"name": sku, "capacity": capacity},
        "properties": {
            "model": {
                "format": model_format,
                "name": model_id,
                "version": "1",
            }
        },
    }

    resp = client.send_request(HttpRequest("PUT", url, json=body),
                               connection_timeout=10, read_timeout=120)

    if resp.status_code in (200, 201):
        print(f"✅ Deployment '{name}' created (format={model_format}, sku={sku}, capacity={capacity})")
        return True
    else:
        print(f"❌ Deployment failed ({resp.status_code})")
        return False


def wait_for_deployment(client, sub, rg, account, name, timeout=600, poll_interval=15):
    """Wait for deployment to reach 'Succeeded' state."""
    url = arm_url(sub, rg, account, name)
    start = time.time()

    while time.time() - start < timeout:
        try:
            resp = client.send_request(HttpRequest("GET", url), connection_timeout=10, read_timeout=60)
        except (ServiceRequestError, ServiceResponseError):
            print(f"  ⚠️ Polling error — retrying in {poll_interval}s")
            time.sleep(poll_interval)
            continue
        if 300 <= resp.status_code < 400:
            print("Deployment polling stopped because ARM returned a redirect.")
            return False
        if resp.status_code == 200:
            try:
                state = resp.json().get("properties", {}).get("provisioningState", "Unknown")
            except (ValueError, KeyError):
                state = "Unknown"
            print(f"  Status: {state}")
            if state == "Succeeded":
                return True
            if state in ("Failed", "Canceled"):
                print(f"  Deployment {state}.")
                return False
        time.sleep(poll_interval)

    print(f"  Timed out after {timeout}s")
    return False


def delete_deployment(client, sub, rg, account, name):
    """Delete a deployment."""
    url = arm_url(sub, rg, account, name)
    resp = client.send_request(HttpRequest("DELETE", url), connection_timeout=10, read_timeout=60)
    if resp.status_code in (200, 202, 204):
        print(f"✅ Deployment '{name}' deleted.")
    else:
        sys.exit(f"❌ Delete failed ({resp.status_code})")


def list_deployments(client, sub, rg, account):
    """List all deployments."""
    url = arm_url(sub, rg, account)
    resp = client.send_request(HttpRequest("GET", url), connection_timeout=10, read_timeout=60)
    if resp.status_code != 200:
        sys.exit(f"❌ Failed to list deployments ({resp.status_code})")

    try:
        deployments = resp.json().get("value", [])
    except (ValueError, KeyError):
        sys.exit("Failed to parse deployment list.")
        return
    if not deployments:
        print("No deployments found.")
        return

    print(f"{'Name':<40} {'Model':<40} {'SKU':<15} {'State':<15}")
    print("─" * 110)
    for d in deployments:
        name = d.get("name", "?")
        model = d.get("properties", {}).get("model", {}).get("name", "?")
        sku = d.get("sku", {}).get("name", "?")
        state = d.get("properties", {}).get("provisioningState", "?")
        print(f"{name:<40} {model:<40} {sku:<15} {state:<15}")


def main():
    parser = HelpOnErrorParser(description="Deploy fine-tuned models on Microsoft Foundry")
    parser.add_argument("--sub", default=DEFAULT_SUB, help="Azure subscription ID")
    parser.add_argument("--rg", default=DEFAULT_RG, help="Resource group")
    parser.add_argument("--account", default=DEFAULT_ACCOUNT, help="Cognitive Services account")

    # Actions
    parser.add_argument("--list", action="store_true", help="List all deployments")
    parser.add_argument("--delete", action="store_true", help="Delete a deployment")
    parser.add_argument("--wait", action="store_true", help="Wait for deployment to succeed")

    # Deployment config
    parser.add_argument("--name", help="Deployment name (max 64 chars, alphanumeric + hyphens)")
    parser.add_argument("--model-id", help="Fine-tuned model ID (e.g., ft:gpt-4.1-mini:...)")
    parser.add_argument("--format", help="Model format (auto-detected if not specified)")
    parser.add_argument("--sku", help="SKU name (auto-detected if not specified)")
    parser.add_argument("--capacity", type=int, default=100, help="TPM capacity in thousands")

    args = parser.parse_args()

    if not all([args.sub, args.rg, args.account]):
        print("Error: Set --sub/--rg/--account or AZURE_SUBSCRIPTION_ID/AZURE_RESOURCE_GROUP/AZURE_COGSERVICES_ACCOUNT")
        sys.exit(1)

    try:
        with arm_client() as client:
            run(client, args)
    except AzureError:
        sys.exit("ARM request failed. Check Azure CLI sign-in, permissions and connectivity.")


def run(client, args):
    if args.list:
        list_deployments(client, args.sub, args.rg, args.account)
        return

    if not args.name:
        print("Error: --name required for create/delete/wait")
        sys.exit(1)

    if args.delete:
        delete_deployment(client, args.sub, args.rg, args.account, args.name)
        return

    if args.wait and not args.model_id:
        # Wait-only mode: poll an existing deployment
        success = wait_for_deployment(client, args.sub, args.rg, args.account, args.name)
        sys.exit(0 if success else 1)

    if not args.model_id:
        print("Error: --model-id required for create")
        sys.exit(1)

    # Auto-detect format/SKU if not specified
    model_format = args.format
    sku = args.sku
    if not model_format or not sku:
        auto_fmt, auto_sku = detect_format(args.model_id)
        model_format = model_format or auto_fmt
        sku = sku or auto_sku
        print(f"Auto-detected: format={model_format}, sku={sku}")

    created = create_deployment(client, args.sub, args.rg, args.account, args.name,
                      args.model_id, model_format, sku, args.capacity)

    if not created or (args.wait and not wait_for_deployment(client, args.sub, args.rg, args.account, args.name)):
        sys.exit(1)


if __name__ == "__main__":
    main()
