"""Parse e validação da resposta da LLM (spans por texto, labels LGPD, tokens BERTimbau)."""

from __future__ import annotations

import json
import re
from collections import Counter, deque
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

from estrategias import ROTULOS_LGPD

TAMANHO_SHINGLE_EXEMPLOS = 5
JANELA_DIVERSIDADE_PADRAO = 300
MAX_REPETICAO_SPAN_PADRAO = 3
TAMANHO_MIN_SPAN_SEMENTE = 3
MAX_SPANS_SEMENTE_NO_PROMPT = 12

_RE_CODIGO_CID = re.compile(r"\b[A-Z]\d{2}(?:\.\d{1,2})?\b")
_RE_PALAVRA = re.compile(r"\w+", re.UNICODE)

# Sufixos/adjetivos que não devem entrar no span mínimo LGPD.
_RE_SPAN_COM_RUÍDO = re.compile(
    r"(?i)\b("
    r"espertinh[ao]|pregui[cç]os[ao]|fedorent[ao]|problem[aá]tic[ao]|"
    r"incompetente|vagabund[ao]|ignorante|"
    r"do\s+almoxarifado|do\s+setor|da\s+equipe|da\s+unidade"
    r")\s*$"
)


def extrair_json(texto: str) -> dict[str, Any]:
    bruto = texto.strip()
    if bruto.startswith("```"):
        bruto = re.sub(r"^```(?:json)?\s*", "", bruto)
        bruto = re.sub(r"\s*```$", "", bruto)
    try:
        obj = json.loads(bruto)
        if isinstance(obj, dict):
            return obj
    except json.JSONDecodeError:
        pass
    inicio = bruto.find("{")
    fim = bruto.rfind("}")
    if inicio < 0 or fim <= inicio:
        raise ValueError("Resposta sem JSON objeto")
    obj = json.loads(bruto[inicio : fim + 1])
    if not isinstance(obj, dict):
        raise ValueError("JSON raiz não é objeto")
    return obj


def _intervalo_identico(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return a[0] == b[0] and a[1] == b[1]


def _localizar_span(
    texto: str,
    trecho: str,
    *,
    ocupados: list[tuple[int, int]],
) -> tuple[int, int]:
    """Encontra ocorrência de trecho que não coincida exatamente com intervalo já usado."""
    if not trecho:
        raise ValueError("span text vazio")
    inicio_busca = 0
    while True:
        pos = texto.find(trecho, inicio_busca)
        if pos < 0:
            break
        fim = pos + len(trecho)
        conflito_exato = any(_intervalo_identico((pos, fim), o) for o in ocupados)
        if not conflito_exato:
            return pos, fim
        inicio_busca = pos + 1
    raise ValueError(f"trecho não encontrado no text: {trecho!r}")


def resolver_entities(texto: str, entities: Any) -> list[dict[str, Any]]:
    """Aceita entities com 'text' (preferencial) ou start/end (legado)."""
    if entities is None:
        entities = []
    if not isinstance(entities, list):
        raise ValueError("entities deve ser lista")

    normalizadas: list[dict[str, Any]] = []
    vistos: list[tuple[int, int, str]] = []
    ocupados: list[tuple[int, int]] = []

    for item in entities:
        if not isinstance(item, dict):
            raise ValueError("entity inválida (não-dict)")
        label = item.get("label")
        if label not in ROTULOS_LGPD:
            raise ValueError(f"label fora dos 4 LGPD: {label!r}")

        trecho = item.get("text")
        if isinstance(trecho, str) and trecho:
            start, end = _localizar_span(texto, trecho, ocupados=ocupados)
            if texto[start:end] != trecho:
                raise ValueError("inconsistência ao localizar span")
        else:
            try:
                start = int(item["start"])
                end = int(item["end"])
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"entity sem text nem start/end válidos: {item}") from exc
            if start < 0 or end > len(texto) or start >= end:
                raise ValueError(f"offsets fora do texto: {start}:{end} (len={len(texto)})")
            if not texto[start:end].strip():
                raise ValueError(f"span vazio/whitespace em {start}:{end}")

        for s0, e0, lab0 in vistos:
            if _intervalo_identico((start, end), (s0, e0)) and lab0 != label:
                raise ValueError(
                    f"duas labels no mesmo intervalo [{start},{end}): {lab0} e {label}"
                )
        span_txt = texto[start:end]
        if _RE_SPAN_COM_RUÍDO.search(span_txt.strip()):
            raise ValueError(f"span não mínimo (xingamento/cargo/setor no final): {span_txt!r}")

        vistos.append((start, end, str(label)))
        ocupados.append((start, end))
        normalizadas.append({"label": str(label), "start": start, "end": end})

    normalizadas.sort(key=lambda e: (e["start"], e["end"], e["label"]))
    return normalizadas


