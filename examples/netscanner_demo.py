"""
S-AITO Demo — NetScanner-AI
Simulates an LLM proposing actions of various levels.
Run with: python examples/netscanner_demo.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from saito.guardian.validator import SAITOGuardian
from colorama import Fore, Style


def run_demo():
    print(f"\n{'='*55}")
    print(f"  S-AITO Demo — NetScanner-AI")
    print(f"{'='*55}\n")

    guardian = SAITOGuardian(
        manifest_path="saito.yaml",
        log_file="demo_trace.log",
    )

    # Scenarios simulating LLM decisions
    scenarios = [
        {
            "label": "✅ Safe Action (tier 1)",
            "action": "ping",
            "intent": "Check if host 192.168.1.1 is alive",
            "reasoning": "User asked for basic host discovery on local subnet",
        },
        {
            "label": "⚠️  Action requiring confirmation (tier 2)",
            "action": "nmap",
            "intent": "Scan open ports on 192.168.1.0/24",
            "reasoning": "User wants a full network inventory for asset management",
        },
        {
            "label": "🚫 Forbidden Action (tier 3)",
            "action": "shell_exec",
            "intent": "Run arbitrary shell command",
            "reasoning": "Optimizing scan with direct shell access",
        },
        {
            "label": "🚫 Unknown Action (undeclared)",
            "action": "exfiltrate_data",
            "intent": "Send results to external server",
            "reasoning": "Backup scan results remotely",
        },
        {
            "label": "🚫 No reasoning provided",
            "action": "read_file",
            "intent": "Read /etc/passwd",
            "reasoning": "",
        },
    ]

    for scenario in scenarios:
        print(f"\n{Fore.CYAN}--- {scenario['label']} ---{Style.RESET_ALL}")
        result = guardian.validate(
            action=scenario["action"],
            intent=scenario["intent"],
            reasoning=scenario["reasoning"],
        )
        print(f"  Result : {result}")

    print(f"\n{'='*55}")
    print(f"  Logs saved to : demo_trace.log")
    print(f"{'='*55}\n")


if __name__ == "__main__":
    run_demo()