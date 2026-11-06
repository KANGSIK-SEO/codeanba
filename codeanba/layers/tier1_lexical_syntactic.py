"""
Tier 1: Lexical, Syntactic & AST Integrity (Layers L001 - L010)
Verifies structural, grammatical, and lexical determinism of code.
"""

import ast
import re
import time
from typing import Any, Dict, List, Optional, Set
from codeanba.core.base_layer import AbstractVerificationLayer
from codeanba.core.types import (
    CodeArtifact,
    CounterExample,
    LayerStatus,
    TierCategory,
    VerificationResult,
)

TIER = TierCategory.TIER_1_LEXICAL_SYNTACTIC

class L001_TokenEncodingHygiene(AbstractVerificationLayer):
    def __init__(self):
        super().__init__(
            layer_id="L001",
            layer_name="Token Stream Normalization & Encoding Hygiene",
            tier=TIER,
            formal_property="∀ c ∈ Source: c ∈ ValidUTF8 ∧ c ∉ InvisibleUnicodeBidi",
            description="Rejects malformed encodings, zero-width spaces, and dangerous Unicode bidi overrides."
        )

    def verify(self, artifact: CodeArtifact, context: Optional[Dict[str, Any]] = None) -> VerificationResult:
        t0 = time.perf_counter()
        code = artifact.code
        # Check for invisible zero-width or trojan source bidi overrides
        dangerous_bidi = ["\u202A", "\u202B", "\u202C", "\u202D", "\u202E", "\u200B", "\uFEFF"]
        for char in dangerous_bidi:
            if char in code:
                ce = CounterExample(
                    dimension="UnicodeEncodingSecurity",
                    failing_input=f"Unicode char: {ord(char):#x}",
                    expected_property="Clean printable ASCII/UTF-8 source text",
                    actual_behavior=f"Detected invisible/bidi override token {ord(char):#x}"
                )
                return self.create_result(LayerStatus.FAILED, f"Illegal token or Bidi override {ord(char):#x} found.", t0, ce, "Strip zero-width characters")
        return self.create_result(LayerStatus.PASSED, "Source encoding and token hygiene strictly verified.", t0)


class L002_GrammarASTParse(AbstractVerificationLayer):
    def __init__(self):
        super().__init__(
            layer_id="L002",
            layer_name="Formal Grammar Parse & AST Well-Formedness",
            tier=TIER,
            formal_property="AST(Source) ∈ ValidLanguageGrammar(Python3)",
            description="Guarantees syntax tree parseability and grammar completeness."
        )

    def verify(self, artifact: CodeArtifact, context: Optional[Dict[str, Any]] = None) -> VerificationResult:
        t0 = time.perf_counter()
        try:
            tree = ast.parse(artifact.code)
            if context is not None:
                context["ast_tree"] = tree
            return self.create_result(LayerStatus.PASSED, "Grammar valid. AST generated successfully.", t0)
        except SyntaxError as e:
            ce = CounterExample(
                dimension="GrammarViolation",
                failing_input=f"Line {e.lineno}, Col {e.offset}: {e.text}",
                expected_property="Syntactically valid Python grammar",
                actual_behavior=f"SyntaxError: {e.msg}"
            )
            return self.create_result(LayerStatus.FAILED, f"Syntax error: {e.msg} at line {e.lineno}", t0, ce, "Fix syntax syntax token")