def _normalizar_para_copia(texto: str) -> str:
    return re.sub(r"\s+", " ", texto.strip().lower())


def similaridade_texto(a: str, b: str) -> float:
    return SequenceMatcher(None, _normalizar_para_copia(a), _normalizar_para_copia(b)).ratio()


def contar_tokens_bertimbau(texto: str, tokenizer: Any) -> int:
    ids = tokenizer.encode(texto, add_special_tokens=True)
    return len(ids)


@dataclass
class PoliticaDiversidade:
    """Barreiras contra vazamento lexical dos exemplos do prompt e monocultura de spans."""

    codigos_exemplo: frozenset[str] = frozenset()
    shingles_exemplos: frozenset[tuple[str, ...]] = frozenset()
    contagem_spans: Counter = field(default_factory=Counter)
    max_repeticao_span: int = MAX_REPETICAO_SPAN_PADRAO


def _normalizar_span(texto: str) -> str:
    return re.sub(r"\s+", " ", texto.strip().lower())


def _palavras_normalizadas(texto: str) -> list[str]:
    return [p.lower() for p in _RE_PALAVRA.findall(texto)]


def _shingles(texto: str, tamanho: int = TAMANHO_SHINGLE_EXEMPLOS) -> set[tuple[str, ...]]:
    palavras = _palavras_normalizadas(texto)
    return {tuple(palavras[i : i + tamanho]) for i in range(len(palavras) - tamanho + 1)}


def _textos_few_shots(few_shots: str) -> list[str]:
    textos: list[str] = []
    for linha in few_shots.splitlines():
        linha = linha.strip()
        if not linha.startswith("{"):
            continue
        try:
            obj = json.loads(linha)
        except json.JSONDecodeError:
            continue
        texto = obj.get("text")
        if isinstance(texto, str):
            textos.append(texto)
    return textos


def _ler_spans_recentes(caminho: Path, janela: int) -> Counter:
    contagem: Counter = Counter()
    if not caminho.is_file():
        return contagem
    ultimas: deque[str] = deque(maxlen=janela)
    with caminho.open("r", encoding="utf-8") as arq:
        for linha in arq:
            if linha.strip():
                ultimas.append(linha)
    for linha in ultimas:
        try:
            registro = json.loads(linha)
        except json.JSONDecodeError:
            continue
        texto = registro.get("text") or ""
        for ent in registro.get("entities") or []:
            if "start" in ent and "end" in ent:
                contagem[_normalizar_span(texto[ent["start"] : ent["end"]])] += 1
    return contagem


def construir_politica_diversidade(
    pasta_prompts: Path,
    caminho_saida: Path,
    *,
    janela: int = JANELA_DIVERSIDADE_PADRAO,
    max_repeticao_span: int = MAX_REPETICAO_SPAN_PADRAO,
) -> PoliticaDiversidade:
    """Extrai códigos e trechos dos arquivos de prompt e conta spans já gravados."""
    few_shots_path = pasta_prompts / "few_shots.txt"
    few_shots = few_shots_path.read_text(encoding="utf-8") if few_shots_path.is_file() else ""
    corpus_codigos = few_shots
    for nome in ("system.txt", "regras_lgpd.txt"):
        arq = pasta_prompts / nome
        if arq.is_file():
            corpus_codigos += "\n" + arq.read_text(encoding="utf-8")

    shingles: set[tuple[str, ...]] = set()
    for texto in _textos_few_shots(few_shots):
        shingles |= _shingles(texto)

    return PoliticaDiversidade(
        codigos_exemplo=frozenset(_RE_CODIGO_CID.findall(corpus_codigos)),
        shingles_exemplos=frozenset(shingles),
        contagem_spans=_ler_spans_recentes(caminho_saida, janela),
        max_repeticao_span=max_repeticao_span,
    )


def _spans_como_texto(texto: str, entities: list[dict[str, Any]]) -> list[str]:
    return [texto[e["start"] : e["end"]] for e in entities]


