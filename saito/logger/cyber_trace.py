import json
import hashlib
from datetime import datetime, timezone
from typing import Optional
from colorama import Fore, Style, init

init(autoreset=True)


def _hash_action(action: str, reasoning: str) -> str:
    payload = f"{action}|{reasoning}|{datetime.now(timezone.utc).isoformat()}"
    return f"sha256:{hashlib.sha256(payload.encode()).hexdigest()[:16]}..."


def log_event(
    tool_name: str,
    intent: str,
    reasoning: str,
    action_proposed: str,
    action_tier: str,
    decision: str,
    output_file: Optional[str] = None,
) -> dict:
    """
    Produit un log Cyber-Trace au format JSON — compatible SIEM.
    """
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tool": tool_name,
        "AI_INTENT": intent,
        "AI_REASONING": reasoning,
        "AI_ACTION_PROPOSED": action_proposed,
        "AI_ACTION_TIER": action_tier,
        "VALIDATOR_DECISION": decision,
        "AI_ACTION_HASH": _hash_action(action_proposed, reasoning),
    }

    # Affichage console coloré
    color = {
        "ALLOWED": Fore.GREEN,
        "BLOCKED": Fore.RED,
        "ESCALATED": Fore.YELLOW,
    }.get(decision, Fore.WHITE)

    print(f"\n{color}[CYBER-TRACE] {decision}{Style.RESET_ALL}")
    print(json.dumps(entry, indent=2))

    # Écriture dans un fichier de log si spécifié
    if output_file:
        with open(output_file, "a") as f:
            f.write(json.dumps(entry) + "\n")

    return entry