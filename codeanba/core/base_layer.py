"""
Abstract Verification Layer Definition
All 100 verification layers inherit from this base class.
"""

from abc import ABC, abstractmethod
import time
from typing import Any, Dict, Optional
from codeanba.core.types import (
    CodeArtifact,
    CounterExample,
    LayerStatus,
    TierCategory,
    VerificationResult,
)

class AbstractVerificationLayer(ABC):
    """Base class for every verification layer in the 100-layer Centum pipeline."""

    def __init__(
        self,
        layer_id: str,
        layer_name: str,
        tier: TierCategory,
        formal_property: str,
        description: str = "",
    ):
        self.layer_id = layer_id
        self.layer_name = layer_name
        self.tier = tier
        self.formal_property = formal_property
        self.description = description

    @abstractmethod
    def verify(
        self, artifact: CodeArtifact, context: Optional[Dict[str, Any]] = None
    ) -> VerificationResult:
        """
        Evaluate code against this layer's formal specification.
        Returns VerificationResult with PASSED or FAILED and CounterExample if refuted.
        """
        pass

    def attempt_dream_repair(
        self, artifact: CodeArtifact, counterexample: CounterExample
    ) -> Optional[str]:
        """
        Optional heuristic/AST repair transformer.
        If this layer knows how to synthesize a fix for its specific violation,
        it returns the transformed code string; otherwise None.
        """
        return None

    def create_result(
        self,
        status: LayerStatus,
        message: str,
        start_time: float,
        counterexample: Optional[CounterExample] = None,
        repair_hint: Optional[str] = None,
    ) -> VerificationResult:
        elapsed = (time.perf_counter() - start_time) * 1000.0
        return VerificationResult(
            layer_id=self.layer_id,
            layer_name=self.layer_name,
            tier=self.tier,
            status=status,
            message=message,
            execution_time_ms=elapsed,
            counterexample=counterexample,
            repair_hint=repair_hint,
            formal_property=self.formal_property,
        )
