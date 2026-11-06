"""
Dream-RSI 100-Layer Formal Verification Engine
A mathematically sound, recursive self-improving code verification pipeline.
"""

from codeanba.core.types import (
    CodeArtifact,
    CounterExample,
    LayerStatus,
    ProofCertificate,
    TierCategory,
    VerificationResult,
)
from codeanba.core.pipeline import CentumVerificationPipeline
from codeanba.agent_bridge import CodingAgentGatekeeper, verify_code
import sys
# Backwards-compatibility alias
sys.modules["dream_rsi_verifier"] = sys.modules[__name__]

__all__ = [
    "CentumVerificationPipeline",
    "CodingAgentGatekeeper",
    "verify_code",
    "CodeArtifact",
    "ProofCertificate",
    "VerificationResult",
    "TierCategory",
    "LayerStatus",
    "CounterExample",
]