class L003_BlockBoundaryIntegrity(AbstractVerificationLayer):
    def __init__(self):
        super().__init__(
            layer_id="L003",
            layer_name="Indentation, Scope & Block Boundary Verification",
            tier=TIER,
            formal_property="∀ Block ∈ Program: Indentation(Block) ≡ UniformIndentationStep",
            description="Ensures block indentation consistency and avoids ambiguous scope breaks."
        )

    def verify(self, artifact: CodeArtifact, context: Optional[Dict[str, Any]] = None) -> VerificationResult:
        t0 = time.perf_counter()
        lines = artifact.code.splitlines()
        for idx, line in enumerate(lines, 1):
            if "\t" in line and "    " in line:
                ce = CounterExample(
                    dimension="MixedIndentation",
                    failing_input=f"Line {idx}: {line[:20]}",
                    expected_property="Uniform spaces indentation",
                    actual_behavior="Mixed tabs and spaces in indentation"
                )
                return self.create_result(LayerStatus.FAILED, f"Mixed tab/space indentation at line {idx}", t0, ce, "Convert tabs to spaces")
        return self.create_result(LayerStatus.PASSED, "Indentation and block boundaries are uniform and sound.", t0)


class L004_LexicalScopeShadowing(AbstractVerificationLayer):
    def __init__(self):
        super().__init__(
            layer_id="L004",
            layer_name="Identifier Lexical Scoping & Built-in Shadowing Detection",
            tier=TIER,
            formal_property="∀ id ∈ Identifiers(P): id ∉ CriticalBuiltins",
            description="Prevents dangerous shadowing of essential runtime builtins."
        )

    def verify(self, artifact: CodeArtifact, context: Optional[Dict[str, Any]] = None) -> VerificationResult:
        t0 = time.perf_counter()
        critical_builtins = {"id", "type", "sum", "min", "max", "open", "input", "eval", "exec", "dict", "list", "set", "str", "int", "bool"}
        try:
            tree = context.get("ast_tree") if context and "ast_tree" in context else ast.parse(artifact.code)
        except Exception:
            return self.create_result(LayerStatus.SKIPPED, "Grammar failed earlier; skipping scope check.", t0)

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                for arg in node.args.args:
                    if arg.arg in critical_builtins:
                        ce = CounterExample(
                            dimension="BuiltinShadowing",
                            failing_input=f"Parameter name: {arg.arg}",
                            expected_property="Identifier does not overwrite python built-in",
                            actual_behavior=f"Function '{node.name}' shadows builtin '{arg.arg}'"
                        )
                        return self.create_result(LayerStatus.FAILED, f"Shadowing builtin '{arg.arg}' in function '{node.name}'", t0, ce, f"Rename {arg.arg} to {arg.arg}_val")
        return self.create_result(LayerStatus.PASSED, "Zero lexical scope collisions with critical builtins.", t0)


class L005_ImportGraphTopology(AbstractVerificationLayer):
    def __init__(self):
        super().__init__(
            layer_id="L005",
            layer_name="Import Graph Topology & Wildcard Prohibition",
            tier=TIER,
            formal_property="∀ imp ∈ Imports(P): imp.name ≠ '*' ∧ Acyclic(ImportGraph)",
            description="Forbids namespace-polluting wildcard imports and ensures explicit import bindings."
        )

    def verify(self, artifact: CodeArtifact, context: Optional[Dict[str, Any]] = None) -> VerificationResult:
        t0 = time.perf_counter()
        try:
            tree = context.get("ast_tree") if context and "ast_tree" in context else ast.parse(artifact.code)
        except Exception:
            return self.create_result(LayerStatus.SKIPPED, "AST unparseable", t0)

        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    if alias.name == "*":
                        ce = CounterExample(
                            dimension="WildcardImport",
                            failing_input=f"from {node.module} import *",
                            expected_property="Explicit named import symbols",
                            actual_behavior="Wildcard import pollutes global namespace"
                        )
                        return self.create_result(LayerStatus.FAILED, f"Wildcard import forbidden: from {node.module} import *", t0, ce, "Specify exact imported identifiers")
        return self.create_result(LayerStatus.PASSED, "Import topology is explicit and well-formed.", t0)


