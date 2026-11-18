#!/usr/bin/env python3
"""Filtra exemplares gerados pelo mesmo template em um JSONL sintético.

Não altera o arquivo de entrada. Gera um JSONL filtrado e um relatório dos
removidos.

Estratégia:
1. Mascara spans de entidades anotadas (NOME_PESSOA, CNPJ, etc.)
2. Normaliza números/espaços
3. Compara assinatura estrutural (esqueleto) e Jaccard do texto mascarado
4. Em cada grupo quase-idêntico, mantém o mais recente / rico em entidades
5. Limita quantos exemplares compartilham a mesma abertura
6. Se ainda passar do alvo, remove os mais antigos até atingir N exemplares
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


PADRAO_NUMERO = re.compile(r"\d+[\d./:,%-]*")
PADRAO_ESPACO = re.compile(r"\s+")
PADRAO_TOKEN = re.compile(r"<[^>]+>|[a-zà-ú#]+")

STOPWORDS = {
    "a",
    "o",
    "os",
    "as",
    "de",
    "da",
    "do",
    "das",
    "dos",
    "e",
    "em",
    "no",
    "na",
    "nos",
    "nas",
    "um",
    "uma",
    "uns",
    "umas",
    "para",
    "por",
    "com",
    "sem",
    "que",
    "se",
    "ao",
    "aos",
    "à",
    "às",
    "ou",
    "mas",
    "porem",
    "porém",
    "contudo",
    "conforme",
    "segundo",
    "sob",
    "sobre",
    "entre",
    "ate",
    "até",
    "pelo",
    "pela",
    "pelos",
    "pelas",
    "num",
    "numa",
    "este",
    "esta",
    "esse",
    "essa",
    "aquele",
    "aquela",
    "foi",
    "sera",
    "será",
    "ser",
    "sao",
    "são",
    "ha",
    "há",
    "nao",
    "não",
}


@dataclass(frozen=True)
class ExemplarIndexado:
    indice: int
    registro: dict
    texto_mascarado: str
    esqueleto: str
    abertura: str
    ngramas: frozenset[str]
    total_entidades: int
    data_referencia: datetime


def normalizar_texto(texto: str) -> str:
    texto_normalizado = texto.lower()
    texto_normalizado = PADRAO_ESPACO.sub(" ", texto_normalizado).strip()
    texto_normalizado = PADRAO_NUMERO.sub("#", texto_normalizado)
    return texto_normalizado


def extrair_abertura(texto: str, tokens_abertura: int) -> str:
    texto_normalizado = normalizar_texto(texto)
    tokens = texto_normalizado.split()
    return " ".join(tokens[:tokens_abertura])


def _tornar_naive(data: datetime) -> datetime:
    if data.tzinfo is None:
        return data
    return data.replace(tzinfo=None)


def _parsear_data(valor: str) -> datetime | None:
    valor = valor.strip()
    formatos = (
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d",
        "%d/%m/%Y, %H:%M:%S",
        "%d/%m/%Y %H:%M:%S",
    )
    for formato in formatos:
        try:
            return _tornar_naive(datetime.strptime(valor, formato))
        except ValueError:
            continue
    try:
        return _tornar_naive(datetime.fromisoformat(valor.replace("Z", "")))
    except ValueError:
        return None


def extrair_data_referencia(registro: dict) -> datetime:
    rastreabilidade = registro.get("rastreabilidade") or {}
    proveniencia = rastreabilidade.get("proveniencia") or {}
    sintese = rastreabilidade.get("sintese") or registro.get("sintese") or {}
    auditoria = rastreabilidade.get("auditoria") or {}

    candidatos = [
        sintese.get("data_geracao"),
        proveniencia.get("data_rotulacao"),
        proveniencia.get("data_geracao"),
        auditoria.get("timestamp_revisao"),
    ]

    for candidato in candidatos:
        if not candidato:
            continue
        data = _parsear_data(str(candidato))
        if data is not None:
            return data

    id_registro = str(registro.get("id", ""))
    match = re.search(r"(20\d{2})(\d{2})(\d{2})", id_registro)
    if match:
        return datetime(
            int(match.group(1)),
            int(match.group(2)),
            int(match.group(3)),
        )

    match = re.match(r"^(\d{2})(\d{2})(\d{2})", id_registro)
    if match:
        return datetime(
            2000 + int(match.group(1)),
            int(match.group(2)),
            int(match.group(3)),
        )

    return datetime.min


def mascarar_entidades(registro: dict) -> str:
    texto = registro.get("text", "")
    entidades = sorted(
        registro.get("entities") or [],
        key=lambda entidade: entidade["start"],
        reverse=True,
    )
    for entidade in entidades:
        inicio = entidade["start"]
        fim = entidade["end"]
        if not (0 <= inicio < fim <= len(texto)):
            continue
        rotulo = str(entidade.get("label", "ENTIDADE")).upper()
        texto = f"{texto[:inicio]}<{rotulo}>{texto[fim:]}"
    return normalizar_texto(texto)


def gerar_esqueleto(texto_mascarado: str) -> str:
    tokens = PADRAO_TOKEN.findall(texto_mascarado)
    esqueleto: list[str] = []
    for token in tokens:
        if token.startswith("<") or token == "#" or token in STOPWORDS or len(token) <= 2:
            esqueleto.append(token)
        else:
            esqueleto.append("X")
    return " ".join(esqueleto)


def gerar_ngramas_caractere(texto: str, tamanho: int = 5) -> frozenset[str]:
    if len(texto) < tamanho:
        return frozenset([texto] if texto else [])
    return frozenset(texto[i : i + tamanho] for i in range(len(texto) - tamanho + 1))


def similaridade_jaccard(a: frozenset[str], b: frozenset[str]) -> float:
    if not a or not b:
        return 0.0
    intersecao = len(a & b)
    uniao = len(a | b)
    return intersecao / uniao if uniao else 0.0


def carregar_exemplares(
    caminho: Path,
    tokens_abertura: int,
) -> list[ExemplarIndexado]:
    exemplares: list[ExemplarIndexado] = []
    with caminho.open("r", encoding="utf-8") as arquivo:
        for indice, linha in enumerate(arquivo):
            linha = linha.strip()
            if not linha:
                continue
            registro = json.loads(linha)
            texto_mascarado = mascarar_entidades(registro)
            exemplares.append(
                ExemplarIndexado(
                    indice=indice,
                    registro=registro,
                    texto_mascarado=texto_mascarado,
                    esqueleto=gerar_esqueleto(texto_mascarado),
                    abertura=extrair_abertura(registro.get("text", ""), tokens_abertura),
                    ngramas=gerar_ngramas_caractere(texto_mascarado),
                    total_entidades=len(registro.get("entities") or []),
                    data_referencia=extrair_data_referencia(registro),
                )
            )
    return exemplares


def chaves_bloqueio(exemplar: ExemplarIndexado) -> set[tuple]:
    chaves: set[tuple] = set()
    esqueleto = exemplar.esqueleto
    chaves.add(("esqueleto", esqueleto))
    chaves.add(("esqueleto_prefixo", esqueleto[:180]))
    chaves.add(("mascara_prefixo", exemplar.texto_mascarado[:120], len(exemplar.texto_mascarado) // 50))
    return chaves


def sao_mesmo_template(
    atual: ExemplarIndexado,
    candidato: ExemplarIndexado,
    limiar_jaccard: float,
) -> float | None:
    if atual.esqueleto and atual.esqueleto == candidato.esqueleto:
        return 1.0

    if abs(len(atual.texto_mascarado) - len(candidato.texto_mascarado)) > max(
        100,
        int(0.35 * max(len(atual.texto_mascarado), len(candidato.texto_mascarado))),
    ):
        return None

    similaridade = similaridade_jaccard(atual.ngramas, candidato.ngramas)
    if similaridade >= limiar_jaccard:
        return similaridade
    return None


def pontuacao_manutencao(exemplar: ExemplarIndexado) -> tuple:
    # Preferência: mais recente, mais entidades, texto mais longo.
    return (
        exemplar.data_referencia,
        exemplar.total_entidades,
        len(exemplar.texto_mascarado),
        -exemplar.indice,
    )


def filtrar_templates(
    exemplares: list[ExemplarIndexado],
    limiar_jaccard: float,
) -> tuple[list[ExemplarIndexado], list[dict]]:
    buckets: dict[tuple, list[int]] = defaultdict(list)
    mantidos: list[ExemplarIndexado | None] = [None] * len(exemplares)
    indices_ativos: set[int] = set()
    removidos: list[dict] = []

    for exemplar in exemplares:
        candidatos: set[int] = set()
        for chave in chaves_bloqueio(exemplar):
            for indice_candidato in buckets[chave]:
                if indice_candidato in indices_ativos:
                    candidatos.add(indice_candidato)

        duplicado_de: ExemplarIndexado | None = None
        similaridade_encontrada = 0.0
        for indice_candidato in candidatos:
            candidato = mantidos[indice_candidato]
            if candidato is None:
                continue
            similaridade = sao_mesmo_template(
                exemplar, candidato, limiar_jaccard=limiar_jaccard
            )
            if similaridade is not None:
                duplicado_de = candidato
                similaridade_encontrada = similaridade
                break

        if duplicado_de is None:
            mantidos[exemplar.indice] = exemplar
            indices_ativos.add(exemplar.indice)
            for chave in chaves_bloqueio(exemplar):
                buckets[chave].append(exemplar.indice)
            continue

        if pontuacao_manutencao(exemplar) > pontuacao_manutencao(duplicado_de):
            indices_ativos.discard(duplicado_de.indice)
            mantidos[duplicado_de.indice] = None
            removidos.append(
                {
                    "id_removido": duplicado_de.registro.get("id"),
                    "id_mantido": exemplar.registro.get("id"),
                    "similaridade": round(similaridade_encontrada, 4),
                    "motivo": "mesmo_template",
                }
            )
            mantidos[exemplar.indice] = exemplar
            indices_ativos.add(exemplar.indice)
            for chave in chaves_bloqueio(exemplar):
                buckets[chave].append(exemplar.indice)
        else:
            removidos.append(
                {
                    "id_removido": exemplar.registro.get("id"),
                    "id_mantido": duplicado_de.registro.get("id"),
                    "similaridade": round(similaridade_encontrada, 4),
                    "motivo": "mesmo_template",
                }
            )

    filtrados = [item for item in mantidos if item is not None]
    filtrados.sort(key=lambda item: item.indice)
    return filtrados, removidos


def filtrar_por_abertura(
    exemplares: list[ExemplarIndexado],
    max_por_abertura: int,
) -> tuple[list[ExemplarIndexado], list[dict]]:
    if max_por_abertura <= 0:
        return exemplares, []

    grupos: dict[str, list[ExemplarIndexado]] = defaultdict(list)
    for exemplar in exemplares:
        grupos[exemplar.abertura].append(exemplar)

    mantidos: list[ExemplarIndexado] = []
    removidos: list[dict] = []

    for abertura, membros in grupos.items():
        membros_ordenados = sorted(
            membros,
            key=pontuacao_manutencao,
            reverse=True,
        )
        escolhidos = membros_ordenados[:max_por_abertura]
        rejeitados = membros_ordenados[max_por_abertura:]
        mantidos.extend(escolhidos)

        ids_mantidos = [item.registro.get("id") for item in escolhidos]
        for rejeitado in rejeitados:
            removidos.append(
                {
                    "id_removido": rejeitado.registro.get("id"),
                    "ids_mantidos_abertura": ids_mantidos,
                    "abertura": abertura,
                    "motivo": "excesso_por_abertura",
                }
            )

    mantidos.sort(key=lambda item: item.indice)
    return mantidos, removidos


def filtrar_por_alvo(
    exemplares: list[ExemplarIndexado],
    alvo: int,
) -> tuple[list[ExemplarIndexado], list[dict]]:
    if alvo <= 0 or len(exemplares) <= alvo:
        return exemplares, []

    ordenados = sorted(exemplares, key=pontuacao_manutencao, reverse=True)
    escolhidos = ordenados[:alvo]
    rejeitados = ordenados[alvo:]

    ids_corte = {item.registro.get("id") for item in escolhidos[-3:]}
    removidos = [
        {
            "id_removido": rejeitado.registro.get("id"),
            "data_referencia": rejeitado.data_referencia.isoformat(),
            "motivo": "alvo_recencia",
            "detalhe": "removido por ser mais antigo que o corte do alvo",
            "ids_referencia_corte": sorted(ids_corte),
        }
        for rejeitado in rejeitados
    ]

    escolhidos.sort(key=lambda item: item.indice)
    return escolhidos, removidos


def escrever_jsonl(caminho: Path, registros: list[dict]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("w", encoding="utf-8") as arquivo:
        for registro in registros:
            arquivo.write(json.dumps(registro, ensure_ascii=False) + "\n")


def parse_args() -> argparse.Namespace:
    diretorio = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description=(
            "Filtra exemplares do mesmo template em JSONL sintético, "
            "sem alterar o arquivo original."
        )
    )
    parser.add_argument(
        "--entrada",
        type=Path,
        default=diretorio / "dados_sinteticos.jsonl",
        help="JSONL de entrada (não é modificado)",
    )
    parser.add_argument(
        "--saida",
        type=Path,
        default=diretorio / "dados_sinteticos_filtrados.jsonl",
        help="JSONL de saída com exemplares filtrados",
    )
    parser.add_argument(
        "--relatorio-removidos",
        type=Path,
        default=diretorio / "quase_duplicados_removidos.jsonl",
        help="JSONL com metadados dos exemplares removidos",
    )
    parser.add_argument(
        "--limiar",
        type=float,
        default=0.75,
        help=(
            "Limiar Jaccard no texto com entidades mascaradas (0-1). "
            "Menor = remove mais. Padrão: 0.75"
        ),
    )
    parser.add_argument(
        "--max-por-abertura",
        type=int,
        default=3,
        help=(
            "Máximo de exemplares com a mesma abertura textual. "
            "Use 0 para desativar. Padrão: 3"
        ),
    )
    parser.add_argument(
        "--tokens-abertura",
        type=int,
        default=8,
        help="Quantidade de tokens iniciais usados como abertura. Padrão: 8",
    )
    parser.add_argument(
        "--alvo",
        type=int,
        default=5000,
        help=(
            "Quantidade final desejada de exemplares. "
            "Após dedupe, remove os mais antigos até atingir o alvo. "
            "Use 0 para não cortar por quantidade. Padrão: 5000"
        ),
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if not 0.0 < args.limiar <= 1.0:
        print("Erro: --limiar deve estar em (0, 1].", file=sys.stderr)
        return 1

    if args.max_por_abertura < 0:
        print("Erro: --max-por-abertura deve ser >= 0.", file=sys.stderr)
        return 1

    if args.tokens_abertura <= 0:
        print("Erro: --tokens-abertura deve ser > 0.", file=sys.stderr)
        return 1

    if args.alvo < 0:
        print("Erro: --alvo deve ser >= 0.", file=sys.stderr)
        return 1

    if not args.entrada.exists():
        print(f"Erro: arquivo de entrada não encontrado: {args.entrada}", file=sys.stderr)
        return 1

    if args.saida.resolve() == args.entrada.resolve():
        print("Erro: --saida não pode ser o mesmo arquivo de --entrada.", file=sys.stderr)
        return 1

    print(f"Lendo: {args.entrada}")
    exemplares = carregar_exemplares(args.entrada, tokens_abertura=args.tokens_abertura)
    print(f"Total de entrada: {len(exemplares)}")

    filtrados, removidos_template = filtrar_templates(
        exemplares, limiar_jaccard=args.limiar
    )
    filtrados, removidos_abertura = filtrar_por_abertura(
        filtrados, max_por_abertura=args.max_por_abertura
    )
    filtrados, removidos_alvo = filtrar_por_alvo(filtrados, alvo=args.alvo)
    removidos = removidos_template + removidos_abertura + removidos_alvo

    escrever_jsonl(args.saida, [item.registro for item in filtrados])
    escrever_jsonl(args.relatorio_removidos, removidos)

    meses = Counter(
        item.data_referencia.strftime("%Y-%m") for item in filtrados
    )

    print(f"Mantidos: {len(filtrados)}")
    print(f"Removidos: {len(removidos)}")
    print(f"  - mesmo template: {len(removidos_template)}")
    print(f"  - excesso por abertura: {len(removidos_abertura)}")
    print(f"  - corte por alvo/recência: {len(removidos_alvo)}")
    print(f"Limiar Jaccard (texto mascarado): {args.limiar}")
    print(f"Max por abertura: {args.max_por_abertura} ({args.tokens_abertura} tokens)")
    print(f"Alvo: {args.alvo if args.alvo > 0 else 'desativado'}")
    print(f"Distribuição mensal mantida: {dict(sorted(meses.items()))}")
    print(f"Saída: {args.saida}")
    print(f"Relatório: {args.relatorio_removidos}")
    print(f"Original preservado: {args.entrada}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
