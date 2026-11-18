#!/usr/bin/env python3
"""
Alinha contagens tp/fp/fn por segmento do modelo especializado (relatório JSON
do avaliador) com as do baseline Qwen (JSON de saída de
`avaliar_llm_ner_gold_standard.py`, campo `contagens_por_segmento`) e estima
IC 95% bootstrap da diferença de F1 micro (BERT menos Qwen), com a mesma
reamostragem pareada de segmentos em cada réplica.

Uso típico (após a corrida em gold_avaliacao/):

  python3 qualificacao/experimentos/modelos/qwen2.5_72b/bootstrap_pareado_f1_bert_qwen_gold.py \\
    --relatorio-bert qualificacao/experimentos/treinamento_referencia/gold_avaliacao/relatorio_avaliacao_entidades.json \\
    --resultados-qwen qualificacao/experimentos/modelos/qwen2.5_72b/gold_avaliacao/relatorio_avaliacao_entidades.json \\
    --saida qualificacao/experimentos/modelos/qwen2.5_72b/comparativo_bert/bootstrap_pareado_f1.json
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path
from typing import Any


def percentil_linear(amostra: list[float], p: float) -> float:
    if not amostra:
        return 0.0
    xs = sorted(amostra)
    m = len(xs)
    if m == 1:
        return float(xs[0])
    if p <= 0:
        return float(xs[0])
    if p >= 100:
        return float(xs[-1])
    k = (m - 1) * (p / 100.0)
    f = int(math.floor(k))
    c = int(math.ceil(k))
    if f == c:
        return float(xs[f])
    return float(xs[f] + (xs[c] - xs[f]) * (k - f))


def f1_micro_escalar(tp: float, fp: float, fn: float) -> float:
    if tp + fp <= 0:
        precisao = 0.0
    else:
        precisao = tp / (tp + fp)
    if tp + fn <= 0:
        revocacao = 0.0
    else:
        revocacao = tp / (tp + fn)
    if precisao + revocacao <= 0:
        return 0.0
    return 2 * (precisao * revocacao) / (precisao + revocacao)


def carregar_contagens_bert(relatorio: dict[str, Any]) -> list[dict[str, Any]]:
    chave = "contagens_por_segmento_bootstrap"
    lista = relatorio.get(chave)
    if not lista:
        raise KeyError(
            f"Relatório sem '{chave}'. Rode a avaliação no gold com bootstrap ativo."
        )
    return lista


def carregar_contagens_qwen(dados: dict[str, Any]) -> list[dict[str, Any]]:
    lista = dados.get("contagens_por_segmento")
    if not lista:
        raise KeyError(
            "JSON do Qwen sem 'contagens_por_segmento'. "
            "Use a versão atual de avaliar_llm_ner_gold_standard.py e salve o stdout completo."
        )
    return lista


def parear_na_ordem_do_bert(
    contagens_bert: list[dict[str, Any]],
    contagens_qwen: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str]]:
    mapa_qwen = {str(c["id"]): c for c in contagens_qwen}
    faltando: list[str] = []
    bert_p: list[dict[str, Any]] = []
    qwen_p: list[dict[str, Any]] = []
    for c in contagens_bert:
        ident = str(c["id"])
        if ident not in mapa_qwen:
            faltando.append(ident)
            continue
        bert_p.append(c)
        qwen_p.append(mapa_qwen[ident])
    return bert_p, qwen_p, faltando


def bootstrap_delta_f1_micro_pareado(
    bert: list[dict[str, Any]],
    qwen: list[dict[str, Any]],
    num_replicas: int,
    seed: int,
) -> dict[str, Any]:
    n = len(bert)
    if n == 0:
        return {"disponivel": False, "motivo": "sem_segmentos_pareados"}
    if len(qwen) != n:
        return {
            "disponivel": False,
            "motivo": "tamanhos_diferentes_apos_pareamento",
            "n_bert": n,
            "n_qwen": len(qwen),
        }
    if num_replicas <= 0:
        return {"disponivel": False, "motivo": "replicas_invalidas"}

    tp_b = [int(c["tp"]) for c in bert]
    fp_b = [int(c["fp"]) for c in bert]
    fn_b = [int(c["fn"]) for c in bert]
    tp_q = [int(c["tp"]) for c in qwen]
    fp_q = [int(c["fp"]) for c in qwen]
    fn_q = [int(c["fn"]) for c in qwen]

    f1_b_obs = f1_micro_escalar(float(sum(tp_b)), float(sum(fp_b)), float(sum(fn_b)))
    f1_q_obs = f1_micro_escalar(float(sum(tp_q)), float(sum(fp_q)), float(sum(fn_q)))
    delta_obs = f1_b_obs - f1_q_obs

    rng = random.Random(seed)
    delta_boot: list[float] = []
    for _ in range(int(num_replicas)):
        stb = sfb = sfnb = 0
        stq = sfq = sfnq = 0
        for __ in range(n):
            j = rng.randrange(n)
            stb += tp_b[j]
            sfb += fp_b[j]
            sfnb += fn_b[j]
            stq += tp_q[j]
            sfq += fp_q[j]
            sfnq += fn_q[j]
        delta_boot.append(
            f1_micro_escalar(float(stb), float(sfb), float(sfnb))
            - f1_micro_escalar(float(stq), float(sfq), float(sfnq))
        )

    p_lo = percentil_linear(delta_boot, 2.5)
    p_hi = percentil_linear(delta_boot, 97.5)

    return {
        "disponivel": True,
        "metrica": "delta_f1_micro_entidade_bert_menos_qwen",
        "unidade_reamostragem": "segmento_jsonl_pareado",
        "f1_micro_bert_observado": round(f1_b_obs, 6),
        "f1_micro_qwen_observado": round(f1_q_obs, 6),
        "delta_f1_micro_observado": round(delta_obs, 6),
        "delta_f1_micro_observado_pct": round(delta_obs * 100, 4),
        "ic_95_delta_inferior": p_lo,
        "ic_95_delta_superior": p_hi,
        "ic_95_delta_inferior_pct": round(p_lo * 100, 4),
        "ic_95_delta_superior_pct": round(p_hi * 100, 4),
        "num_segmentos": n,
        "num_replicas": int(num_replicas),
        "seed": int(seed),
        "metodo": "percentis_2_5_e_97_5_sobre_delta_em_bootstrap_pareado_por_segmento",
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Bootstrap pareado (F1 micro BERT − Qwen) no gold por segmento."
    )
    parser.add_argument(
        "--relatorio-bert",
        type=Path,
        required=True,
        help="JSON do avaliador (ex.: relatorio_avaliacao_entidades.json).",
    )
    parser.add_argument(
        "--resultados-qwen",
        type=Path,
        required=True,
        help="JSON completo salvo do stdout de avaliar_llm_ner_gold_standard.py.",
    )
    parser.add_argument(
        "--replicas",
        type=int,
        default=10_000,
        help="Número de réplicas bootstrap (padrão 10000, alinhado ao relatório BERT).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Semente (padrão 42, alinhado ao relatório BERT).",
    )
    parser.add_argument(
        "--permitir-parcial",
        action="store_true",
        help="Se faltar id do Qwen, pareia apenas os segmentos comuns (aviso em stderr).",
    )
    parser.add_argument(
        "--saida",
        type=Path,
        default=None,
        help="Opcional: grava o JSON do bootstrap neste caminho (além de stdout).",
    )
    args = parser.parse_args()

    if not args.relatorio_bert.is_file():
        print(f"Arquivo não encontrado: {args.relatorio_bert}", file=sys.stderr)
        return 1
    if not args.resultados_qwen.is_file():
        print(f"Arquivo não encontrado: {args.resultados_qwen}", file=sys.stderr)
        return 1

    relatorio = json.loads(args.relatorio_bert.read_text(encoding="utf-8"))
    qwen_json = json.loads(args.resultados_qwen.read_text(encoding="utf-8"))

    try:
        contagens_bert = carregar_contagens_bert(relatorio)
        contagens_qwen = carregar_contagens_qwen(qwen_json)
    except KeyError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    bert_p, qwen_p, faltando = parear_na_ordem_do_bert(contagens_bert, contagens_qwen)

    if faltando and not args.permitir_parcial:
        print(
            f"Erro: {len(faltando)} segmento(s) do BERT sem par no JSON do Qwen "
            f"(primeiros ids: {faltando[:8]}).",
            file=sys.stderr,
        )
        print(
            "Use --permitir-parcial para parear só os comuns ou regenere o Qwen no mesmo gold.",
            file=sys.stderr,
        )
        return 3

    if faltando:
        print(
            f"Aviso: {len(faltando)} segmentos ignorados (sem id correspondente no Qwen).",
            file=sys.stderr,
        )

    if len(bert_p) < len(contagens_bert):
        print(
            f"Aviso: pareamento parcial ({len(bert_p)} de {len(contagens_bert)} segmentos).",
            file=sys.stderr,
        )

    if len(bert_p) == 0:
        print("Nenhum segmento pareado.", file=sys.stderr)
        return 4

    resultado = bootstrap_delta_f1_micro_pareado(
        bert_p, qwen_p, args.replicas, args.seed
    )

    saida = {
        "bootstrap_delta_f1_micro_pareado": resultado,
        "relatorio_bert": str(args.relatorio_bert),
        "resultados_qwen": str(args.resultados_qwen),
        "segmentos_totais_bert": len(contagens_bert),
        "segmentos_pareados": len(bert_p),
        "ids_sem_par_no_qwen": faltando,
    }
    texto_json = json.dumps(saida, ensure_ascii=False, indent=2)
    print(texto_json)
    if args.saida is not None:
        args.saida.parent.mkdir(parents=True, exist_ok=True)
        args.saida.write_text(texto_json + "\n", encoding="utf-8")
        print(f"Relatório gravado em: {args.saida}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