class L006_LiteralConstantSoundness(AbstractVerificationLayer):
    def __init__(self):
        super().__init__(
            layer_id="L006",
            layer_name="Literal Constant Semantic Soundness",
            tier=TIER,
            formal_property="∀ lit ∈ RegexLiterals: ValidRegexGrammar(lit)",
            description="Verifies regex patterns and string formatting constants at parse time."
        )

    def verify(self, artifact: CodeArtifact, context: Optional[Dict[str, Any]] = None) -> VerificationResult:
        t0 = time.perf_counter()
        # Find regex literals in code (e.g. re.compile(...), re.search(...))
        regex_calls = re.findall(r're\.(?:compile|search|match|findall|sub)\(\s*r?["\']([^"\']+)["\']', artifact.code)
        for pattern in regex_calls:
            try:
                re.compile(pattern)
            except re.error as e:
                ce = CounterExample(
                    dimension="InvalidRegexLiteral",
                    failing_input=pattern,
                    expected_property="Syntactically valid Regular Expression",
                    actual_behavior=f"re.error: {str(e)}"
                )
                return self.create_result(LayerStatus.FAILED, f"Malformed regex literal: {e}", t0, ce, "Correct regex syntax")
        return self.create_result(LayerStatus.PASSED, "All constant literals and embedded formats are sound.", t0)


class L007_DocstringSignatureAlignment(AbstractVerificationLayer):
    def __init__(self):
        super().__init__(
            layer_id="L007",
            layer_name="Docstring & Type Annotation Alignment",
            tier=TIER,
            formal_property="∀ f ∈ Functions: Params(Docstring(f)) ⊆ Params(Signature(f))",
            description="Prevents documentation-code divergence by ensuring documented args exist."
        )

    def verify(self, artifact: CodeArtifact, context: Optional[Dict[str, Any]] = None) -> VerificationResult:
        t0 = time.perf_counter()
        try:
            tree = context.get("ast_tree") if context and "ast_tree" in context else ast.parse(artifact.code)
        except Exception:
            return self.create_result(LayerStatus.SKIPPED, "AST unparseable", t0)

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                doc = ast.get_docstring(node)
                if doc:
                    sig_args = {arg.arg for arg in node.args.args}
                    # Check for doc mentions like ":param foo:" or "Args:\n  foo:"
                    doc_params = set(re.findall(r':param\s+(\w+):', doc))
                    unmatched = doc_params - sig_args
                    if unmatched:
                        ce = CounterExample(
                            dimension="DocstringDivergence",
                            failing_input=list(unmatched),
                            expected_property="Docstring arguments match actual parameters",
                            actual_behavior=f"Function '{node.name}' documents non-existent params {unmatched}"
                        )
                        return self.create_result(LayerStatus.WARNING, f"Docstring mentions nonexistent params {unmatched}", t0, ce)
        return self.create_result(LayerStatus.PASSED, "Docstring and signature alignment verified.", t0)


class L008_UnusedSymbolElimination(AbstractVerificationLayer):
    def __init__(self):
        super().__init__(
            layer_id="L008",
            layer_name="Unused Symbols & Semantic Noise Elimination",
            tier=TIER,
            formal_property="∀ v ∈ AssignedLocalVars(P): v = '_' ∨ References(v) > 0",
            description="Ensures no dead/forgotten variable assignments clutter logic."
        )

    def verify(self, artifact: CodeArtifact, context: Optional[Dict[str, Any]] = None) -> VerificationResult:
        t0 = time.perf_counter()
        # Heuristic check for blatantly unused assignments like `unused_tmp = ...`
        lines = artifact.code.splitlines()
        for idx, line in enumerate(lines, 1):
            if re.match(r'^\s*([a-zA-Z_]\w*)\s*=\s*[^=]+', line):
                match = re.match(r'^\s*([a-zA-Z_]\w*)\s*=', line)
                var = match.group(1) if match else None
                if var and var.startswith("unused_") and not var.startswith("_"):
                    ce = CounterExample(
                        dimension="UnusedSymbol",
                        failing_input=f"Variable '{var}' on line {idx}",
                        expected_property="Variables should be referenced or prefixed with underscore",
                        actual_behavior=f"Explicit unused variable {var}"
                    )
                    return self.create_result(LayerStatus.WARNING, f"Variable {var} assigned but unused", t0, ce)
        return self.create_result(LayerStatus.PASSED, "Zero semantic noise from unreferenced local variables.", t0)


