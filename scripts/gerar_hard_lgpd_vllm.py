#!/usr/bin/env python3
"""Gera sintÃ©ticos hard+/- LGPD via Ollama (padrÃ£o) ou vLLM, a partir de sementes do treino."""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
import threading
import time
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from contextlib import nullcontext
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DIR_GERACAO = Path(__file__).resolve().parent
RAIZ_REPO = DIR_GERACAO.parents[3]
sys.path.insert(0, str(DIR_GERACAO))
sys.path.insert(0, str(RAIZ_REPO / "processa_dados" / "script"))

import cliente_ollama  # noqa: E402
import cliente_vllm  # noqa: E402
from estrategias import (  # noqa: E402
    carregar_cenarios,
    diretorio_prompts,
    montar_mensagens,
    semente_compativel_com_positivo,
    sortear_plano,
)
from metadados_exemplar import montar_rastreabilidade_sintetica  # noqa: E402
from validacao import (  # noqa: E402
    JANELA_DIVERSIDADE_PADRAO,
    MAX_REPETICAO_SPAN_PADRAO,
    PoliticaDiversidade,
    construir_politica_diversidade,
    extrair_json,
    extrair_spans_lgpd_semente,
    registrar_spans_gerados,
    validar_resposta_llm,
)

TOKENIZER_BERTIMBAU = "neuralmind/bert-large-portuguese-cased"
OLLAMA_HOST_PADRAO = "http://127.0.0.1:11434"
OLLAMA_MODELO_PADRAO = "qwen3.8:27b"
VLLM_BASE_URL_PADRAO = "http://localhost:8000/v1"
TRIAGEM_SUPLEMENTO_LGPD = "suplemento_lgpd"
PESO_SUPLEMENTO_LGPD_PADRAO = 2.0
PESO_SEMENTE_CLERO_PADRAO = 3.0
PESO_SEMENTE_TEA_PADRAO = 4.0
TIPOS_SEMENTE_REAIS = frozenset({"pje", "proad"})
_RE_SEMENTE_CLERO = re.compile(
    r"(?i)\b("
    r"pastor(?:a|es)?|bispo|bispa|padre|freira|diÃ¡cono|diaconisa|"
    r"ministro\s+religioso|obrei?r[oa]\s+voluntÃ¡ri[oa]"
    r")\b"
)
_RE_SEMENTE_TEA = re.compile(
    r"(?i)\b("
    r"TEA|autismo|autista|espectro\s+autista|"
    r"transtorno\s+do\s+espectro\s+(?:do\s+)?autista?"
    r")\b"
)


def _agora_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _proveniencia(registro: dict[str, Any]) -> dict[str, Any]:
    rast = registro.get("rastreabilidade")
    if not isinstance(rast, dict):
        return {}
    prov = rast.get("proveniencia")
    return prov if isinstance(prov, dict) else {}


def extrair_triagem(registro: dict[str, Any]) -> str | None:
    triagem = _proveniencia(registro).get("triagem")
    return triagem if isinstance(triagem, str) else None


def extrair_tipo_proveniencia(registro: dict[str, Any]) -> str | None:
    tipo = _proveniencia(registro).get("tipo")
    return tipo if isinstance(tipo, str) else None


def texto_tem_clero(texto: str) -> bool:
    return bool(_RE_SEMENTE_CLERO.search(texto or ""))


def texto_tem_tea(texto: str) -> bool:
    return bool(_RE_SEMENTE_TEA.search(texto or ""))


