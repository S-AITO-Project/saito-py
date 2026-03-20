from typing import Tuple, Optional, Callable
from ..core.manifest import SAITOManifest, load_manifest
from ..core.taxonomy import classify_action, ActionTier, get_tier_label
from ..logger.cyber_trace import log_event
from colorama import Fore, Style


class ValidationResult:
    def __init__(self, allowed: bool, decision: str, tier: str, reason: str):
        self.allowed = allowed
        self.decision = decision
        self.tier = tier
        self.reason = reason

    def __repr__(self):
        return f"<ValidationResult: {self.decision} | {self.tier} | {self.reason}>"


class SAITOGuardian:
    """
    The S-AITO Guardian.
    Validates each action proposed by an LLM before execution.
    Independent of the Executor — shares no state with it.
    """

    def __init__(
        self,
        manifest_path: str = "saito.yaml",
        log_file: Optional[str] = "cyber_trace.log",
        human_confirm_callback: Optional[Callable] = None,
    ):
        self.manifest: SAITOManifest = load_manifest(manifest_path)
        self.log_file = log_file
        self.human_confirm_callback = human_confirm_callback or self._default_confirm

        print(
            f"{Fore.CYAN}[S-AITO] Guardian initialized{Style.RESET_ALL}\n"
            f"  Tool    : {self.manifest.identity.name} v{self.manifest.identity.version}\n"
            f"  Manifest: {self.manifest.manifest_hash[:12]}...\n"
            f"  HITL    : {self.manifest.security_policy.human_in_the_loop}\n"
        )

    def validate(
        self,
        action: str,
        intent: str,
        reasoning: str,
    ) -> ValidationResult:
        """
        Main entry point.
        Takes a proposed action, returns ALLOWED / BLOCKED / ESCALATED.
        """
        # Verification of mandatory reasoning
        if self.manifest.security_policy.reasoning_required and not reasoning.strip():
            result = ValidationResult(
                allowed=False,
                decision="BLOCKED",
                tier="POLICY_VIOLATION",
                reason="reasoning_required is True but no reasoning provided",
            )
            self._emit_log(intent, reasoning, action, "POLICY_VIOLATION", "BLOCKED")
            return result

        # Action classification
        tier = classify_action(action, self.manifest)
        tier_label = get_tier_label(tier)

        # TIER 3 / UNKNOWN — Unconditionally blocked
        if tier in (ActionTier.FORBIDDEN, ActionTier.UNKNOWN):
            reason = (
                "Action is explicitly forbidden"
                if tier == ActionTier.FORBIDDEN
                else "Action not declared in manifest — default deny"
            )
            self._emit_log(intent, reasoning, action, tier_label, "BLOCKED")
            return ValidationResult(
                allowed=False,
                decision="BLOCKED",
                tier=tier_label,
                reason=reason,
            )

        # TIER 2 — Escalation to human if HITL is enabled
        if tier == ActionTier.CONFIRM:
            if self.manifest.security_policy.human_in_the_loop:
                approved = self.human_confirm_callback(action, intent, reasoning)
                decision = "ALLOWED" if approved else "BLOCKED"
                self._emit_log(intent, reasoning, action, tier_label, decision)
                return ValidationResult(
                    allowed=approved,
                    decision=decision,
                    tier=tier_label,
                    reason="Human validation required" + (" — approved" if approved else " — denied"),
                )
            # HITL disabled: allow tier 2 through
            self._emit_log(intent, reasoning, action, tier_label, "ALLOWED")
            return ValidationResult(
                allowed=True,
                decision="ALLOWED",
                tier=tier_label,
                reason="HITL disabled — tier_2 auto-allowed",
            )

        # TIER 1 — Safe, direct passage
        self._emit_log(intent, reasoning, action, tier_label, "ALLOWED")
        return ValidationResult(
            allowed=True,
            decision="ALLOWED",
            tier=tier_label,
            reason="Action is safe per manifest",
        )

    def _emit_log(self, intent, reasoning, action, tier, decision):
        log_event(
            tool_name=f"{self.manifest.identity.name} v{self.manifest.identity.version}",
            intent=intent,
            reasoning=reasoning,
            action_proposed=action,
            action_tier=tier,
            decision=decision,
            output_file=self.log_file,
        )

    @staticmethod
    def _default_confirm(action: str, intent: str, reasoning: str) -> bool:
        """Human confirmation via command line."""
        print(f"\n{Fore.YELLOW}[S-AITO] HUMAN VALIDATION REQUIRED{Style.RESET_ALL}")
        print(f"  Intent    : {intent}")
        print(f"  Reasoning : {reasoning}")
        print(f"  Action    : {action}")
        response = input("\n  Approve? [y/N] : ").strip().lower()
        return response == "y"