"""
Dream-RSI Autonomous AST Healing Synthesizer
Synthesizes minimal edit-distance repair patches for failing verification layers.
"""

import ast
import re
from typing import Optional, Tuple
from codeanba.core.types import CodeArtifact, CounterExample

class ASTHealingSynthesizer:
    """
    Transforms failing code ASTs using rule-based and symbolic repair operators
    guided by Dream-RSI counterexamples.
    """

    @classmethod
    def synthesize_repair(cls, artifact: CodeArtifact, ce: CounterExample) -> Tuple[Optional[str], str]:
        """
        Attempts to synthesize a healed code candidate given the counterexample.
        Returns: (healed_code, mutation_action_name)
        """
        code = artifact.code
        dimension = ce.dimension

        # 1. Division By Zero repair
        if dimension == "DivisionByZero":
            # Find division by variable without guard and insert guard or ternary
            match = re.search(r'([a-zA-Z_]\w*)\s*/\s*([a-zA-Z_]\w*)', code)
            if match:
                num, den = match.group(1), match.group(2)
                # Check if den already has guard
                if f"if {den} == 0" not in code:
                    # Insert guard at function start or before division
                    lines = code.splitlines()
                    for idx, line in enumerate(lines):
                        if f"{num} / {den}" in line or f"/{den}" in line:
                            indent = len(line) - len(line.lstrip())
                            guard = " " * indent + f"if {den} == 0:\n" + " " * (indent + 4) + f"raise ZeroDivisionError('Division by zero: {den} is 0')"
                            lines.insert(idx, guard)
                            return "\n".join(lines), "guard_insertion"

        # 2. SQL Injection repair
        elif dimension == "SQLInjection":
            # Convert f"SELECT ... {var}" to parameterized execute("SELECT ... = ?", (var,))
            fixed_code = re.sub(
                r'cursor\.execute\(\s*f["\']([^"\'\{]+)\{([a-zA-Z0-9_]+)\}([^"\']*)["\']\s*\)',
                r'cursor.execute("\1?\3", (\2,))',
                code
            )
            if fixed_code != code:
                return fixed_code, "regex_sanitization"

        # 3. Resource Leak (open() outside 'with')
        elif dimension == "ResourceLeak":
            # Replace f = open(path, ...) with with open(path, ...) as f:
            match = re.search(r'([a-zA-Z_]\w*)\s*=\s*open\(([^)]+)\)\n(\s+)([^\n]+)', code)
            if match:
                var, args, indent, next_line = match.group(1), match.group(2), match.group(3), match.group(4)
                old_block = match.group(0)
                new_block = f"with open({args}) as {var}:\n{indent}{next_line}"
                return code.replace(old_block, new_block), "resource_wrap_raii"

        # 4. Mutable Default Argument repair
        elif dimension == "MutableDefaultArgument":
            # Replace def f(x=[]): with def f(x=None): if x is None: x = []
            pattern = re.search(r'def\s+([a-zA-Z_]\w*)\(([^)]*?)([a-zA-Z_]\w*)\s*=\s*\[\]([^)]*)\):', code)
            if pattern:
                fn_name, pre_args, arg_name, post_args = pattern.group(1), pattern.group(2), pattern.group(3), pattern.group(4)
                old_sig = pattern.group(0)
                new_sig = f"def {fn_name}({pre_args}{arg_name}=None{post_args}):\n    if {arg_name} is None:\n        {arg_name} = []"
                return code.replace(old_sig, new_sig), "type_cast_refinement"

        # 5. Bare Except & Silent Swallowing repair
        elif dimension in ("BareExceptAntiPattern", "SilentExceptionSwallowing"):
            code_fixed = re.sub(r'except:\s*\n(\s+)pass', r'except Exception as err:\n\1import logging; logging.warning(f"Handled: {err}")', code)
            code_fixed = re.sub(r'except\s+Exception:\s*\n(\s+)pass', r'except Exception as err:\n\1import logging; logging.warning(f"Handled: {err}")', code_fixed)
            if code_fixed != code:
                return code_fixed, "boundary_assertion"

        # 6. Ambiguous Precedence repair
        elif dimension == "AmbiguousPrecedence":
            ambiguous_pattern = re.search(r'([a-zA-Z0-9_]+)\s*([&|^])\s*([a-zA-Z0-9_]+)\s*(==|!=|<|>|<=|>=)\s*([a-zA-Z0-9_]+)', code)
            if ambiguous_pattern:
                a, op, b, cmp_op, c = ambiguous_pattern.groups()
                old_expr = ambiguous_pattern.group(0)
                new_expr = f"({a} {op} {b}) {cmp_op} {c}"
                return code.replace(old_expr, new_expr), "boundary_assertion"

        # 7. Null Dereference repair
        elif dimension == "NullDereference":
            # Insert if var is not None check
            return None, "null_guard"

        return None, "unhandled_dimension"