def carregar_indice_sementes(
    caminho: Path,
    *,
    peso_suplemento_lgpd: float = PESO_SUPLEMENTO_LGPD_PADRAO,
    peso_semente_clero: float = PESO_SEMENTE_CLERO_PADRAO,
    peso_semente_tea: float = PESO_SEMENTE_TEA_PADRAO,
) -> tuple[list[int], list[float], int, int, int, dict[str, int]]:
    """Indexa offsets de sementes reais (pje/proad); exclui sintÃ©ticos."""
    if peso_suplemento_lgpd < 1.0:
        raise ValueError("--peso-suplemento-lgpd deve ser >= 1.0")
    if peso_semente_clero < 1.0:
        raise ValueError("--peso-semente-clero deve ser >= 1.0")
    if peso_semente_tea < 1.0:
        raise ValueError("--peso-semente-tea deve ser >= 1.0")
    offsets: list[int] = []
    pesos: list[float] = []
    n_suplemento = 0
    n_clero = 0
    n_tea = 0
    contagem_tipos: dict[str, int] = {}
    pos = 0
    with caminho.open("rb") as arq:
        while True:
            linha = arq.readline()
            if not linha:
                break
            if linha.strip():
                registro = json.loads(linha.decode("utf-8"))
                tipo = extrair_tipo_proveniencia(registro) or "desconhecido"
                contagem_tipos[tipo] = contagem_tipos.get(tipo, 0) + 1
                if tipo in TIPOS_SEMENTE_REAIS:
                    offsets.append(pos)
                    peso = 1.0
                    texto = str(registro.get("text") or "")
                    if extrair_triagem(registro) == TRIAGEM_SUPLEMENTO_LGPD:
                        peso *= float(peso_suplemento_lgpd)
                        n_suplemento += 1
                    if texto_tem_clero(texto):
                        peso *= float(peso_semente_clero)
                        n_clero += 1
                    if texto_tem_tea(texto):
                        peso *= float(peso_semente_tea)
                        n_tea += 1
                    pesos.append(peso)
            pos = arq.tell()
    if not offsets:
        raise ValueError(
            f"Nenhuma semente real (pje/proad) em {caminho}; "
            f"tipos vistos: {contagem_tipos}"
        )
    return offsets, pesos, n_suplemento, n_clero, n_tea, contagem_tipos


def sortear_offset_semente(
    offsets: list[int],
    pesos: list[float],
    rng: random.Random,
) -> int:
    return rng.choices(offsets, weights=pesos, k=1)[0]


def ler_semente_por_offset(caminho: Path, offset: int) -> dict[str, Any]:
    with caminho.open("rb") as arq:
        arq.seek(offset)
        linha = arq.readline()
    registro = json.loads(linha.decode("utf-8"))
    if not isinstance(registro, dict) or not registro.get("text"):
        raise ValueError(f"Semente invÃ¡lida no offset {offset}")
    return registro


def sortear_semente_e_plano(
    caminho: Path,
    offsets: list[int],
    pesos: list[float],
    cenarios: list[dict[str, Any]],
    rng: random.Random,
    *,
    max_tentativas_pareamento: int = 12,
) -> tuple[dict[str, Any], Any, list[str]]:
    """Sorteia semente e plano; evita hard+ em despacho de pagamento sem sujeito."""
    semente: dict[str, Any] | None = None
    plano = None
    for _ in range(max_tentativas_pareamento):
        semente = ler_semente_por_offset(caminho, sortear_offset_semente(offsets, pesos, rng))
        plano = sortear_plano(cenarios, rng, texto_semente=str(semente["text"]))
        if plano.polaridade != "positivo":
            break
        if semente_compativel_com_positivo(str(semente["text"])):
            break
    assert semente is not None and plano is not None
    return semente, plano, extrair_spans_lgpd_semente(semente)


def carregar_tokenizer():
    from transformers import AutoTokenizer

    return AutoTokenizer.from_pretrained(TOKENIZER_BERTIMBAU)


def montar_id(seq: int) -> str:
    ts = datetime.now().strftime("%Y%m%d%H%M%S%f")
    return f"hard_lgpd_{ts}_{seq:05d}"


def contar_linhas_jsonl(caminho: Path) -> int:
    if not caminho.is_file():
        return 0
    total = 0
    with caminho.open("r", encoding="utf-8") as arq:
        for linha in arq:
            if linha.strip():
                total += 1
    return total


