"""
Coding Agent Bridge: Direct Plug-and-Play Interface for AI Coding Agents
(Devin, Claude Code, Antigravity, Copilot, Cursor, etc.)

Workflow:
1. Agent generates candidate code.
2. Bridge ingests code into the Centum 100-Layer Dream-RSI Engine.
3. Automatically triggers recursive self-improvement and offline dreaming.
4. Returns either CERTIFIED_FLAWLESS code with proof certificate OR
   precise formal counterexamples for targeted agent regeneration.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import json

from codeanba.core.pipeline import CentumVerificationPipeline
from codeanba.core.types import CodeArtifact, LayerStatus, ProofCertificate, VerificationResult

@dataclass
class AgentVerificationResponse:
    success: bool
    status: str
    verified_code: str
    certificate: Optional[ProofCertificate]
    passed_layers_count: int
    healed_layers_count: int
    total_layers_count: int
    failing_layer_diagnostics: List[Dict[str, Any]]
    dream_replay_iterations: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "status": self.status,
            "verified_code": self.verified_code,
            "passed_layers": self.passed_layers_count,
            "healed_layers": self.healed_layers_count,
            "total_layers": self.total_layers_count,
            "dream_iterations": self.dream_replay_iterations,
            "failing_layers": self.failing_layer_diagnostics,
        }

class CodingAgentGatekeeper:
    """
    Zero-Defect Gatekeeper for Coding Agents.
    Guarantees no unverified or buggy code enters production.
    """

    def __init__(self):
        self.pipeline = CentumVerificationPipeline()

    def process_code(
        self, agent_generated_code: str, max_healing_rounds: int = 5
    ) -> AgentVerificationResponse:
        """
        Receives raw code from agent, passes through 100 layers,
        executes Dream-RSI recursive self-repair, and returns result.
        """
        artifact, cert, results = self.pipeline.verify_and_heal(
            agent_generated_code, max_rsi_iterations=max_healing_rounds
        )

        failing = [r for r in results if r.status == LayerStatus.FAILED]
        diagnostics = []
        for r in failing:
            ce_dict = None
            if r.counterexample:
                ce_dict = {
                    "dimension": r.counterexample.dimension,
                    "failing_input": str(r.counterexample.failing_input),
                    "expected_property": r.counterexample.expected_property,
                    "actual_behavior": r.counterexample.actual_behavior,
                }
            diagnostics.append({
                "layer_id": r.layer_id,
                "layer_name": r.layer_name,
                "tier": r.tier.value,
                "message": r.message,
                "repair_hint": r.repair_hint,
                "counterexample": ce_dict,
                "formal_property": r.formal_property,
            })

        passed_count = sum(1 for r in results if r.status in (LayerStatus.PASSED, LayerStatus.WARNING))

        return AgentVerificationResponse(
            success=cert.is_sound,
            status="CERTIFIED_FLAWLESS" if cert.is_sound else "REFINEMENT_REQUIRED",
            verified_code=artifact.code,
            certificate=cert,
            passed_layers_count=passed_count,
            healed_layers_count=cert.layers_healed,
            total_layers_count=len(results),
            failing_layer_diagnostics=diagnostics,
            dream_replay_iterations=cert.dream_iterations_used,
        )

def verify_code(code: str) -> AgentVerificationResponse:
    """Convenience helper function for coding agents."""
    gatekeeper = CodingAgentGatekeeper()
    return gatekeeper.process_code(code)
