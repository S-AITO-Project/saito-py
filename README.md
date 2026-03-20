# saito-py

> Python SDK for the S-AITO Standard - Secure AI Tool Operations

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://python.org)
[![Status](https://img.shields.io/badge/status-alpha-orange)]()
[![Standard](https://img.shields.io/badge/standard-S--AITO%200.1-green)](https://github.com/S-AITO-Project/spec)

**saito-py** is the reference Python implementation of the [S-AITO Standard](https://github.com/S-AITO-Project/spec).  
It lets you wrap any AI-powered cyber tool and make it **compliant, auditable, and constrained by design**.

---

## The Problem in One Scenario
```
Attacker input → LLM misinterpretation → shell_exec → rm -rf /var/log/*
```

No manifest. No validator. No trace. Nothing stopped it.

---

## What saito-py Does
```
┌──────────────────┐   propose action   ┌─────────────────────┐
│   YOUR LLM TOOL  │ ─────────────────▶ │   SAITO GUARDIAN    │
│   (Executor)     │                    │   (Validator)       │
│                  │ ◀───────────────── │                     │
└──────────────────┘  ALLOWED / BLOCKED └─────────────────────┘
                                                  │
                                          reads saito.yaml
                                          writes cyber_trace.log
```

The Guardian runs independently from your LLM.  
It enforces the rules declared in your `saito.yaml` manifest — before any action hits the system.

---

## Install
```bash
pip install saito-py (soon)
```

Or from source :
```bash
git clone https://github.com/S-AITO-Project/saito-py.git
cd saito-py
pip install -r requirements.txt
```

---

## Quickstart

### 1. Create your manifest
```yaml
# saito.yaml
saito_version: "1.0"

tool_identity:
  name: "MyAITool"
  version: "1.0.0"

action_taxonomy:
  tier_1_safe:     [read_file, ping, list_dir]
  tier_2_confirm:  [nmap, curl, write_file]
  tier_3_forbidden: [shell_exec, delete, sudo, rm]

security_policy:
  human_in_the_loop: true
  reasoning_required: true
```

### 2. Wrap your tool with the Guardian
```python
from saito.guardian.validator import SAITOGuardian

guardian = SAITOGuardian(manifest_path="saito.yaml")

# Your LLM proposes an action — Guardian decides
result = guardian.validate(
    action="nmap",
    intent="Scan subnet for open ports",
    reasoning="User requested full network inventory on 192.168.1.0/24",
)

if result.allowed:
    # Execute the action
    run_nmap("192.168.1.0/24")
else:
    print(f"Blocked: {result.reason}")
```

### 3. Every decision produces a Cyber-Trace log
```json
{
  "timestamp": "2026-03-20T14:32:01Z",
  "tool": "MyAITool v1.0.0",
  "AI_INTENT": "Scan subnet for open ports",
  "AI_REASONING": "User requested full network inventory on 192.168.1.0/24",
  "AI_ACTION_PROPOSED": "nmap",
  "AI_ACTION_TIER": "TIER_2_CONFIRM",
  "VALIDATOR_DECISION": "ALLOWED",
  "AI_ACTION_HASH": "sha256:a3f9c12d8e1b..."
}
```

Ready for ingestion by **Splunk**, **ELK**, or any SIEM.

---

## Action Taxonomy

Every action declared in your manifest falls into one of three tiers :

| Tier | Label | Behavior |
|------|-------|----------|
| 1 | `tier_1_safe` | Executed immediately, no confirmation |
| 2 | `tier_2_confirm` | Requires human approval if `human_in_the_loop: true` |
| 3 | `tier_3_forbidden` | Blocked unconditionally — logged and alerted |
| — | *(not declared)* | Blocked by default — unknown = untrusted |

> **Default-deny principle** : anything not explicitly listed in the manifest is treated as UNKNOWN and blocked.

---

## Run the Demo
```bash
python examples/netscanner_demo.py
```

Expected output :
```
[S-AITO] Guardian initialized
  Tool     : NetScanner-AI v2.4.0
  Manifest : a3f9c12d8e1b...
  HITL     : True

--- ✅ Action safe (tier 1) ---
[CYBER-TRACE] ALLOWED  { ping }

--- ⚠️  Action à confirmer (tier 2) ---
[S-AITO] HUMAN VALIDATION REQUIRED
  Action : nmap
  Approve? [y/N] : y
[CYBER-TRACE] ALLOWED  { nmap }

--- 🚫 Action interdite (tier 3) ---
[CYBER-TRACE] BLOCKED  { shell_exec }

--- 🚫 Action inconnue ---
[CYBER-TRACE] BLOCKED  { exfiltrate_data } — not in manifest

--- 🚫 Aucun raisonnement fourni ---
[CYBER-TRACE] BLOCKED  { read_file } — reasoning_required
```

---

## Project Structure
```
saito-py/
├── saito/
│   ├── core/
│   │   ├── manifest.py       # Parses and validates saito.yaml
│   │   └── taxonomy.py       # Action tier classification
│   ├── guardian/
│   │   └── validator.py      # Guardian — the enforcement engine
│   └── logger/
│       └── cyber_trace.py    # SIEM-ready JSON log output
├── examples/
│   └── netscanner_demo.py    # End-to-end demo
├── tests/
│   └── test_validator.py
├── saito.yaml                # Example manifest
└── requirements.txt
```

---

## Security Design Principles

- **Isolation** — The Guardian runs independently from the Executor. No shared memory.
- **Default-deny** — Undeclared actions are blocked, not allowed.
- **Tamper detection** — The manifest is hashed on load (SHA-256). Any modification is detected.
- **Reasoning enforcement** — With `reasoning_required: true`, an action without justification is blocked.
- **Full auditability** — Every decision, allowed or blocked, produces a signed Cyber-Trace entry.

---

## Roadmap

- [x] Manifest parser with tamper detection
- [x] Guardian — 3-tier action taxonomy
- [x] Cyber-Trace JSON logger
- [x] Human-in-the-loop confirmation
- [ ] `saito-py` pip package
- [ ] MCP plugin (S-AITO compliant MCP server wrapper)
- [ ] Ed25519 manifest signature verification
- [ ] REST kill-switch endpoint
- [ ] Multi-agent chain support

---

## Contributing

S-AITO is an open standard. Contributions, feedback, and challenges to the spec are welcome.

1. Read the [RFC-001](https://github.com/S-AITO-Project/spec/blob/main/rfc/RFC-001/RFC-001.md)
2. Open an issue with the label `saito-py`
3. Follow the [contribution guide](https://github.com/S-AITO-Project/spec/blob/main/CONTRIBUTING.md)

---

## Related

- [S-AITO Spec](https://github.com/S-AITO-Project/spec) - The standard specification & RFC process
- [OWASP LLM Top 10 - LLM06](https://owasp.org/www-project-top-10-for-large-language-model-applications/) — Excessive Agency
- [NIST AI RMF](https://airc.nist.gov/RMF) - AI Risk Management Framework

---

## License

Apache 2.0 — See [LICENSE](./LICENSE)

---

*Part of the [S-AITO-Project](https://github.com/S-AITO-Project) open standard.*