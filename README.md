# CodeAnba (코드안봐) 🛡️
### Dream-RSI Centum Protocol: 100-Layer Formal Verification Engine for AI Coding Agents
> *"코드 안 봐도 될 정도로 완벽한 무결점 코드를 수학과 논리학으로 증명한다"*

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Verification Layers](https://img.shields.io/badge/Verification%20Layers-100%2F100-brightgreen.svg)]()
[![Dream-RSI](https://img.shields.io/badge/Dream--RSI-Integrated-orange.svg)](https://github.com/zhengkid/Dream-RSI)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 💡 Overview

**CodeAnba**는 [Dream-RSI](https://github.com/zhengkid/Dream-RSI) (*Recursive Self-Improvement through Evolving Worlds*)의 **역사적 탐색 트리(Discovery DAG)** 기반 **오프라인 리플레이 시뮬레이터(Dreaming)** 및 **CEGIS(반례 기반 귀납적 합성)** 알고리즘을 형식 논리학과 결합한 **100계층(Centum) 코드 무결성 검증 & 자가 치유 엔진**입니다.

AI 코딩 에이전트(Devin, Claude Code, Antigravity, Cursor, GitHub Copilot 등)가 생성한 코드를 주입하면:
1. **100개의 수학적·공학적 검증 레이어(L001 ~ L100)**를 순차/병렬 통과시키고,
2. 오류 발견 시 Dream-RSI의 **꿈(Dreaming)** 속에서 오프라인 반례 시뮬레이션을 거쳐 회귀 없는 최소 편집 패치를 합성하며,
3. 100/100 통과 시 형식 증명 인증서(**The Centum Seal**)를 발급하여 100% 오류 없는 코드로 전환합니다.

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    subgraph AgentSpace["AI Coding Agent Frontier"]
        Agent["Coding Agent (LLM)"] -->|"Generates Code Candidate"| CodeIn["Raw Candidate Code"]
    end

    subgraph CentumEngine["Centum 100-Layer Verification Pipeline"]
        CodeIn --> T1["Tier 1: Lexical & AST (L001-L010)"]
        T1 --> T2["Tier 2: Static Types (L011-L020)"]
        T2 --> T3["Tier 3: Abstract Interpretation (L021-L030)"]
        T3 --> T4["Tier 4: Formal Logic & Hoare (L031-L040)"]
        T4 --> T5["Tier 5: Concurrency & Memory (L041-L050)"]
        T5 --> T6["Tier 6: Dynamic Hermetic Fuzzing (L051-L060)"]
        T6 --> T7["Tier 7: Metamorphic Testing (L061-L070)"]
        T7 --> T8["Tier 8: Security & Crypto (L071-L080)"]
        T8 --> T9["Tier 9: Robustness & Fault Tolerance (L081-L090)"]
        T9 --> T10["Tier 10: Dream-RSI Certification (L091-L100)"]
    end

    subgraph DreamRSI["Dream-RSI Replay & Self-Healing Loop"]
        FailDetected{"Any Layer Failed?"} -->|"Yes (Refuting Counterexample)"| TreeIngest["Historical Tree Ingestion T = (V,E)"]
        TreeIngest --> DreamSim["Dream Replay Simulator (Offline Dreaming)"]
        DreamSim --> CEGIS["CEGIS & Q-Credit Policy (L093-L095)"]
        CEGIS --> ASTHealer["AST Self-Healing Rewriter (L098)"]
        ASTHealer -->|"Synthesized Patch"| T1
    end

    T10 --> FailDetected
    FailDetected -->|"No (100/100 Passed)"| Certified["★ THE CENTUM SEAL ★ Formal Proof Certificate"]
```

---

## 📊 The 100 Verification Layers (10 Tiers)

전체 100개 레이어의 상세 수학적 불변식 및 명세는 [docs/SPECIFICATION.md](docs/SPECIFICATION.md)를 참조하십시오.

| 티어 (Tier) | 계층 범위 | 핵심 이론 | 검증 및 치유 대상 |
|---|---|---|---|
| **Tier 1: Lexical & AST Integrity** | L001 – L010 | 형식 문법론, 순환 복잡도 | 인코딩 트로이목마, 파싱 불능, 빌트인 스코프 섀도잉, McCabe 복잡도 초과 |
| **Tier 2: Static Type Theory** | L011 – L020 | Curry-Howard, ADT 완전성 | Nullable `None` 역참조, 패턴매칭 비완전성, 가변 기본 인자(`def f(x=[])`) |
| **Tier 3: Abstract Interpretation** | L021 – L030 | Galois Connection, Taint Flow | 0으로 나누기, 구간 오버플로, 미초기화 변수 분기, 인젝션 소스-싱크 오염 |
| **Tier 4: Formal Logic & Hoare** | L031 – L040 | Hoare Triples $\{P\} C \{Q\}$, SMT | 사전/사후 계약 위반, 루프 불변량 파괴, 정지 증명 순위 함수, SMT 모순 경로 |
| **Tier 5: Concurrency & Memory** | L041 – L050 | Happens-Before, Wait-For Graph | 데이터 레이스, 데드락 환형 대기, 라이블록 번아웃, TOCTOU 원자성 결함 |
| **Tier 6: Dynamic Hermetic Fuzzing** | L051 – L060 | Hermetic Isolation, Property Testing | 극단 경계값($\text{NaN}, \infty, 0, -1$) 크래시, GC 메모리 누수, 점근 시간 복잡도 폭발 |
| **Tier 7: Metamorphic Testing** | L061 – L070 | Metamorphic Relations, Idempotency | 순열 불변성, 단조성 깨짐, 직렬화 가역성 손실, 부동소수점 정밀도 붕괴 |
| **Tier 8: Security & Threat Vector** | L071 – L080 | Least Privilege, CSPRNG | SQL 인젝션, Shell RCE, 비보안 pickle 역직렬화, ReDoS 지수 백트래킹, 비밀키 유출 |
| **Tier 9: Robustness & Fault Tolerance**| L081 – L090 | Fail-Fast Theory, State Machine, RAII | bare except 에러 은폐, 파일/소켓 자원 누수, 재시도 폭풍, 환경변수 누락 |
| **Tier 10: Dream-RSI Engine** | L091 – L100 | Historical Tree Simulator, CEGIS | 과거 반례 회귀 방지, 오프라인 크레딧 할당, 자동 복구 AST 재작성, Centum 최종 보증 |

---

## 🚀 Quickstart

### 1. 설치
```bash
git clone https://github.com/KANGSIK-SEO/codeanba.git
cd codeanba
pip install -e .
```

### 2. Python API (AI 코딩 에이전트 파이프라인 연동)
```python
from codeanba import verify_code

# 에이전트가 생성한 불완전한 코드
candidate_code = '''
def calculate_ratio(num: int, den: int) -> float:
    return num / den

def fetch_account(cursor, user_id: int):
    cursor.execute(f"SELECT * FROM accounts WHERE id = {user_id}")
    return cursor.fetchone()
'''

# 100계층 검증 및 Dream-RSI 자가 치유 실행
response = verify_code(candidate_code)

if response.success:
    print("인증 상태:", response.status) # CERTIFIED_FLAWLESS
    print("치유된 무결점 코드:\n", response.verified_code)
    print("증명서:\n", response.certificate.summary())
```

### 3. CLI 실행
```bash
# 파일 검증 및 치유
codeanba target_script.py -o certified_script.py

# 파이프라인 스트림 검증
cat untrusted_agent_code.py | codeanba -
```

### 4. 데모 실행
```bash
python3 demo.py
```

---

## 📜 Proof Certificate Example

```text
=== Formal Proof Certificate ===
Status: CERTIFIED BUG-FREE (Soundness Guaranteed)
Code Hash: ad38c782f3bcb3b8...
Layers Verified: 102/100
  - Clean Pass: 99
  - Dream-RSI Repaired: 3
Dream Iterations: 3
Invariants Satisfied: 100

[Tier Verification Breakdown]:
  • Tier 1: Lexical, Syntactic & AST Integrity: 10/10 Passed
  • Tier 2: Static Type Theory & Refinement Typing: 10/10 Passed
  • Tier 3: Abstract Interpretation & Data-Flow: 10/10 Passed
  • Tier 4: Formal Logic & Hoare Contract Verification: 10/10 Passed
  • Tier 5: Concurrency, Synchronization & Memory: 10/10 Passed
  • Tier 6: Dynamic Hermetic Execution & Boundary Fuzzing: 10/10 Passed
  • Tier 7: Metamorphic Relations & Semantic Equivalence: 10/10 Passed
  • Tier 8: Security, Cryptography & Threat Neutralization: 10/10 Passed
  • Tier 9: Robustness, Fault Tolerance & Resilience: 10/10 Passed
  • Tier 10: Dream-RSI Recursive Self-Improvement & Meta-Search: 10/10 Passed
```

---

## 🔗 References & Credits
- **Dream-RSI**: [https://github.com/zhengkid/Dream-RSI](https://github.com/zhengkid/Dream-RSI) (*Recursive Self-Improvement through Evolving Worlds*)
- **Floyd-Hoare Logic**: *An Axiomatic Basis for Computer Programming (C.A.R. Hoare)*
- **Abstract Interpretation**: *A unified lattice model for static analysis of programs (Patrick & Radhia Cousot)*

---

## 📄 License
MIT License. Copyright (c) 2026 KANGSIK-SEO.
