#!/usr/bin/env python3
"""
Avalia o baseline generativo (Qwen-2.5-72B via Ollama) no Gold Standard
(Exact Match em nível de entidade: texto normalizado + rótulo).

Pacote: qualificacao/experimentos/modelos/qwen2.5_72b/

Prompt padrão: prompts/prompt_gold_qwen25.txt (Apêndice prompt_gold; prefixos
de tipo fora do span, alinhado às diretrizes canônicas). Cold start histórico
permanece em scripts/prompt_pre_rotulagem_qwen25.txt na raiz do repositório.

Saída JSON (stdout e, se informado, --saida-relatorio): F1 micro/macro,
por_rotulo, IC 95% bootstrap do F1 micro por segmento, contagens_por_segmento
(com duracao_s). Use mesclar_qwen_gold_avaliacao.py e
bootstrap_pareado_f1_bert_qwen_gold.py neste mesmo diretório.

Ollama: POST /api/chat. Opcional: --backend openai.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import re
import sys
import time
import unicodedata
import urllib.request
from pathlib import Path
from typing import Any


def log_stderr(mensagem: str) -> None:
    print(mensagem, file=sys.stderr, flush=True)


def carregar_dotenv_simples(caminho: Path) -> None:
    if not caminho.is_file():
        return
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        if "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        chave = chave.strip()
        valor = valor.strip().strip("'").strip('"')
        if chave and chave not in os.environ:
            os.environ[chave] = valor


def normalizar_texto(texto: str) -> str:
    texto = texto.lower().strip()
    texto = re.sub(r"\s+", " ", texto)
    return texto


def capturar_vram_nvidia_smi() -> dict[str, Any]:
    """Lê nvidia-smi e isola a VRAM do processo Ollama (llama-server), se houver."""
    from datetime import datetime, timezone

    agora = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    info: dict[str, Any] = {
        "disponivel": False,
        "capturado_em": agora,
        "fonte": "nvidia-smi",
    }
    try:
        import subprocess

        gpus_raw = subprocess.check_output(
            [
                "nvidia-smi",
                "--query-gpu=index,name,memory.used,memory.total,utilization.gpu",
                "--format=csv,noheader,nounits",
            ],
            text=True,
            timeout=15,
        )
        apps_raw = subprocess.check_output(
            [
                "nvidia-smi",
                "--query-compute-apps=gpu_uuid,pid,process_name,used_gpu_memory",
                "--format=csv,noheader,nounits",
            ],
            text=True,
            timeout=15,
        )
    except (FileNotFoundError, subprocess.SubprocessError, OSError) as exc:
        info["motivo"] = f"falha_nvidia_smi: {exc}"
        return info

    gpus: list[dict[str, Any]] = []
    for linha in gpus_raw.splitlines():
        partes = [p.strip() for p in linha.split(",")]
        if len(partes) < 5:
            continue
        try:
            gpus.append(
                {
                    "index": int(partes[0]),
                    "name": partes[1],
                    "memory_used_mib": int(float(partes[2])),
                    "memory_total_mib": int(float(partes[3])),
                    "utilization_gpu_pct": int(float(partes[4])),
                }
            )
        except ValueError:
            continue

    # Mapa uuid -> index (query-compute-apps usa uuid; fallback por ordem se falhar)
    uuid_para_indice: dict[str, int] = {}
    try:
        import subprocess as _sp

        mapa = _sp.check_output(
            ["nvidia-smi", "--query-gpu=index,uuid", "--format=csv,noheader"],
            text=True,
            timeout=15,
        )
        for linha in mapa.splitlines():
            partes = [p.strip() for p in linha.split(",")]
            if len(partes) >= 2:
                uuid_para_indice[partes[1]] = int(partes[0])
    except (FileNotFoundError, subprocess.SubprocessError, OSError, ValueError):
        pass

    processos_ollama: list[dict[str, Any]] = []
    total_ollama = 0
    for linha in apps_raw.splitlines():
        partes = [p.strip() for p in linha.split(",")]
        if len(partes) < 4:
            continue
        nome = partes[2]
        if "ollama" not in nome.lower() and "llama-server" not in nome.lower():
            continue
        try:
            mem = int(float(partes[3]))
            pid = int(partes[1])
        except ValueError:
            continue
        gpu_idx = uuid_para_indice.get(partes[0])
        processos_ollama.append(
            {
                "gpu_index": gpu_idx,
                "gpu_uuid": partes[0],
                "pid": pid,
                "process_name": nome,
                "used_gpu_memory_mib": mem,
            }
        )
        total_ollama += mem

    # Placa principal = GPU com maior alocação do Ollama nesta corrida.
    por_gpu: dict[int, int] = {}
    for proc in processos_ollama:
        idx = proc.get("gpu_index")
        if idx is None:
            continue
        por_gpu[int(idx)] = por_gpu.get(int(idx), 0) + int(proc["used_gpu_memory_mib"])
    gpu_principal_idx = None
    gpu_principal_mib = 0
    if por_gpu:
        gpu_principal_idx = max(por_gpu.items(), key=lambda kv: kv[1])[0]
        gpu_principal_mib = por_gpu[gpu_principal_idx]
    nome_gpu = next(
        (g["name"] for g in gpus if g.get("index") == gpu_principal_idx),
        None,
    )

    info.update(
        {
            "disponivel": True,
            "gpus": gpus,
            "processos_ollama_llama_server": processos_ollama,
            "gpu_principal": {
                "index": gpu_principal_idx,
                "name": nome_gpu,
                "used_gpu_memory_mib": gpu_principal_mib,
                "used_gpu_memory_gib": round(gpu_principal_mib / 1024.0, 2),
            },
            "vram_por_gpu_mib": {str(k): v for k, v in sorted(por_gpu.items())},
            "vram_ollama_total_mib": total_ollama,
            "vram_ollama_total_gib": round(total_ollama / 1024.0, 2),
            "vram_gpu_principal_somente_mib": gpu_principal_mib,
            "vram_gpu_principal_somente_gib": round(gpu_principal_mib / 1024.0, 2),
            "observacao": (
                "Apenas processos ollama/llama-server desta máquina. "
                "gpu_principal = placa com maior alocação do Ollama (nesta corrida, tipicamente GPU 0)."
            ),
        }
    )
    return info


def calcular_f1_micro_de_totais_entidade(tp: float, fp: float, fn: float) -> float:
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


def percentil_linear(amostra: list[float], p: float) -> float:
    """Percentil em [0, 100], interpolação linear (comportamento alinhado ao numpy.percentile)."""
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


def calcular_ic_bootstrap_f1_micro_por_segmento(
    contagens_por_segmento: list[dict[str, Any]],
    num_replicas: int,
    seed: int,
) -> dict[str, Any]:
    n = len(contagens_por_segmento)
    if n == 0 or num_replicas <= 0:
        return {
            "disponivel": False,
            "motivo": "sem_segmentos_ou_replicas_invalidas",
            "num_segmentos": n,
            "num_replicas": int(num_replicas),
        }

    tp_list = [int(c["tp"]) for c in contagens_por_segmento]
    fp_list = [int(c["fp"]) for c in contagens_por_segmento]
    fn_list = [int(c["fn"]) for c in contagens_por_segmento]

    f1_observado = calcular_f1_micro_de_totais_entidade(
        float(sum(tp_list)), float(sum(fp_list)), float(sum(fn_list))
    )

    rng = random.Random(seed)
    f1_boot: list[float] = []
    for _ in range(int(num_replicas)):
        tb = fb = fnb = 0
        for __ in range(n):
            j = rng.randrange(n)
            tb += tp_list[j]
            fb += fp_list[j]
            fnb += fn_list[j]
        f1_boot.append(
            calcular_f1_micro_de_totais_entidade(float(tb), float(fb), float(fnb))
        )

    return {
        "disponivel": True,
        "metrica": "f1_micro_entidade",
        "unidade_reamostragem": "segmento_jsonl",
        "f1_micro_observado": float(f1_observado),
        "ic_95_inferior": percentil_linear(f1_boot, 2.5),
        "ic_95_superior": percentil_linear(f1_boot, 97.5),
        "num_segmentos": n,
        "num_replicas": int(num_replicas),
        "seed": int(seed),
        "metodo": "percentis_2_5_e_97_5_sobre_distribuicao_bootstrap",
    }


ESTRATOS_GOLD: dict[str, list[str]] = {
    "estrutural": [
        "CEP", "CNPJ", "CODIGO_IDENTIFICADOR", "CPF", "CTPS", "DADO_BANCARIO",
        "EMAIL", "IDENTIDADE", "IDENTIFICADOR_DIGITAL", "IP", "MATRICULA",
        "OAB", "PIS", "PORCENTAGEM", "TELEFONE", "URL", "VALOR_MONETARIO",
    ],
    "textual": [
        "ENDERECO", "ESTADO_CIVIL", "HORARIO", "JURISPRUDENCIA", "LEGISLACAO",
        "NACIONALIDADE", "NOME_PESSOA", "NUMERO_GENERICO", "ORGANIZACAO",
        "PAIS_ESTADO_CIDADE", "PERIODO_TEMPO",
    ],
    "sensivel": [
        "CONVICCAO_RELIGIOSA", "DADO_SAUDE_VIDA_SEXUAL",
        "OPINIAO_POLITICA", "ORIGEM_RACIAL_ETNICA",
    ],
}


def calcular_bootstrap_detalhado_por_segmento(
    contagens_por_segmento_rotulo: list[dict[str, tuple[int, int, int]]],
    rotulos_ativos: list[str],
    num_replicas: int,
    seed: int,
) -> dict[str, Any]:
    """Calcula IC 95% por bootstrap para F1 macro global, estratos e classes."""
    n = len(contagens_por_segmento_rotulo)
    if n == 0 or num_replicas <= 0 or not rotulos_ativos:
        return {"disponivel": False}

    totais_obs: dict[str, list[int]] = {r: [0, 0, 0] for r in rotulos_ativos}
    for seg in contagens_por_segmento_rotulo:
        for r, (tp, fp, fn) in seg.items():
            if r in totais_obs:
                totais_obs[r][0] += tp
                totais_obs[r][1] += fp
                totais_obs[r][2] += fn

    def _f1_macro_de_totais(tot: dict[str, list[int]], lista_rotulos: list[str]) -> float:
        f1s = [
            calcular_f1_micro_de_totais_entidade(float(tot[r][0]), float(tot[r][1]), float(tot[r][2]))
            for r in lista_rotulos
            if r in tot
        ]
        return sum(f1s) / len(f1s) if f1s else 0.0

    def _f1_micro_de_totais(tot: dict[str, list[int]], lista_rotulos: list[str]) -> float:
        tp_s = sum(tot[r][0] for r in lista_rotulos if r in tot)
        fp_s = sum(tot[r][1] for r in lista_rotulos if r in tot)
        fn_s = sum(tot[r][2] for r in lista_rotulos if r in tot)
        return calcular_f1_micro_de_totais_entidade(float(tp_s), float(fp_s), float(fn_s))

    rng = random.Random(seed)
    boot_macro_global: list[float] = []
    boot_classe: dict[str, list[float]] = {r: [] for r in rotulos_ativos}
    boot_estrato_micro: dict[str, list[float]] = {e: [] for e in ESTRATOS_GOLD}
    boot_estrato_macro: dict[str, list[float]] = {e: [] for e in ESTRATOS_GOLD}

    for _ in range(int(num_replicas)):
        amostra = {r: [0, 0, 0] for r in rotulos_ativos}
        for __ in range(n):
            seg = contagens_por_segmento_rotulo[rng.randrange(n)]
            for r, (tp, fp, fn) in seg.items():
                if r in amostra:
                    amostra[r][0] += tp
                    amostra[r][1] += fp
                    amostra[r][2] += fn
        boot_macro_global.append(_f1_macro_de_totais(amostra, rotulos_ativos))
        for r in rotulos_ativos:
            boot_classe[r].append(
                calcular_f1_micro_de_totais_entidade(
                    float(amostra[r][0]), float(amostra[r][1]), float(amostra[r][2])
                )
            )
        for nome_est, cls_est in ESTRATOS_GOLD.items():
            boot_estrato_micro[nome_est].append(_f1_micro_de_totais(amostra, cls_est))
            boot_estrato_macro[nome_est].append(_f1_macro_de_totais(amostra, cls_est))

    estratos_out: dict[str, Any] = {}
    for nome_est, cls_est in ESTRATOS_GOLD.items():
        tp_e = sum(totais_obs[r][0] for r in cls_est if r in totais_obs)
        fp_e = sum(totais_obs[r][1] for r in cls_est if r in totais_obs)
        fn_e = sum(totais_obs[r][2] for r in cls_est if r in totais_obs)
        estratos_out[nome_est] = {
            "tp": tp_e,
            "fp": fp_e,
            "fn": fn_e,
            "f1_micro": round(_f1_micro_de_totais(totais_obs, cls_est), 6),
            "f1_micro_ic95": [
                round(percentil_linear(boot_estrato_micro[nome_est], 2.5), 6),
                round(percentil_linear(boot_estrato_micro[nome_est], 97.5), 6),
            ],
            "f1_macro": round(_f1_macro_de_totais(totais_obs, cls_est), 6),
            "f1_macro_ic95": [
                round(percentil_linear(boot_estrato_macro[nome_est], 2.5), 6),
                round(percentil_linear(boot_estrato_macro[nome_est], 97.5), 6),
            ],
        }

    return {
        "disponivel": True,
        "f1_macro_observado": round(_f1_macro_de_totais(totais_obs, rotulos_ativos), 6),
        "f1_macro_ic95_inferior": round(percentil_linear(boot_macro_global, 2.5) * 100, 2),
        "f1_macro_ic95_superior": round(percentil_linear(boot_macro_global, 97.5) * 100, 2),
        "por_estrato": estratos_out,
        "por_classe_ic95": {
            r: [
                round(percentil_linear(boot_classe[r], 2.5), 6),
                round(percentil_linear(boot_classe[r], 97.5), 6),
            ]
            for r in rotulos_ativos
        },
    }


def comparar_entidades(
    reais: list[dict[str, Any]],
    preditas: list[dict[str, Any]],
) -> tuple[int, int, int]:
    reais_validos = [
        e for e in reais if isinstance(e, dict) and "text" in e and "label" in e
    ]
    preditas_validas = [
        e for e in preditas if isinstance(e, dict) and "text" in e and "label" in e
    ]
    reais_set = {(normalizar_texto(e["text"]), e["label"]) for e in reais_validos}
    preditas_set = {
        (normalizar_texto(e["text"]), e["label"]) for e in preditas_validas
    }
    tp = len(reais_set & preditas_set)
    fp = len(preditas_set - reais_set)
    fn = len(reais_set - preditas_set)
    return tp, fp, fn


def coletar_rotulos_gold_em_exemplos(exemplos: list[dict[str, Any]]) -> set[str]:
    rotulos: set[str] = set()
    for ex in exemplos:
        for ent in ex.get("entities") or []:
            if isinstance(ent, dict) and ent.get("label"):
                rotulos.add(str(ent["label"]))
    return rotulos


def inicializar_acumulo_por_rotulo(rotulos_gold: set[str]) -> dict[str, dict[str, int]]:
    return {r: {"tp": 0, "fp": 0, "fn": 0} for r in rotulos_gold}


def atualizar_metricas_por_rotulo(
    reais: list[dict[str, Any]],
    preditas: list[dict[str, Any]],
    acumulo: dict[str, dict[str, int]],
) -> None:
    rotulos_segmento: set[str] = set()
    for ent in reais:
        if isinstance(ent, dict) and ent.get("label"):
            rotulos_segmento.add(str(ent["label"]))
    for ent in preditas:
        if isinstance(ent, dict) and ent.get("label"):
            rotulos_segmento.add(str(ent["label"]))
    for rotulo in rotulos_segmento:
        if rotulo not in acumulo:
            acumulo[rotulo] = {"tp": 0, "fp": 0, "fn": 0}
        reais_r = [e for e in reais if isinstance(e, dict) and e.get("label") == rotulo]
        pred_r = [e for e in preditas if isinstance(e, dict) and e.get("label") == rotulo]
        tp, fp, fn = comparar_entidades(reais_r, pred_r)
        acumulo[rotulo]["tp"] += tp
        acumulo[rotulo]["fp"] += fp
        acumulo[rotulo]["fn"] += fn


def montar_relatorio_por_rotulo(
    acumulo: dict[str, dict[str, int]],
) -> tuple[dict[str, Any], float]:
    por_rotulo: dict[str, Any] = {}
    f1_por_rotulo: list[float] = []
    for rotulo in sorted(acumulo.keys()):
        tp = acumulo[rotulo]["tp"]
        fp = acumulo[rotulo]["fp"]
        fn = acumulo[rotulo]["fn"]
        suporte_gold = tp + fn
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        f1_por_rotulo.append(f1)
        por_rotulo[rotulo] = {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "suporte_gold": suporte_gold,
            "precisao": round(prec, 6),
            "recall": round(rec, 6),
            "f1": round(f1, 6),
        }
    f1_macro = sum(f1_por_rotulo) / len(f1_por_rotulo) if f1_por_rotulo else 0.0
    return por_rotulo, f1_macro


def chave_rotulo_prompt(rotulo: str) -> str:
    r = rotulo.strip().lower()
    r = unicodedata.normalize("NFD", r)
    r = "".join(c for c in r if unicodedata.category(c) != "Mn")
    r = re.sub(r"\s+", " ", r).strip()
    return r


ROTULOS_SCHEMA_GOLD: frozenset[str] = frozenset(
    {
        "CEP",
        "CNPJ",
        "CODIGO_IDENTIFICADOR",
        "CONVICCAO_RELIGIOSA",
        "CPF",
        "CTPS",
        "DADO_BANCARIO",
        "DADO_SAUDE_VIDA_SEXUAL",
        "EMAIL",
        "ENDERECO",
        "ESTADO_CIVIL",
        "HORARIO",
        "IDENTIDADE",
        "IDENTIFICADOR_DIGITAL",
        "IP",
        "JURISPRUDENCIA",
        "LEGISLACAO",
        "MATRICULA",
        "NACIONALIDADE",
        "NOME_PESSOA",
        "NUMERO_GENERICO",
        "OAB",
        "OPINIAO_POLITICA",
        "ORGANIZACAO",
        "ORIGEM_RACIAL_ETNICA",
        "PAIS_ESTADO_CIDADE",
        "PERIODO_TEMPO",
        "PIS",
        "PORCENTAGEM",
        "TELEFONE",
        "URL",
        "VALOR_MONETARIO",
    }
)

CHAVE_ROTULO_PROMPT_PARA_GOLD: dict[str, str] = {
    "pessoa": "NOME_PESSOA",
    "organizacao": "ORGANIZACAO",
    "pce": "PAIS_ESTADO_CIDADE",
    "local": "ENDERECO",
    "cep": "CEP",
    "numero da casa": "NUMERO_GENERICO",
    "cpf": "CPF",
    "cnpj": "CNPJ",
    "identidade": "IDENTIDADE",
    "ctps": "CTPS",
    "pis": "PIS",
    "oab": "OAB",
    "matricula": "MATRICULA",
    "numero interno": "CODIGO_IDENTIFICADOR",
    "dinheiro": "VALOR_MONETARIO",
    "porcentagem": "PORCENTAGEM",
    "dados bancarios": "DADO_BANCARIO",
    "numeros": "NUMERO_GENERICO",
    "data": "PERIODO_TEMPO",
    "hora": "HORARIO",
    "telefone": "TELEFONE",
    "e-mail": "EMAIL",
    "email": "EMAIL",
    "url": "URL",
    "legislacao": "LEGISLACAO",
    "jurisprudencia": "JURISPRUDENCIA",
    "ip": "IP",
}


def mapear_rotulo_prompt_para_gold(rotulo_bruto: str) -> str | None:
    if not isinstance(rotulo_bruto, str):
        return None
    candidato = rotulo_bruto.strip().upper().replace(" ", "_")
    if candidato in ROTULOS_SCHEMA_GOLD:
        return candidato
    chave = chave_rotulo_prompt(rotulo_bruto)
    return CHAVE_ROTULO_PROMPT_PARA_GOLD.get(chave)


def carregar_template_prompt_pre_rotulagem(caminho_template: Path) -> str:
    if not caminho_template.is_file():
        raise FileNotFoundError(
            f"Arquivo de prompt não encontrado: {caminho_template}. "
            "Use --prompt com caminho absoluto ou relativo ao repositório."
        )
    return caminho_template.read_text(encoding="utf-8")


def resolver_caminho_saida(caminho: Path, raiz: Path, pacote: Path) -> Path:
    """Resolve --saida-* relativo à raiz do repo ou ao pacote (sem duplicar path)."""
    if caminho.is_absolute():
        return caminho
    partes = caminho.parts
    if partes and partes[0] in {"qualificacao", "dataset", "src", "scripts", "resultados"}:
        return raiz / caminho
    if partes and partes[0] in {
        "gold_avaliacao",
        "ic95_bootstrap",
        "comparativo_bert",
        "prompts",
    }:
        return pacote / caminho
    candidato_raiz = raiz / caminho
    candidato_pacote = pacote / caminho
    if candidato_raiz.parent.exists():
        return candidato_raiz
    return candidato_pacote


def montar_mensagem_inferencia(
    texto_documento: str,
    template: str,
    diretrizes: str | None = None,
) -> str:
    marcador_texto = "<<<TEXTO_DOCUMENTO_AQUI>>>"
    marcador_diretrizes = "<<<DIRETRIZES_AQUI>>>"
    if marcador_texto not in template:
        raise ValueError(f"Template de prompt sem o marcador {marcador_texto!r}.")
    mensagem = template
    if marcador_diretrizes in mensagem:
        if diretrizes is None:
            raise ValueError(
                f"Template contém {marcador_diretrizes!r}, mas --diretrizes não foi informado."
            )
        mensagem = mensagem.replace(marcador_diretrizes, diretrizes)
    elif diretrizes is not None:
        # Injeta bloco antes do texto se o template não tiver marcador explícito.
        bloco = (
            "\n\n# ESPECIFICAÇÃO CANÔNICA DE ANOTAÇÃO (documento completo)\n"
            + diretrizes.strip()
            + "\n"
        )
        mensagem = mensagem.replace(marcador_texto, bloco + "\n" + marcador_texto)
    return mensagem.replace(marcador_texto, texto_documento)


def _intervalo_livre(
    inicio: int, fim: int, ocupados: list[tuple[int, int]]
) -> bool:
    for a, b in ocupados:
        if inicio < b and a < fim:
            return False
    return True


def _localizar_trecho(
    texto_doc: str, trecho: str, ocupados: list[tuple[int, int]]
) -> tuple[int, int] | None:
    if not trecho:
        return None
    pos = 0
    while True:
        i = texto_doc.find(trecho, pos)
        if i < 0:
            return None
        fim = i + len(trecho)
        if _intervalo_livre(i, fim, ocupados):
            return (i, fim)
        pos = i + 1


def processar_resposta_text_label_para_entidades_gold(
    texto: str, bruto: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    entidades: list[dict[str, Any]] = []
    ocupados: list[tuple[int, int]] = []
    n = len(texto)

    for item in bruto:
        if not isinstance(item, dict):
            continue
        label_bruto = item.get("label")
        trecho = item.get("text")
        if not isinstance(label_bruto, str):
            continue
        label_gold = mapear_rotulo_prompt_para_gold(label_bruto)
        if label_gold is None:
            continue

        inicio_fim: tuple[int, int] | None = None
        if "start" in item and "end" in item:
            try:
                s = int(item["start"])
                e = int(item["end"])
            except (TypeError, ValueError):
                s, e = -1, -1
            if 0 <= s < e <= n and _intervalo_livre(s, e, ocupados):
                fatia = texto[s:e]
                if not (isinstance(trecho, str) and trecho) or fatia == trecho:
                    inicio_fim = (s, e)
        if inicio_fim is None:
            if not isinstance(trecho, str) or not trecho:
                continue
            local = _localizar_trecho(texto, trecho, ocupados)
            if local is None:
                continue
            inicio_fim = local

        s, e = inicio_fim
        trecho_final = texto[s:e]
        if not trecho_final.strip():
            continue
        ocupados.append((s, e))
        entidades.append(
            {
                "start": s,
                "end": e,
                "label": label_gold,
                "text": trecho_final,
                "label_prompt_origem": label_bruto.strip(),
            }
        )
    return entidades


def _aspas_duplas_escapada(s: str, posicao: int) -> bool:
    """True se o caractere em posicao é aspas escapadas (\" dentro de string JSON)."""
    if posicao >= len(s) or s[posicao] != '"':
        return False
    barras = 0
    j = posicao - 1
    while j >= 0 and s[j] == "\\":
        barras += 1
        j -= 1
    return barras % 2 == 1


def sanitizar_escapes_strings_json(fragmento_json: str) -> str:
    """
    Dentro de strings delimitadas por aspas duplas, duplica barras invertidas
    que não formam escapes válidos em JSON (\", \\, \/, \\b, \\f, \\n, \\r, \\t ou \\uXXXX).
    Corrige respostas de LLM com barra invertida literal em valores (p.ex. caminhos ou marcas).
    """
    saida: list[str] = []
    i = 0
    n = len(fragmento_json)
    em_string = False
    while i < n:
        ch = fragmento_json[i]
        if not em_string:
            if ch == '"':
                em_string = True
            saida.append(ch)
            i += 1
            continue
        if ch == '"':
            if _aspas_duplas_escapada(fragmento_json, i):
                saida.append(ch)
            else:
                em_string = False
                saida.append(ch)
            i += 1
            continue
        if ch == "\\":
            if i + 1 >= n:
                saida.append("\\\\")
                i += 1
                continue
            prox = fragmento_json[i + 1]
            if prox in '"\\/bfnrt':
                saida.append(ch)
                saida.append(prox)
                i += 2
                continue
            if prox == "u" and i + 6 <= n:
                hexa = fragmento_json[i + 2 : i + 6]
                if len(hexa) == 4 and all(
                    c in "0123456789abcdefABCDEF" for c in hexa
                ):
                    saida.append(fragmento_json[i : i + 6])
                    i += 6
                    continue
            saida.append("\\\\")
            i += 1
            continue
        saida.append(ch)
        i += 1
    return "".join(saida)


def extrair_json_array(conteudo: str) -> list[dict[str, Any]]:
    conteudo = conteudo.strip()
    bloco = re.search(r"```(?:json)?\s*(\[.*?\])\s*```", conteudo, re.DOTALL)
    if bloco:
        conteudo = bloco.group(1)
    inicio = conteudo.find("[")
    if inicio == -1:
        raise ValueError("Nenhum array JSON encontrado na resposta.")
    nivel = 0
    for i in range(inicio, len(conteudo)):
        c = conteudo[i]
        if c == "[":
            nivel += 1
        elif c == "]":
            nivel -= 1
            if nivel == 0:
                trecho = conteudo[inicio : i + 1]
                try:
                    return json.loads(trecho)
                except json.JSONDecodeError as exc_prim:
                    try:
                        trecho_corr = sanitizar_escapes_strings_json(trecho)
                        return json.loads(trecho_corr)
                    except json.JSONDecodeError as exc_sec:
                        raise exc_prim from exc_sec
    raise ValueError(
        "Array JSON incompleto: o array `[`…`]` não fechou antes do fim da resposta — "
        "em geração via Ollama, isso costuma ser truncamento por `--ollama-num-predict` "
        "(ou corte no servidor). Para textos longos com prompt canônico e muitos spans, "
        "subir o limite (ex.: 16384 ou 32768) ou usar `--ollama-num-predict -1` tende a resolver."
    )


def _detectar_fim_array_json(acumulado: str) -> bool:
    """
    Retorna True quando o primeiro array JSON aberto no texto já foi fechado.
    Ignora colchetes dentro de strings. Útil para cortar o stream assim que a
    resposta completa estiver disponível, sem precisar esperar o modelo parar.
    """
    inicio = acumulado.find("[")
    if inicio == -1:
        return False
    nivel = 0
    em_string = False
    i = inicio
    while i < len(acumulado):
        ch = acumulado[i]
        if em_string:
            if ch == "\\" and i + 1 < len(acumulado):
                i += 2
                continue
            if ch == '"':
                em_string = False
        else:
            if ch == '"':
                em_string = True
            elif ch == "[":
                nivel += 1
            elif ch == "]":
                nivel -= 1
                if nivel == 0:
                    return True
        i += 1
    return False


def chamar_ollama_chat(
    host: str,
    modelo: str,
    mensagem_usuario: str,
    timeout_s: int,
    num_predict: int | None,
    num_ctx: int | None = None,
) -> str:
    """
    Usa stream=True para receber tokens conforme chegam, parando assim que o
    array JSON fechar. Isso evita aguardar o modelo gerar tokens desnecessários
    (ou entrar em loop repetitivo) com stream=False, onde o socket timeout do
    Python não dispara enquanto a conexão TCP permanece ativa.
    """
    url = host.rstrip("/") + "/api/chat"
    opcoes: dict[str, Any] = {"temperature": 0}
    if num_predict is not None:
        opcoes["num_predict"] = num_predict
    if num_ctx is not None and num_ctx > 0:
        opcoes["num_ctx"] = num_ctx
    corpo = {
        "model": modelo,
        "messages": [{"role": "user", "content": mensagem_usuario}],
        "stream": True,
        "options": opcoes,
    }
    dados = json.dumps(corpo).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=dados,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    partes: list[str] = []
    acumulado = ""
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        for linha_raw in resp:
            texto_linha = linha_raw.decode("utf-8").strip()
            if not texto_linha:
                continue
            try:
                chunk = json.loads(texto_linha)
            except json.JSONDecodeError:
                continue
            delta = (chunk.get("message") or {}).get("content") or ""
            if delta:
                partes.append(delta)
                acumulado += delta
            if chunk.get("done"):
                break
            if _detectar_fim_array_json(acumulado):
                break
    return "".join(partes)


def chamar_openai_chat_completions(
    base_url: str,
    api_key: str,
    modelo: str,
    mensagem_usuario: str,
    timeout_s: int,
) -> str:
    url = base_url.rstrip("/") + "/v1/chat/completions"
    corpo = {
        "model": modelo,
        "messages": [{"role": "user", "content": mensagem_usuario}],
        "temperature": 0,
    }
    dados = json.dumps(corpo).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": "https://github.com/ner-modelos",
        "X-Title": "NER gold standard eval",
    }
    req = urllib.request.Request(url, data=dados, method="POST", headers=headers)
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    choices = payload.get("choices") or []
    if not choices:
        raise RuntimeError(f"Resposta sem choices: {payload}")
    msg = choices[0].get("message") or {}
    conteudo = msg.get("content")
    if not isinstance(conteudo, str):
        raise RuntimeError(f"Conteúdo inesperado: {payload}")
    return conteudo


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--arquivo",
        type=Path,
        default=Path("qualificacao/experimentos/gold_standard/amostras_1000.jsonl"),
        help=(
            "JSONL com text e entities (gold). "
            "Padrão: qualificacao/experimentos/gold_standard/amostras_1000.jsonl (relativo à raiz do repo)."
        ),
    )
    parser.add_argument(
        "--backend",
        choices=("ollama", "openai"),
        default=os.environ.get("LLM_NER_BACKEND", "ollama"),
        help="ollama: servidor local (padrão). openai: endpoint compatível com OpenAI.",
    )
    parser.add_argument(
        "--ollama-host",
        default=os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434"),
        help="URL do Ollama (ex.: http://127.0.0.1:11434).",
    )
    parser.add_argument(
        "--base-url",
        default=os.environ.get("LLM_BASE_URL", "https://api.openrouter.ai"),
        help="Com --backend openai: URL base (ex.: https://api.openrouter.ai).",
    )
    parser.add_argument(
        "--modelo",
        default=os.environ.get("LLM_NER_MODEL", ""),
        help="Nome do modelo no Ollama (ex.: qwen2.5:72b) ou na API OpenAI-compat.",
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("OPENROUTER_API_KEY")
        or os.environ.get("OPENAI_API_KEY")
        or "",
        help="Obrigatório apenas com --backend openai.",
    )
    parser.add_argument("--limite", type=int, default=0, help="Máximo de exemplos (0=todos).")
    parser.add_argument(
        "--somente-ids",
        default="",
        help=(
            "CSV de ids para filtrar o JSONL (ex.: uuid_1,uuid_2); útil para reexecutar "
            "só segmentos com falha e depois usar mesclar_qwen_gold_avaliacao.py."
        ),
    )
    parser.add_argument(
        "--pausa-s",
        type=float,
        default=0.0,
        help="Espera entre requisições em segundos (útil só para APIs remotas).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=600,
        help="Timeout por requisição em segundos (modelos grandes no Ollama podem demorar na 1ª carga).",
    )
    parser.add_argument(
        "--ollama-num-predict",
        type=int,
        default=int(os.environ.get("OLLAMA_NUM_PREDICT") or "16384"),
        help=(
            "Só para --backend ollama: limite máximo de tokens gerados (num_predict). "
            "Valores baixos cortam a resposta no meio do JSON (erro 'Array JSON incompleto') "
            "quando o modelo lista muitos objetos. Repetitivo + Apêndice A pode exceder 8k tokens "
            "de saída. Padrão 16384; suba (32768) se necessário ou -1 para ilimitado (atenção a --timeout)."
        ),
    )
    parser.add_argument(
        "--saida-predicoes",
        type=Path,
        default=None,
        help="Opcional: JSONL com predições por id.",
    )
    parser.add_argument(
        "--saida-relatorio",
        type=Path,
        default=None,
        help=(
            "Opcional: grava o JSON de métricas neste caminho "
            "(além de stdout). Ex.: gold_avaliacao/relatorio_avaliacao_entidades.json."
        ),
    )
    parser.add_argument(
        "--prompt",
        type=Path,
        default=None,
        help=(
            "Arquivo de template com o marcador <<<TEXTO_DOCUMENTO_AQUI>>>. "
            "Padrão: prompts/prompt_gold_qwen25.txt (neste pacote)."
        ),
    )
    parser.add_argument(
        "--diretrizes",
        type=Path,
        default=None,
        help=(
            "Markdown canônico de anotação (ex.: diretrizes_anotacao_ner.md). "
            "Substitui <<<DIRETRIZES_AQUI>>> no template, ou injeta antes do texto."
        ),
    )
    parser.add_argument(
        "--ollama-num-ctx",
        type=int,
        default=int(os.environ.get("OLLAMA_NUM_CTX") or "0"),
        help=(
            "Só Ollama: janela de contexto (num_ctx). Use >=65536 com diretrizes completas. "
            "0 = padrão do modelo no Ollama."
        ),
    )
    parser.add_argument(
        "--bootstrap-replicas",
        type=int,
        default=10_000,
        help="Réplicas do bootstrap por segmento para IC 95%% do F1 micro (0 desliga).",
    )
    parser.add_argument(
        "--bootstrap-seed",
        type=int,
        default=42,
        help="Semente do gerador pseudoaleatório do bootstrap.",
    )
    parser.add_argument(
        "--sem-bootstrap",
        action="store_true",
        help="Não calcula IC bootstrap do F1 micro.",
    )
    args = parser.parse_args()

    pacote = Path(__file__).resolve().parent
    raiz = pacote.parents[3]  # .../qualificacao/experimentos/modelos/qwen2.5_72b -> repo
    carregar_dotenv_simples(raiz / ".env")

    api_key = args.api_key or os.environ.get("OPENROUTER_API_KEY") or os.environ.get(
        "OPENAI_API_KEY", ""
    )

    modelo_efetivo = (args.modelo or "").strip()
    if not modelo_efetivo:
        if args.backend == "ollama":
            modelo_efetivo = "qwen2.5:72b"
        else:
            modelo_efetivo = "qwen/qwen2.5-72b-instruct"

    if args.backend == "openai" and not api_key:
        print(
            "Com --backend openai, defina OPENROUTER_API_KEY ou OPENAI_API_KEY (ou --api-key).",
            file=sys.stderr,
        )
        return 2

    caminho = args.arquivo if args.arquivo.is_absolute() else raiz / args.arquivo
    if not caminho.is_file():
        print(f"Arquivo não encontrado: {caminho}", file=sys.stderr)
        return 1

    if args.prompt is not None:
        caminho_prompt = (
            args.prompt
            if args.prompt.is_absolute()
            else (raiz / args.prompt if (raiz / args.prompt).is_file() else pacote / args.prompt)
        )
    else:
        caminho_prompt = pacote / "prompts" / "prompt_gold_qwen25.txt"

    try:
        template_prompt = carregar_template_prompt_pre_rotulagem(caminho_prompt)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    texto_diretrizes: str | None = None
    caminho_diretrizes: Path | None = None
    if args.diretrizes is not None:
        caminho_diretrizes = (
            args.diretrizes
            if args.diretrizes.is_absolute()
            else (
                raiz / args.diretrizes
                if (raiz / args.diretrizes).is_file()
                else pacote / args.diretrizes
            )
        )
        if not caminho_diretrizes.is_file():
            print(f"Diretrizes não encontradas: {caminho_diretrizes}", file=sys.stderr)
            return 1
        texto_diretrizes = caminho_diretrizes.read_text(encoding="utf-8")
        # Remove seções administrativas finais (validação/dificuldades/referências).
        corte = texto_diretrizes.find("\n## 3. Processo de Validação")
        if corte > 0:
            texto_diretrizes = texto_diretrizes[:corte].rstrip() + "\n"

    exemplos: list[dict[str, Any]] = []
    with caminho.open(encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()
            if not linha:
                continue
            exemplos.append(json.loads(linha))

    ids_csv = (args.somente_ids or "").strip()
    if ids_csv:
        ids_pedidos = [x.strip() for x in ids_csv.split(",") if x.strip()]
        por_id = {str(ex.get("id")): ex for ex in exemplos}
        ausentes = [i for i in ids_pedidos if i not in por_id]
        if ausentes:
            log_stderr(f"Aviso: ids não encontrados no arquivo: {ausentes}")
        exemplos = [por_id[i] for i in ids_pedidos if i in por_id]
        if not exemplos:
            print(
                "Nenhum exemplo após --somente-ids (lista vazia ou ids inexistentes).",
                file=sys.stderr,
            )
            return 1

    if args.limite > 0:
        exemplos = exemplos[: args.limite]

    total = len(exemplos)
    log_stderr(
        f"Início: {total} exemplo(s) | backend={args.backend} | modelo={modelo_efetivo} | "
        f"timeout={args.timeout}s | prompt={caminho_prompt}"
    )
    if caminho_diretrizes is not None:
        log_stderr(
            f"Diretrizes: {caminho_diretrizes} ({len(texto_diretrizes or '')} caracteres injetados)"
        )
    if args.backend == "ollama":
        np = args.ollama_num_predict
        log_stderr(
            f"Ollama num_predict={np} ({'ilimitado' if np == -1 else 'limite em tokens na resposta'})"
        )
        if args.ollama_num_ctx and args.ollama_num_ctx > 0:
            log_stderr(f"Ollama num_ctx={args.ollama_num_ctx}")
        log_stderr(
            "Dica: a primeira resposta pode levar vários minutos (carregar o modelo na GPU/RAM). "
            "Saída JSON final vai para stdout; progresso abaixo é stderr."
        )

    rotulos_gold_arquivo = coletar_rotulos_gold_em_exemplos(exemplos)
    acumulo_rotulos = inicializar_acumulo_por_rotulo(rotulos_gold_arquivo)
    contagens_por_segmento: list[dict[str, Any]] = []

    tp_total = fp_total = fn_total = 0
    caminho_predicoes: Path | None = None
    saida_f = None
    if args.saida_predicoes is not None:
        caminho_predicoes = resolver_caminho_saida(args.saida_predicoes, raiz, pacote)
        caminho_predicoes.parent.mkdir(parents=True, exist_ok=True)
        saida_f = caminho_predicoes.open("w", encoding="utf-8")
    t_inicio_lote = time.perf_counter()
    tempos_por_exemplo_s: list[float] = []
    contagens_por_segmento_rotulo: list[dict[str, tuple[int, int, int]]] = []
    tokens_total_avaliados = 0
    erros_inferencia = 0

    for idx, ex in enumerate(exemplos):
        eid = ex.get("id", f"linha_{idx}")
        texto = ex.get("text") or ""
        tokens_total_avaliados += int(ex.get("num_tokens") or len(texto.split()))
        gold = ex.get("entities") or []
        for ent in gold:
            if isinstance(ent, dict) and "start" in ent and "end" in ent:
                ent["text"] = texto[ent["start"] : ent["end"]]

        mensagem = montar_mensagem_inferencia(
            texto, template_prompt, diretrizes=texto_diretrizes
        )
        log_stderr(
            f"[{idx + 1}/{total}] id={eid!r} — enviando ao modelo "
            f"({len(texto)} caracteres no texto; prompt={len(mensagem)} chars)..."
        )
        t0 = time.perf_counter()
        try:
            if args.backend == "ollama":
                resposta = chamar_ollama_chat(
                    args.ollama_host,
                    modelo_efetivo,
                    mensagem,
                    args.timeout,
                    args.ollama_num_predict,
                    num_ctx=args.ollama_num_ctx if args.ollama_num_ctx > 0 else None,
                )
            else:
                resposta = chamar_openai_chat_completions(
                    args.base_url,
                    api_key,
                    modelo_efetivo,
                    mensagem,
                    args.timeout,
                )
            arr = extrair_json_array(resposta)
            pred = processar_resposta_text_label_para_entidades_gold(texto, arr)
            erro_txt = ""
        except Exception as exc:
            log_stderr(f"Erro exemplo {eid}: {exc}")
            pred = []
            erros_inferencia += 1
            erro_txt = f" erro={type(exc).__name__}"

        dt = time.perf_counter() - t0
        tempos_por_exemplo_s.append(dt)
        tp, fp, fn = comparar_entidades(gold, pred)
        tp_total += tp
        fp_total += fp
        fn_total += fn
        contagens_por_segmento.append(
            {
                "id": str(eid),
                "tp": int(tp),
                "fp": int(fp),
                "fn": int(fn),
                "duracao_s": round(dt, 3),
            }
        )
        atualizar_metricas_por_rotulo(gold, pred, acumulo_rotulos)
        seg_rot: dict[str, tuple[int, int, int]] = {}
        rot_seg = {
            str(e["label"])
            for e in (*gold, *pred)
            if isinstance(e, dict) and e.get("label")
        }
        for r in rot_seg:
            g_r = [e for e in gold if isinstance(e, dict) and e.get("label") == r]
            p_r = [e for e in pred if isinstance(e, dict) and e.get("label") == r]
            seg_rot[r] = comparar_entidades(g_r, p_r)
        contagens_por_segmento_rotulo.append(seg_rot)

        n_done = idx + 1
        media = (time.perf_counter() - t_inicio_lote) / n_done
        restante = max(0, (total - n_done) * media)
        log_stderr(
            f"    ← {dt:.1f}s | média {media:.1f}s/ex | ~{restante / 60:.1f} min restantes | "
            f"tp/fp/fn deste ex.={tp}/{fp}/{fn}{erro_txt}"
        )

        if saida_f:
            saida_f.write(
                json.dumps(
                    {"id": eid, "text": texto, "entities_pred": pred, "entities_gold": gold},
                    ensure_ascii=False,
                )
                + "\n"
            )

        if args.pausa_s > 0:
            time.sleep(args.pausa_s)

    if saida_f:
        saida_f.close()

    log_stderr("Concluído. Resumo JSON abaixo (stdout).")

    prec = tp_total / (tp_total + fp_total) if (tp_total + fp_total) > 0 else 0.0
    rec = tp_total / (tp_total + fn_total) if (tp_total + fn_total) > 0 else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0

    por_rotulo, f1_macro = montar_relatorio_por_rotulo(acumulo_rotulos)

    if args.sem_bootstrap or args.bootstrap_replicas <= 0:
        bootstrap_info: dict[str, Any] = {
            "disponivel": False,
            "motivo": "desativado_por_argumento",
        }
        bootstrap_detalhado: dict[str, Any] = {"disponivel": False}
    else:
        bootstrap_info = calcular_ic_bootstrap_f1_micro_por_segmento(
            contagens_por_segmento,
            args.bootstrap_replicas,
            args.bootstrap_seed,
        )
        bootstrap_detalhado = calcular_bootstrap_detalhado_por_segmento(
            contagens_por_segmento_rotulo,
            sorted(acumulo_rotulos.keys()),
            args.bootstrap_replicas,
            args.bootstrap_seed,
        )

    tempo_total_s = time.perf_counter() - t_inicio_lote
    lat_media = (
        sum(tempos_por_exemplo_s) / len(tempos_por_exemplo_s) if tempos_por_exemplo_s else 0.0
    )
    lat_min = min(tempos_por_exemplo_s) if tempos_por_exemplo_s else 0.0
    lat_max = max(tempos_por_exemplo_s) if tempos_por_exemplo_s else 0.0
    vazao_tokens_por_s = (
        tokens_total_avaliados / tempo_total_s if tempo_total_s > 0 else 0.0
    )

    endpoint_info = (
        args.ollama_host if args.backend == "ollama" else args.base_url
    )
    try:
        prompt_relativo = str(caminho_prompt.relative_to(raiz))
    except ValueError:
        prompt_relativo = str(caminho_prompt)
    diretrizes_relativo = None
    if caminho_diretrizes is not None:
        try:
            diretrizes_relativo = str(caminho_diretrizes.relative_to(raiz))
        except ValueError:
            diretrizes_relativo = str(caminho_diretrizes)
    saida: dict[str, Any] = {
        "exemplos": len(exemplos),
        "backend": args.backend,
        "modelo": modelo_efetivo,
        "endpoint": endpoint_info,
        "prompt_template": prompt_relativo,
        "diretrizes": diretrizes_relativo,
        "ollama_num_ctx": args.ollama_num_ctx if args.ollama_num_ctx > 0 else None,
        "tp": tp_total,
        "fp": fp_total,
        "fn": fn_total,
        "precisao_micro": round(prec, 6),
        "recall_micro": round(rec, 6),
        "f1_micro": round(f1, 6),
        "f1_micro_pct": round(f1 * 100, 2),
        "f1_macro": round(f1_macro, 6),
        "f1_macro_pct": round(f1_macro * 100, 2),
        "por_rotulo": por_rotulo,
        "bootstrap_f1_micro_segmento": bootstrap_info,
        "contagens_por_segmento": contagens_por_segmento,
        "tempo_total_s": round(tempo_total_s, 3),
        "tokens_total_avaliados": tokens_total_avaliados,
        "vazao_tokens_por_s": round(vazao_tokens_por_s, 2),
        "erros_inferencia": erros_inferencia,
        "latencia_media_s_por_exemplo": round(lat_media, 3),
        "latencia_min_s_por_exemplo": round(lat_min, 3),
        "latencia_max_s_por_exemplo": round(lat_max, 3),
    }
    if bootstrap_info.get("disponivel"):
        saida["f1_micro_ic95_inferior"] = round(
            float(bootstrap_info["ic_95_inferior"]) * 100, 2
        )
        saida["f1_micro_ic95_superior"] = round(
            float(bootstrap_info["ic_95_superior"]) * 100, 2
        )
    if bootstrap_detalhado.get("disponivel"):
        saida["f1_macro_ic95_inferior"] = bootstrap_detalhado["f1_macro_ic95_inferior"]
        saida["f1_macro_ic95_superior"] = bootstrap_detalhado["f1_macro_ic95_superior"]
        saida["bootstrap_por_estrato"] = bootstrap_detalhado["por_estrato"]
        for rot, ic in bootstrap_detalhado["por_classe_ic95"].items():
            if rot in saida["por_rotulo"]:
                saida["por_rotulo"][rot]["f1_ic95"] = ic

    vram_info = capturar_vram_nvidia_smi()
    saida["vram"] = {
        "disponivel": vram_info.get("disponivel"),
        "gpu_principal": vram_info.get("gpu_principal"),
        "vram_gpu_principal_somente_mib": vram_info.get("vram_gpu_principal_somente_mib"),
        "vram_gpu_principal_somente_gib": vram_info.get("vram_gpu_principal_somente_gib"),
        "vram_ollama_total_mib": vram_info.get("vram_ollama_total_mib"),
        "vram_ollama_total_gib": vram_info.get("vram_ollama_total_gib"),
        "vram_por_gpu_mib": vram_info.get("vram_por_gpu_mib"),
        "capturado_em": vram_info.get("capturado_em"),
        "motivo": vram_info.get("motivo"),
    }

    texto_json = json.dumps(saida, ensure_ascii=False, indent=2)
    print(texto_json)
    if args.saida_relatorio is not None:
        caminho_rel = resolver_caminho_saida(args.saida_relatorio, raiz, pacote)
        caminho_rel.parent.mkdir(parents=True, exist_ok=True)
        caminho_rel.write_text(texto_json + "\n", encoding="utf-8")
        log_stderr(f"Relatório gravado em: {caminho_rel}")
        # Snapshot completo de VRAM ao lado do relatório (para a dissertação).
        caminho_vram = caminho_rel.parent / "vram_uso.json"
        snapshot = dict(vram_info)
        snapshot["modelo"] = modelo_efetivo
        snapshot["backend"] = args.backend
        caminho_vram.write_text(
            json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        log_stderr(f"VRAM gravada em: {caminho_vram}")
    if caminho_predicoes is not None:
        log_stderr(f"Predições gravadas em: {caminho_predicoes}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