def montar_registro_saida(
    *,
    seq: int,
    texto: str,
    entities: list[dict[str, Any]],
    num_tokens: int,
    modelo: str,
    versao_prompt: str,
    data_geracao: str,
) -> dict[str, Any]:
    rastreabilidade = montar_rastreabilidade_sintetica(
        "lgpd",
        nome_modelo=modelo,
        versao_prompt=versao_prompt,
        data_geracao=data_geracao,
        data_rotulacao=data_geracao,
    )
    return {
        "id": montar_id(seq),
        "text": texto,
        "entities": entities,
        "num_tokens": num_tokens,
        "rastreabilidade": rastreabilidade,
        "acesso": "publico",
    }


def chamar_llm(
    *,
    backend: str,
    host_ou_base: str,
    api_key: str,
    modelo: str | None,
    mensagens: list[dict[str, str]],
    temperatura: float,
    max_tokens_resposta: int,
    timeout_s: int,
) -> str:
    if backend == "ollama":
        if not modelo:
            raise ValueError("backend ollama exige --modelo")
        return cliente_ollama.chat(
            host_ou_base,
            modelo,
            mensagens,
            temperatura=temperatura,
            num_predict=max_tokens_resposta,
            timeout_s=timeout_s,
        )
    return cliente_vllm.chat_completions(
        host_ou_base,
        api_key,
        modelo,
        mensagens,
        temperatura=temperatura,
        max_tokens=max_tokens_resposta,
        timeout_s=timeout_s,
    )


