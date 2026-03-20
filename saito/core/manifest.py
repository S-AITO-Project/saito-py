import yaml
import hashlib
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class ToolIdentity:
    name: str
    version: str
    developer_signature: Optional[str] = None


@dataclass
class Capabilities:
    network_allowed: List[str] = field(default_factory=list)
    network_forbidden: List[str] = field(default_factory=list)
    filesystem_mode: str = "none"
    restricted_paths: List[str] = field(default_factory=list)


@dataclass
class SecurityPolicy:
    human_in_the_loop: bool = True
    reasoning_required: bool = True
    kill_switch_endpoint: Optional[str] = None


@dataclass
class SAITOManifest:
    saito_version: str
    identity: ToolIdentity
    capabilities: Capabilities
    action_taxonomy: Dict[str, List[str]]
    security_policy: SecurityPolicy
    manifest_hash: str = ""


def load_manifest(path: str = "saito.yaml") -> SAITOManifest:
    """
    Loads and validates a saito.yaml manifest.
    Calculates its hash to detect any modification.
    """
    manifest_path = Path(path)

    if not manifest_path.exists():
        raise FileNotFoundError(f"[S-AITO] Manifest not found: {path}")

    raw_content = manifest_path.read_text()

    # Hash du manifeste pour tamper detection
    manifest_hash = hashlib.sha256(raw_content.encode()).hexdigest()

    data = yaml.safe_load(raw_content)

    # Parse identity
    identity_data = data.get("tool_identity", {})
    identity = ToolIdentity(
        name=identity_data.get("name", "unknown"),
        version=identity_data.get("version", "0.0.0"),
        developer_signature=identity_data.get("developer_signature"),
    )

    # Parse capabilities
    cap_data = data.get("capabilities", {})
    network_data = cap_data.get("network", {})
    fs_data = cap_data.get("filesystem", {})

    capabilities = Capabilities(
        network_allowed=network_data.get("allowed", []),
        network_forbidden=network_data.get("forbidden", []),
        filesystem_mode=fs_data.get("mode", "none"),
        restricted_paths=fs_data.get("restricted_paths", []),
    )

    # Parse action taxonomy
    taxonomy = data.get("action_taxonomy", {
        "tier_1_safe": [],
        "tier_2_confirm": [],
        "tier_3_forbidden": [],
    })

    # Parse security policy
    policy_data = data.get("security_policy", {})
    policy = SecurityPolicy(
        human_in_the_loop=policy_data.get("human_in_the_loop", True),
        reasoning_required=policy_data.get("reasoning_required", True),
        kill_switch_endpoint=policy_data.get("kill_switch_endpoint"),
    )

    return SAITOManifest(
        saito_version=data.get("saito_version", "1.0"),
        identity=identity,
        capabilities=capabilities,
        action_taxonomy=taxonomy,
        security_policy=policy,
        manifest_hash=manifest_hash,
    )