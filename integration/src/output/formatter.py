"""
Output formatter: pretty-prints analysis results to terminal.
"""
import json


def print_result(result: dict) -> None:
    print("\n" + "=" * 70)
    print("RESULTADO DA ANÁLISE DE INTEGRAÇÃO")
    print("=" * 70)

    print(f"\nResumo: {result.get('summary', 'N/A')}")

    best = result.get("best_match")
    if best:
        print(f"\nMELHOR CHAVE IDENTIFICADA")
        print(f"  Tabela A : {best['table_a']} — Colunas: {best['columns_a']}")
        print(f"  Tabela B : {best['table_b']} — Colunas: {best['columns_b']}")
        print(f"  Confiança: {best['confidence']:.2f}")
        print(f"  Justificativa: {best['justification']}")

    candidates = result.get("candidate_keys", [])
    if candidates:
        print(f"\nTOP {min(5, len(candidates))} CANDIDATOS:")
        for i, c in enumerate(candidates[:5], 1):
            print(
                f"  {i}. {c['table_a_columns']} ↔ {c['table_b_columns']}"
                f" | score={c['score']:.3f} | match={c.get('match_rate', 0):.1%}"
            )

    print("\n" + "=" * 70)