def validar_nao_copia_de_exemplos(
    texto: str,
    entities: list[dict[str, Any]],
    texto_semente: str,
    politica: PoliticaDiversidade,
) -> None:
    for span in _spans_como_texto(texto, entities):
        for codigo in _RE_CODIGO_CID.findall(span):
            if codigo in politica.codigos_exemplo and codigo not in texto_semente:
                raise ValueError(f"código {codigo!r} copiado dos exemplos do prompt; invente outro")
    novos = _shingles(texto) - _shingles(texto_semente)
    copiados = novos & politica.shingles_exemplos
    if copiados:
        trecho = " ".join(sorted(copiados)[0])
        raise ValueError(
            f"trecho copiado dos exemplos do prompt ({trecho!r}); reescreva com outra formulação"
        )


_RE_GENERO_ANTES_DO_SPAN = re.compile(r"(?i)\b(homem|mulher)\s+$")


def validar_sem_aposto_de_genero(
    texto: str,
    entities: list[dict[str, Any]],
    texto_semente: str,
) -> None:
    """Barra a fórmula artificial `homem/mulher + cor` acrescentada só para ilustrar o span."""
    for ent in entities:
        if ent.get("label") != "ORIGEM_RACIAL_ETNICA":
            continue
        antes = texto[max(0, ent["start"] - 12) : ent["start"]]
        if not _RE_GENERO_ANTES_DO_SPAN.search(antes):
            continue
        formula = f"{antes.strip().split()[-1]} {texto[ent['start'] : ent['end']]}"
        if formula.lower() not in texto_semente.lower():
            raise ValueError(
                f"fórmula artificial {formula!r}; descreva a cor sem apor homem/mulher ao atributo"
            )


def validar_repeticao_de_spans(
    texto: str,
    entities: list[dict[str, Any]],
    politica: PoliticaDiversidade,
) -> None:
    for span in _spans_como_texto(texto, entities):
        chave = _normalizar_span(span)
        if politica.contagem_spans[chave] >= politica.max_repeticao_span:
            raise ValueError(
                f"span {span!r} já aparece {politica.contagem_spans[chave]}x nos exemplares "
                "recentes; use outro valor do mesmo eixo"
            )


def registrar_spans_gerados(
    texto: str, entities: list[dict[str, Any]], politica: PoliticaDiversidade
) -> None:
    for span in _spans_como_texto(texto, entities):
        politica.contagem_spans[_normalizar_span(span)] += 1


def extrair_spans_lgpd_semente(semente: dict[str, Any]) -> list[str]:
    """Rótulos LGPD prévios da semente, sem duplicatas, para o modelo reavaliar."""
    texto = str(semente.get("text") or "")
    spans: list[str] = []
    for ent in semente.get("entities") or []:
        if ent.get("label") not in ROTULOS_LGPD:
            continue
        span = re.sub(r"\s+", " ", texto[ent["start"] : ent["end"]]).strip()
        if len(span) >= TAMANHO_MIN_SPAN_SEMENTE and span not in spans:
            spans.append(span)
    return spans[:MAX_SPANS_SEMENTE_NO_PROMPT]


def _span_cobre(texto_a: str, texto_b: str) -> bool:
    a = re.sub(r"\s+", " ", texto_a).lower().strip()
    b = re.sub(r"\s+", " ", texto_b).lower().strip()
    return bool(a) and bool(b) and (a in b or b in a)


def validar_reavaliacao_semente(
    texto: str,
    entities: list[dict[str, Any]],
    spans_semente: list[str],
    reavaliacao: Any,
) -> list[dict[str, Any]]:
    """Exige decisão explícita para cada rótulo prévio que permanece no texto.

    A decisão de marcar ou não é do modelo; só se verifica que ela existe e que
    é coerente com as entities devolvidas.
    """
    decisoes = reavaliacao if isinstance(reavaliacao, list) else []
    anotados = _spans_como_texto(texto, entities)
    texto_compacto = re.sub(r"\s+", " ", texto).lower()
    registradas: list[dict[str, Any]] = []
    for span in spans_semente:
        if span.lower() not in texto_compacto:
            continue
        decisao = next(
            (
                d
                for d in decisoes
                if isinstance(d, dict) and _span_cobre(str(d.get("span", "")), span)
            ),
            None,
        )
        if decisao is None or not isinstance(decisao.get("marcar"), bool):
            raise ValueError(
                f"o rótulo prévio {span!r} permaneceu no texto e não foi reavaliado; "
                "inclua em reavaliacao_semente {span, marcar, motivo}"
            )
        if decisao["marcar"] and not any(_span_cobre(span, a) for a in anotados):
            raise ValueError(
                f"reavaliacao_semente diz marcar {span!r}, mas ele não está em entities"
            )
        registradas.append(
            {
                "span": span,
                "marcar": decisao["marcar"],
                "motivo": str(decisao.get("motivo") or "")[:200],
            }
        )
    return registradas


