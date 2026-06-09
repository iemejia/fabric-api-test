"""Create an Ontology workspace, create an ontology, and list all ontologies."""

from __future__ import annotations

from azure.core.exceptions import ResourceExistsError
from azure.identity import DefaultAzureCredential
from microsoft_fabric_api import FabricClient
from microsoft_fabric_api.generated.core.models import CreateWorkspaceRequest
from microsoft_fabric_api.generated.ontology.models import CreateOntologyRequest


WORKSPACE_NAME = "Ontology-Workspace"
ONTOLOGY_NAME = "sample_ontology"
# Reuse the capacity ID from your existing workspaces
CAPACITY_ID = "afdf5707-dde2-41ef-9d98-df65aa40eb7f"


def get_or_create_workspace(client: FabricClient) -> str:
    """Get existing ontology workspace or create a new one. Returns workspace ID."""
    # Check if it already exists
    workspaces = list(client.core.workspaces.list_workspaces())
    for ws in workspaces:
        if ws.display_name == WORKSPACE_NAME:
            print(f"Workspace '{WORKSPACE_NAME}' already exists (ID: {ws.id})")
            return ws.id

    # Create the workspace
    print(f"Creating workspace '{WORKSPACE_NAME}'...")
    request = CreateWorkspaceRequest(
        display_name=WORKSPACE_NAME,
        description="Workspace for ontology experiments",
        capacity_id=CAPACITY_ID,
    )
    workspace = client.core.workspaces.create_workspace(request)
    print(f"Created workspace '{workspace.display_name}' (ID: {workspace.id})")
    return workspace.id


def create_ontology(client: FabricClient, workspace_id: str) -> None:
    """Create a sample ontology in the given workspace."""
    print(f"Creating ontology '{ONTOLOGY_NAME}'...")
    request = CreateOntologyRequest(
        display_name=ONTOLOGY_NAME,
        description="A sample ontology created via the Fabric Python SDK",
    )
    try:
        ontology = client.ontology.items.create_ontology(workspace_id, request)
        print(f"Created ontology '{ontology.display_name}' (ID: {ontology.id})")
    except ResourceExistsError:
        print(f"Ontology '{ONTOLOGY_NAME}' already exists — skipping creation.")


def list_ontologies(client: FabricClient, workspace_id: str) -> None:
    """List all ontologies in the workspace."""
    print(f"\nAll ontologies in workspace '{WORKSPACE_NAME}':\n")
    ontologies = list(client.ontology.items.list_ontologies(workspace_id))

    if not ontologies:
        print("  (no ontologies found)")
        return

    for ont in ontologies:
        print(f"  - {ont.display_name}")
        print(f"    ID:          {ont.id}")
        print(f"    Description: {ont.description or '(none)'}")
        print()

    print(f"Total: {len(ontologies)} ontology(ies)")


def main() -> None:
    """Create a workspace, add an ontology, and list all ontologies."""
    credential = DefaultAzureCredential(exclude_interactive_browser_credential=False)
    client = FabricClient(credential)

    print("Connecting to Microsoft Fabric...\n")

    # Step 1: Get or create the ontology workspace
    workspace_id = get_or_create_workspace(client)
    print()

    # Step 2: Create a sample ontology
    create_ontology(client, workspace_id)

    # Step 3: List all ontologies in the workspace
    list_ontologies(client, workspace_id)


if __name__ == "__main__":
    main()
