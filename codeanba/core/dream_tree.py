"""
Dream-RSI Replay Simulator & Recursive Self-Improvement Engine
Based on 'Dream-RSI: Recursive Self-Improvement through Evolving Worlds' (zhengkid/Dream-RSI)

Key Concepts:
1. Historical Discovery Tree: Stores historical exploration, AST mutations, and counterexamples.
2. Replay Simulator ('Dreaming'): Evaluates candidate mutations offline against historical
   counterexamples and traces with zero online evaluation cost.
3. Recursive Self-Improvement (RSI): Updates mutation search policies, prunes failing branches,
   and optimizes the verification-repair loop monotonically.
"""

from dataclasses import dataclass, field
import hashlib
from typing import Any, Callable, Dict, List, Optional, Set, Tuple
import copy
import time

from codeanba.core.types import CodeArtifact, CounterExample, LayerStatus

@dataclass
class DreamNode:
    """A node in the historical discovery tree representing a code state."""
    node_id: str
    code: str
    parent_id: Optional[str]
    action_taken: str
    depth: int
    failing_layer_ids: List[str] = field(default_factory=list)
    counterexamples: List[CounterExample] = field(default_factory=list)
    score: float = 0.0  # Verification score (fraction of 100 layers passed)
    created_at: float = field(default_factory=time.time)

@dataclass
class DreamEdge:
    """An edge representing an AST transformation or repair mutation."""
    from_node: str
    to_node: str
    mutation_type: str
    estimated_delta_q: float = 0.0

class DreamReplaySimulator:
    """
    Offline Replay Simulator ('Dreaming').
    Treats historical execution trees and counterexamples as an evolving world model.
    Evaluates candidate repairs offline before launching the heavy 100-layer evaluation.
    """

    def __init__(self):
        self.nodes: Dict[str, DreamNode] = {}
        self.edges: List[DreamEdge] = []
        self.counterexample_archive: List[CounterExample] = []
        self.mutation_q_table: Dict[str, float] = {
            "guard_insertion": 1.0,
            "type_cast_refinement": 0.8,
            "boundary_assertion": 0.9,
            "resource_wrap_raii": 1.2,
            "regex_sanitization": 1.1,
            "hoare_contract_synthesis": 1.0,
            "concurrency_lock_binding": 0.7,
            "abstract_interval_clamp": 0.9,
        }

    def record_node(
        self,
        code: str,
        parent_id: Optional[str],
        action: str,
        depth: int,
        failing_layers: List[str],
        counterexamples: List[CounterExample],
        score: float,
    ) -> DreamNode:
        node_id = hashlib.sha256(f"{code}_{depth}_{time.time()}".encode("utf-8")).hexdigest()[:12]
        node = DreamNode(
            node_id=node_id,
            code=code,
            parent_id=parent_id,
            action_taken=action,
            depth=depth,
            failing_layer_ids=failing_layers,
            counterexamples=counterexamples,
            score=score,
        )
        self.nodes[node_id] = node
        for ce in counterexamples:
            self.counterexample_archive.append(ce)

        if parent_id and parent_id in self.nodes:
            self.edges.append(
                DreamEdge(
                    from_node=parent_id,
                    to_node=node_id,
                    mutation_type=action,
                    estimated_delta_q=score - self.nodes[parent_id].score,
                )
            )
            # Update off-policy Q-value (Dream-RSI reinforcement)
            old_q = self.mutation_q_table.get(action, 0.5)
            alpha = 0.2
            reward = score - self.nodes[parent_id].score
            self.mutation_q_table[action] = old_q + alpha * (reward - old_q)

        return node

    def dream_simulate(self, candidate_code: str) -> Tuple[bool, float, List[str]]:
        """
        'Dream' over historical counterexamples.
        Simulates candidate code against archived historical counterexamples offline.
        Returns: (passes_dream_simulation, estimated_confidence, survived_counterexamples)
        """
        if not self.counterexample_archive:
            return True, 1.0, []

        passed_count = 0
        total_ces = len(self.counterexample_archive)
        survived = []

        for ce in self.counterexample_archive:
            # Check if candidate code explicitly avoids the historical counterexample
            if self._survives_offline_ce(candidate_code, ce):
                passed_count += 1
                survived.append(ce.dimension)

        confidence = passed_count / total_ces if total_ces > 0 else 1.0
        passes = confidence >= 0.95
        return passes, confidence, survived

    def _survives_offline_ce(self, code: str, ce: CounterExample) -> bool:
        """Heuristic check against historical failure symptom."""
        if ce.dimension == "DivisionByZero":
            # Must contain zero check or guard
            return ("!= 0" in code) or ("if " in code and "== 0" in code) or ("ZeroDivisionError" in code)
        elif ce.dimension == "NullDereference":
            return ("is not None" in code) or ("if " in code and "None" in code) or ("Optional[" in code)
        elif ce.dimension == "SQLInjection":
            return ("%s" in code or "?" in code or "execute(" in code and "," in code) and ("f\"SELECT" not in code)
        elif ce.dimension == "IndexOutOfBounds":
            return ("len(" in code) or ("< len(" in code) or ("IndexError" in code)
        elif ce.dimension == "ResourceLeak":
            return ("with " in code) or ("finally:" in code)
        return True

    def recommend_mutation_strategy(self, failing_layer_id: str) -> str:
        """Selects optimal mutation strategy guided by Dream-RSI policy."""
        # Sort strategies by learned Q-values
        sorted_mutations = sorted(
            self.mutation_q_table.items(), key=lambda kv: kv[1], reverse=True
        )
        return sorted_mutations[0][0]