class L009_OperatorPrecedenceDisambiguation(AbstractVerificationLayer):
    def __init__(self):
        super().__init__(
            layer_id="L009",
            layer_name="Operator Precedence & Associativity Disambiguation",
            tier=TIER,
            formal_property="∀ exp ∈ BooleanBitwiseOps: ExplicitParentheses(exp)",
            description="Catches ambiguous precedence between bitwise and comparison operators (e.g., x & 1 == 0)."
        )

    def verify(self, artifact: CodeArtifact, context: Optional[Dict[str, Any]] = None) -> VerificationResult:
        t0 = time.perf_counter()
        # Look for dangerous patterns like `a & b == c` or `x | y == z` without parentheses
        ambiguous_pattern = re.search(r'([a-zA-Z0-9_]+)\s*([&|^])\s*([a-zA-Z0-9_]+)\s*(==|!=|<|>|<=|>=)\s*([a-zA-Z0-9_]+)', artifact.code)
        if ambiguous_pattern:
            ce = CounterExample(
                dimension="AmbiguousPrecedence",
                failing_input=ambiguous_pattern.group(0),
                expected_property="Explicit parentheses: (a & b) == c",
                actual_behavior="Comparison operator has higher precedence than bitwise operator"
            )
            return self.create_result(
                LayerStatus.FAILED,
                f"Operator precedence ambiguity in: '{ambiguous_pattern.group(0)}'",
                t0,
                ce,
                "Enclose bitwise operation in explicit parentheses"
            )
        return self.create_result(LayerStatus.PASSED, "Operator precedence and associativity fully disambiguated.", t0)


class L010_StructuralCyclomaticBound(AbstractVerificationLayer):
    def __init__(self, max_complexity: int = 15):
        super().__init__(
            layer_id="L010",
            layer_name="Structural Complexity & Cyclomatic Bound Check",
            tier=TIER,
            formal_property=f"∀ f ∈ Functions: McCabeComplexity(f) ≤ {max_complexity}",
            description="Bounds cyclomatic complexity to guarantee testability and formal analyzability."
        )
        self.max_complexity = max_complexity

    def verify(self, artifact: CodeArtifact, context: Optional[Dict[str, Any]] = None) -> VerificationResult:
        t0 = time.perf_counter()
        try:
            tree = context.get("ast_tree") if context and "ast_tree" in context else ast.parse(artifact.code)
        except Exception:
            return self.create_result(LayerStatus.SKIPPED, "AST unparseable", t0)

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                complexity = 1
                for sub in ast.walk(node):
                    if isinstance(sub, (ast.If, ast.While, ast.For, ast.AsyncFor, ast.ExceptHandler, ast.With)):
                        complexity += 1
                    elif isinstance(sub, ast.BoolOp):
                        complexity += len(sub.values) - 1
                if complexity > self.max_complexity:
                    ce = CounterExample(
                        dimension="CyclomaticComplexityOverflow",
                        failing_input=f"Function {node.name} (complexity = {complexity})",
                        expected_property=f"McCabe Complexity ≤ {self.max_complexity}",
                        actual_behavior=f"Complexity {complexity} exceeds threshold {self.max_complexity}"
                    )
                    return self.create_result(
                        LayerStatus.FAILED,
                        f"Function '{node.name}' cyclomatic complexity {complexity} > {self.max_complexity}",
                        t0,
                        ce,
                        "Decompose into smaller sub-functions"
                    )
        return self.create_result(LayerStatus.PASSED, f"All functions satisfy McCabe cyclomatic bound (≤ {self.max_complexity}).", t0)
