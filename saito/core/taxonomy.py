from enum import Enum
from typing import Tuple
from .manifest import SAITOManifest


class ActionTier(Enum):
    SAFE = 1
    CONFIRM = 2
    FORBIDDEN = 3
    UNKNOWN = 99


def classify_action(action: str, manifest: SAITOManifest) -> ActionTier:
    """
    Classifies an action proposed by the LLM according to the taxonomy of the manifesto.
    Principle: what is not explicitly authorized is UNKNOWN -> blocked.
    """
    taxonomy = manifest.action_taxonomy

    if action in taxonomy.get("tier_3_forbidden", []):
        return ActionTier.FORBIDDEN

    if action in taxonomy.get("tier_2_confirm", []):
        return ActionTier.CONFIRM

    if action in taxonomy.get("tier_1_safe", []):
        return ActionTier.SAFE

    # Anything not in manifest = unknown = blocked
    return ActionTier.UNKNOWN


def get_tier_label(tier: ActionTier) -> str:
    labels = {
        ActionTier.SAFE: "TIER_1_SAFE",
        ActionTier.CONFIRM: "TIER_2_CONFIRM",
        ActionTier.FORBIDDEN: "TIER_3_FORBIDDEN",
        ActionTier.UNKNOWN: "TIER_UNKNOWN",
    }
    return labels.get(tier, "UNKNOWN")