def gerar_um(
    *,
    semente: dict[str, Any],
    plano,
    pasta_prompts: Path,
    backend: str,
    host_ou_base: str,
    api_key: str,
    modelo: str | None,
    temperatura: float,
    max_tokens_doc: int,
    max_tokens_resposta: int,
    timeout_s: int,
    tokenizer: Any,
    tentativas: int,
    spans_semente: list[str],
    politica: PoliticaDiversidade,
    politica_lock: threading.Lock | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    mensagens = montar_mensagens(
        pasta_prompts,
        texto_semente=str(semente["text"]),
        plano=plano,
        max_tokens_doc=max_tokens_doc,
        spans_lgpd_semente=spans_semente,
    )
    ultimo_erro = ""
    lock = politica_lock if politica_lock is not None else nullcontext()
    for tentativa in range(1, tentativas + 1):
        conteudo = chamar_llm(
            backend=backend,
            host_ou_base=host_ou_base,
            api_key=api_key,
            modelo=modelo,
            mensagens=mensagens,
            temperatura=temperatura,
            max_tokens_resposta=max_tokens_resposta,
            timeout_s=timeout_s,
        )
        with lock:
            try:
                payload = extrair_json(conteudo)
                texto, entities, meta = validar_resposta_llm(
                    payload,
                    texto_semente=str(semente["text"]),
                    tokenizer=tokenizer,
                    max_tokens_doc=max_tokens_doc,
                    spans_semente=spans_semente,
                    politica=politica,
                    polaridade=plano.polaridade,
                    cenario_id=str(plano.cenario.get("id") or ""),
                )
                registrar_spans_gerados(texto, entities, politica)
                detalhe = {
                    "id_semente": semente.get("id"),
                    "estrategia": plano.estrategia,
                    "polaridade": plano.polaridade,
                    "modo_meta_valor": plano.modo_meta_valor,
                    "cenario_id": plano.cenario.get("id"),
                    "eixos_lgpd": plano.eixos_lgpd,
                    "tentativa": tentativa,
                    "meta_llm": meta,
                }
                return (
                    {
                        "text": texto,
                        "entities": entities,
                        "num_tokens": meta["num_tokens"],
                    },
                    detalhe,
                )
            except Exception as exc:  # noqa: BLE001 â€” retry controlado
                ultimo_erro = str(exc)
        mensagens = list(mensagens) + [
            {
                "role": "user",
                "content": (
                    "A resposta anterior falhou na validaÃ§Ã£o: "
                    f"{ultimo_erro}. Gere novamente o JSON. "
                    f"Polaridade do plano = {plano.polaridade}: "
                    "se positivo, entities â‰¥ 1 (acrescente oraÃ§Ã£o com sujeito se preciso); "
                    "se negativo puro, entities [] (salvo reavaliacao marcar=true). "
                    "NÃƒO copie a semente intacta; mude 1â€“3 oraÃ§Ãµes; reavalie rÃ³tulos "
                    "prÃ©vios em reavaliacao_semente; nÃ£o reutilize cÃ³digos/frases dos "
                    "few-shots; entities com label+text, SPAN MÃNIMO."
                ),
            }
        ]
    raise RuntimeError(f"falha apÃ³s {tentativas} tentativas: {ultimo_erro}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Gerador hard+/- LGPD via Ollama (padrÃ£o: qwen3.8:27b) ou vLLM."
    )
    parser.add_argument(
        "--backend",
        choices=("ollama", "vllm"),
        default=os.environ.get("HARD_LGPD_BACKEND", "vllm"),
        help="Backend LLM (padrÃ£o: vllm).",
    )
    parser.add_argument(
        "--entrada",
        type=Path,
        default=RAIZ_REPO / "dataset" / "referencia.jsonl",
        help="JSONL de sementes (padrÃ£o: dataset/referencia.jsonl).",
    )
    parser.add_argument(
        "--saida",
        type=Path,
        default=RAIZ_REPO
        / "dataset"
        / "dados_sinteticos"
        / "novos_dados"
        / "hard_lgpd_piloto.jsonl",
        help=(
            "JSONL de saÃ­da em novos_dados/ (sempre em append; "
            "nÃ£o sobrescreve exemplares jÃ¡ gravados)."
        ),
    )
    parser.add_argument(
        "--log-auxiliar",
        type=Path,
        default=None,
        help="JSONL auxiliar com estratÃ©gia/semente (padrÃ£o: <saida>.log.jsonl).",
    )
    parser.add_argument(
        "--ollama-host",
        default=os.environ.get("OLLAMA_HOST", OLLAMA_HOST_PADRAO),
        help="Host do Ollama (padrÃ£o: http://127.0.0.1:11434).",
    )
    parser.add_argument(
        "--base-url",
        default=os.environ.get("VLLM_BASE_URL", VLLM_BASE_URL_PADRAO),
        help="URL base do vLLM (sÃ³ com --backend vllm).",
    )
    parser.add_argument(
        "--modelo",
        default=os.environ.get("OLLAMA_MODEL") or os.environ.get("VLLM_MODEL") or "",
        help=(
            "Id do modelo. Ollama: padrÃ£o qwen3.8:27b. "
            "vLLM: sÃ³ metadados â€” a API nunca recebe o campo model."
        ),
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("VLLM_API_KEY", os.environ.get("OPENAI_API_KEY", "")),
        help="API key se o gateway vLLM exigir (VLLM_API_KEY).",
    )
    parser.add_argument("--quantidade", type=int, default=3, help="Quantidade a gerar.")
    parser.add_argument(
        "--workers",
        type=int,
        default=int(os.environ.get("HARD_LGPD_WORKERS", "4")),
        help=(
            "Chamadas LLM em paralelo (padrÃ£o: 4). A validaÃ§Ã£o/diversidade "
            "continua serializada por lock; o vLLM agrupa as requisiÃ§Ãµes."
        ),
    )
    parser.add_argument("--max-tokens-doc", type=int, default=512)
    parser.add_argument("--max-tokens-resposta", type=int, default=2048)
    parser.add_argument("--temperatura", type=float, default=0.8)
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--tentativas", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--peso-suplemento-lgpd",
        type=float,
        default=PESO_SUPLEMENTO_LGPD_PADRAO,
        help=(
            "Peso relativo das sementes com triagem=suplemento_lgpd na amostragem "
            f"(padrÃ£o: {PESO_SUPLEMENTO_LGPD_PADRAO}; 1.0 = uniforme)."
        ),
    )
    parser.add_argument(
        "--peso-semente-clero",
        type=float,
        default=PESO_SEMENTE_CLERO_PADRAO,
        help=(
            "Peso extra para sementes cujo texto menciona pastor/bispo/padre/freira "
            f"(padrÃ£o: {PESO_SEMENTE_CLERO_PADRAO}; 1.0 = sem boost)."
        ),
    )
    parser.add_argument(
        "--peso-semente-tea",
        type=float,
        default=PESO_SEMENTE_TEA_PADRAO,
        help=(
            "Peso extra para sementes com TEA/autismo/autista no texto "
            f"(padrÃ£o: {PESO_SEMENTE_TEA_PADRAO}; 1.0 = sem boost)."
        ),
    )
    parser.add_argument(
        "--versao-prompt",
        default="v12",
        help=(
            "Pasta em prompts/ (padrÃ£o: v12 â€” polaridade obrigatÃ³ria, prompt enxuto e "
            "bloco fixo no inÃ­cio; bump a cada mudanÃ§a de prompt)."
        ),
    )
    parser.add_argument(
        "--max-repeticao-span",
        type=int,
        default=MAX_REPETICAO_SPAN_PADRAO,
        help="MÃ¡ximo de vezes que o mesmo span pode aparecer na janela recente.",
    )
    parser.add_argument(
        "--janela-diversidade",
        type=int,
        default=JANELA_DIVERSIDADE_PADRAO,
        help="Quantidade de exemplares recentes da saÃ­da considerados na diversidade.",
    )
    parser.add_argument(
        "--listar-modelos",
        action="store_true",
        help="Lista modelos no backend escolhido e encerra.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Sorteia planos/sementes sem chamar a LLM.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    host_ou_base = args.ollama_host if args.backend == "ollama" else args.base_url

    if args.listar_modelos:
        try:
            if args.backend == "ollama":
                modelos = cliente_ollama.listar_modelos(host_ou_base, timeout_s=args.timeout)
            else:
                modelos = cliente_vllm.listar_modelos(
                    host_ou_base, args.api_key, timeout_s=args.timeout
                )
        except Exception as exc:  # noqa: BLE001
            print(f"Erro ao listar modelos: {exc}", file=sys.stderr)
            return 1
        if not modelos:
            print("Nenhum modelo retornado.")
            return 1
        for mid in modelos:
            print(mid)
        return 0

    if args.quantidade < 1:
        print("--quantidade deve ser >= 1", file=sys.stderr)
        return 1
    if args.workers < 1:
        print("--workers deve ser >= 1", file=sys.stderr)
        return 1

    pasta_prompts = diretorio_prompts(DIR_GERACAO, args.versao_prompt)
    cenarios = carregar_cenarios(pasta_prompts)
    rng = random.Random(args.seed)

    if not args.entrada.is_file():
        print(f"Entrada nÃ£o encontrada: {args.entrada}", file=sys.stderr)
        return 1

    try:
        offsets, pesos, n_suplemento, n_clero, n_tea, contagem_tipos = (
            carregar_indice_sementes(
                args.entrada,
                peso_suplemento_lgpd=args.peso_suplemento_lgpd,
                peso_semente_clero=args.peso_semente_clero,
                peso_semente_tea=args.peso_semente_tea,
            )
        )
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    n_arquivo = sum(contagem_tipos.values())
    n_excluidos = n_arquivo - len(offsets)
    n_pje = contagem_tipos.get("pje", 0)
    n_proad = contagem_tipos.get("proad", 0)
    n_sintetico = contagem_tipos.get("sintetico", 0)
    frac_base = 100.0 * n_suplemento / len(offsets)
    massa_sup = n_suplemento * float(args.peso_suplemento_lgpd)
    massa_total = (len(offsets) - n_suplemento) + massa_sup
    frac_efetiva = 100.0 * massa_sup / massa_total if massa_total else 0.0
    frac_clero = 100.0 * n_clero / len(offsets) if offsets else 0.0
    frac_tea = 100.0 * n_tea / len(offsets) if offsets else 0.0
    print(
        f"Sementes indexadas: {len(offsets)} reais (pje={n_pje}, proad={n_proad}) "
        f"em {args.entrada}; excluÃ­dos={n_excluidos} "
        f"(sintetico={n_sintetico})"
    )
    print(
        f"Boost suplemento_lgpd={n_suplemento} ({frac_base:.1f}% do pool real; "
        f"peso={args.peso_suplemento_lgpd:g} â†’ ~{frac_efetiva:.1f}% dos sorteios)"
    )
    print(
        f"Boost clero (pastor/bispo/padre/â€¦): {n_clero} sementes "
        f"({frac_clero:.1f}% do pool; pesoÃ—={args.peso_semente_clero:g})"
    )
    print(
        f"Boost TEA/autismo: {n_tea} sementes "
        f"({frac_tea:.1f}% do pool; pesoÃ—={args.peso_semente_tea:g})"
    )

    if args.dry_run:
        for i in range(args.quantidade):
            semente, plano, spans_semente = sortear_semente_e_plano(
                args.entrada, offsets, pesos, cenarios, rng
            )
            print(
                json.dumps(
                    {
                        "seq": i + 1,
                        "id_semente": semente.get("id"),
                        "triagem_semente": extrair_triagem(semente),
                        "estrategia": plano.estrategia,
                        "polaridade": plano.polaridade,
                        "modo": plano.modo_meta_valor,
                        "cenario": plano.cenario.get("id"),
                        "eixos": plano.eixos_lgpd,
                        "spans_lgpd_semente": spans_semente,
                        "trecho_semente": str(semente["text"])[:160],
                    },
                    ensure_ascii=False,
                )
            )
        return 0

    if args.backend == "ollama":
        modelo_request = args.modelo.strip() or OLLAMA_MODELO_PADRAO
        nome_modelo_meta = modelo_request
        print(f"Backend=ollama host={host_ou_base} modelo={modelo_request}")
    else:
        # vLLM deste ambiente rejeita/ignora mal o campo model na requisiÃ§Ã£o:
        # nunca enviar. --modelo / VLLM_MODEL sÃ³ entram na rastreabilidade.
        modelo_request = None
        nome_modelo_meta = args.modelo.strip()
        if not nome_modelo_meta:
            try:
                disponiveis = cliente_vllm.listar_modelos(
                    host_ou_base, args.api_key, timeout_s=min(30, args.timeout)
                )
                if disponiveis:
                    nome_modelo_meta = disponiveis[0]
                else:
                    nome_modelo_meta = "vllm"
            except Exception as exc:  # noqa: BLE001
                print(f"Aviso: nÃ£o foi possÃ­vel listar modelos ({exc}); metadados=vllm")
                nome_modelo_meta = "vllm"
        if args.modelo.strip():
            print(
                f"Aviso: --modelo ignorado no corpo da API vLLM (sÃ³ metadados={nome_modelo_meta})"
            )
        print(
            f"Backend=vllm base={host_ou_base} "
            f"modelo_request=(omitido) metadados={nome_modelo_meta}"
        )

    print(f"Carregando tokenizer {TOKENIZER_BERTIMBAU} â€¦")
    tokenizer = carregar_tokenizer()

    args.saida.parent.mkdir(parents=True, exist_ok=True)
    log_path = args.log_auxiliar or Path(str(args.saida) + ".log.jsonl")
    ja_existentes = contar_linhas_jsonl(args.saida)
    print(f"SaÃ­da em append: {args.saida} (jÃ¡ havia {ja_existentes} exemplar(es))")

    politica = construir_politica_diversidade(
        pasta_prompts,
        args.saida,
        janela=args.janela_diversidade,
        max_repeticao_span=args.max_repeticao_span,
    )
    workers = args.workers
    politica_lock = threading.Lock()
    print(
        f"Diversidade: {len(politica.codigos_exemplo)} cÃ³digos de exemplo bloqueados, "
        f"{len(politica.shingles_exemplos)} trechos de exemplo, "
        f"{sum(politica.contagem_spans.values())} spans na janela de {args.janela_diversidade}"
    )
    print(f"Workers paralelos: {workers}")

    gerados = 0
    falhas = 0
    submetidos = 0
    t0 = time.time()
    limiar_falhas = max(5, args.quantidade)

    with (
        args.saida.open("a", encoding="utf-8") as fout,
        log_path.open("a", encoding="utf-8") as flog,
        ThreadPoolExecutor(max_workers=workers) as executor,
    ):
        pendentes: dict[Future, dict[str, Any]] = {}

        def submeter_trabalho() -> None:
            nonlocal submetidos
            semente, plano, spans_semente = sortear_semente_e_plano(
                args.entrada, offsets, pesos, cenarios, rng
            )
            submetidos += 1
            triagem_semente = extrair_triagem(semente) or "-"
            print(
                f"[submit {submetidos}] (ok {gerados}/{args.quantidade}, "
                f"em voo {len(pendentes) + 1}/{workers}) "
                f"estratÃ©gia={plano.estrategia} "
                f"pol={plano.polaridade} modo={plano.modo_meta_valor} "
                f"cenÃ¡rio={plano.cenario.get('id')} "
                f"triagem={triagem_semente} semente={semente.get('id')}"
            )
            futuro = executor.submit(
                gerar_um,
                semente=semente,
                plano=plano,
                pasta_prompts=pasta_prompts,
                backend=args.backend,
                host_ou_base=host_ou_base,
                api_key=args.api_key,
                modelo=modelo_request,
                temperatura=args.temperatura,
                max_tokens_doc=args.max_tokens_doc,
                max_tokens_resposta=args.max_tokens_resposta,
                timeout_s=args.timeout,
                tokenizer=tokenizer,
                tentativas=args.tentativas,
                spans_semente=spans_semente,
                politica=politica,
                politica_lock=politica_lock,
            )
            pendentes[futuro] = {
                "semente": semente,
                "plano": plano,
            }

        while gerados < args.quantidade and falhas < limiar_falhas:
            while (
                len(pendentes) < workers
                and gerados + len(pendentes) < args.quantidade
                and falhas < limiar_falhas
            ):
                submeter_trabalho()

            if not pendentes:
                break

            concluidos, _ = wait(set(pendentes), return_when=FIRST_COMPLETED)
            for futuro in concluidos:
                meta_job = pendentes.pop(futuro)
                semente = meta_job["semente"]
                plano = meta_job["plano"]
                try:
                    parcial, detalhe = futuro.result()
                except Exception as exc:  # noqa: BLE001
                    falhas += 1
                    print(f"  falha: {exc}", file=sys.stderr)
                    flog.write(
                        json.dumps(
                            {
                                "ok": False,
                                "erro": str(exc),
                                "id_semente": semente.get("id"),
                                "plano": {
                                    "estrategia": plano.estrategia,
                                    "polaridade": plano.polaridade,
                                    "cenario": plano.cenario.get("id"),
                                },
                            },
                            ensure_ascii=False,
                        )
                        + "\n"
                    )
                    flog.flush()
                    if falhas >= limiar_falhas:
                        print("Muitas falhas; abortando novos submits.", file=sys.stderr)
                    continue

                seq = ja_existentes + gerados + 1
                data_geracao = _agora_iso()
                registro = montar_registro_saida(
                    seq=seq,
                    texto=parcial["text"],
                    entities=parcial["entities"],
                    num_tokens=parcial["num_tokens"],
                    modelo=nome_modelo_meta,
                    versao_prompt=args.versao_prompt,
                    data_geracao=data_geracao,
                )
                fout.write(json.dumps(registro, ensure_ascii=False) + "\n")
                fout.flush()
                flog.write(
                    json.dumps(
                        {"ok": True, "id": registro["id"], **detalhe},
                        ensure_ascii=False,
                    )
                    + "\n"
                )
                flog.flush()
                gerados += 1
                falhas = 0
                print(
                    f"  ok [{gerados}/{args.quantidade}] id={registro['id']} "
                    f"tokens={registro['num_tokens']} "
                    f"entities={len(registro['entities'])}"
                )

        # Cancela o que ainda estiver em voo se abortamos por falhas.
        for futuro in list(pendentes):
            futuro.cancel()
            pendentes.pop(futuro, None)

    elapsed = time.time() - t0
    total_arquivo = ja_existentes + gerados
    print(
        f"ConcluÃ­do: +{gerados}/{args.quantidade} em {elapsed:.1f}s â†’ {args.saida} "
        f"(total no arquivo: {total_arquivo}; workers={workers})"
    )
    print(f"Log auxiliar (append): {log_path}")
    return 0 if gerados > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
