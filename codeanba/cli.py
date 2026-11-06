"""
Command-Line Interface (CLI) for Dream-RSI 100-Layer Verification Engine
Usage:
    python3 -m codeanba.cli <path_to_code.py>
    cat script.py | python3 -m codeanba.cli -
"""

import argparse
import sys
from codeanba.agent_bridge import CodingAgentGatekeeper

def main():
    parser = argparse.ArgumentParser(
        description="Dream-RSI Centum 100-Layer Formal Verification Engine for AI Coding Agents"
    )
    parser.add_argument(
        "file",
        nargs="?",
        default="-",
        help="Path to Python file to verify (or '-' for stdin)",
    )
    parser.add_argument(
        "--output",
        "-o",
        help="Path to save verified code artifact (default: prints to stdout)",
    )
    parser.add_argument(
        "--max-rounds",
        type=int,
        default=6,
        help="Maximum Dream-RSI self-improvement iterations (default: 6)",
    )

    args = parser.parse_args()

    if args.file == "-":
        code = sys.stdin.read()
    else:
        with open(args.file, "r", encoding="utf-8") as f:
            code = f.read()

    print("[*] Ingesting code into Dream-RSI 100-Layer Verification Pipeline...", file=sys.stderr)
    gatekeeper = CodingAgentGatekeeper()
    response = gatekeeper.process_code(code, max_healing_rounds=args.max_rounds)

    print(f"[*] Verification Status: {response.status}", file=sys.stderr)
    print(f"[*] Layers Passed: {response.passed_layers_count}/{response.total_layers_count}", file=sys.stderr)
    print(f"[*] Dream Replay Healing Rounds: {response.dream_replay_iterations}", file=sys.stderr)

    if response.certificate:
        print("\n" + response.certificate.summary() + "\n", file=sys.stderr)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as out_f:
            out_f.write(response.verified_code)
        print(f"[*] Certified code saved to: {args.output}", file=sys.stderr)
    else:
        print(response.verified_code)

    if not response.success:
        sys.exit(1)

if __name__ == "__main__":
    main()