def validar_polaridade(
    polaridade: str,
    texto: str,
    entities: list[dict[str, Any]],
    *,
    cenario_id: str = "",
    reavaliacao: list[dict[str, Any]] | None = None,
) -> None:
    """Garante alinhamento plano ↔ entities (evita hard− disfarçado de positivo)."""
    pol = (polaridade or "").strip().lower()
    cid = (cenario_id or "").lower()
    if pol == "positivo":
        if not entities:
            raise ValueError(
                "polaridade positivo exige ao menos 1 entity LGPD; "
                "se a semente não comporta, acrescente 1–2 orações com sujeito humano "
                "e anote o span do cenário"
            )
        return
    if pol != "negativo":
        return
    if "hard_menos_local" in cid:
        if not entities:
            raise ValueError(
                "cenário hard− local + hard+ exige entities não vazias (anote só o positivo)"
            )
        return
    if not entities:
        return
    permitidos = [d for d in (reavaliacao or []) if d.get("marcar") is True]
    if not permitidos:
        raise ValueError(
            "polaridade negativo com entities não vazias; hard− puro exige entities [] "
            "(ou reavaliacao marcar=true dos rótulos prévios da semente)"
        )
    for span in _spans_como_texto(texto, entities):
        if not any(
            _span_cobre(span, str(d.get("span", "")))
            or _span_cobre(str(d.get("span", "")), span)
            for d in permitidos
        ):
            raise ValueError(
                f"em polaridade negativo, span {span!r} não vem da reavaliação da semente; "
                "não insira hard+ novo — use entities []"
            )


def validar_resposta_llm(
    payload: dict[str, Any],
    *,
    texto_semente: str,
    tokenizer: Any,
    max_tokens_doc: int,
    # Edição mínima costuma ficar em 0.85–0.97; só barrar cópia quase literal.
    similaridade_max: float = 0.985,
    similaridade_min: float = 0.15,
    spans_semente: list[str] | None = None,
    politica: PoliticaDiversidade | None = None,
    polaridade: str | None = None,
    cenario_id: str | None = None,
) -> tuple[str, list[dict[str, Any]], dict[str, Any]]:
    texto = payload.get("text")
    if not isinstance(texto, str) or not texto.strip():
        raise ValueError("campo text ausente ou vazio")
    texto = texto.strip()

    if _normalizar_para_copia(texto) == _normalizar_para_copia(texto_semente):
        raise ValueError(
            "texto idêntico à semente (só whitespace/caixa); insira a ambiguidade LGPD pedida"
        )

    sim = similaridade_texto(texto, texto_semente)
    if sim >= similaridade_max:
        raise ValueError(
            f"texto quase cópia da semente (similaridade={sim:.3f}); "
            "altere ao menos 1–3 orações para o cenário LGPD"
        )
    if sim < similaridade_min:
        raise ValueError(
            f"texto demasiado diferente da semente (similaridade={sim:.2f}); "
            "preserve gênero e faça edição mínima"
        )

    entities = resolver_entities(texto, payload.get("entities"))
    num_tokens = contar_tokens_bertimbau(texto, tokenizer)
    if num_tokens > max_tokens_doc:
        raise ValueError(f"texto com {num_tokens} tokens > {max_tokens_doc}")

    reavaliacao = validar_reavaliacao_semente(
        texto, entities, spans_semente or [], payload.get("reavaliacao_semente")
    )
    validar_polaridade(
        polaridade or "",
        texto,
        entities,
        cenario_id=cenario_id or "",
        reavaliacao=reavaliacao,
    )
    validar_sem_aposto_de_genero(texto, entities, texto_semente)
    if politica is not None:
        validar_nao_copia_de_exemplos(texto, entities, texto_semente, politica)
        validar_repeticao_de_spans(texto, entities, politica)

    meta = {
        "estrategia_aplicada": payload.get("estrategia_aplicada"),
        "eixos_lgpd": payload.get("eixos_lgpd"),
        "notas_ambiguidade": payload.get("notas_ambiguidade"),
        "num_tokens": num_tokens,
        "similaridade_semente": round(sim, 4),
        "reavaliacao_semente": reavaliacao,
    }
    return texto, entities, meta
