"""Sorteio de estratégias, cenários e montagem de prompts versionados."""

from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROTULOS_LGPD = frozenset(
    {
        "DADO_SAUDE_VIDA_SEXUAL",
        "CONVICCAO_RELIGIOSA",
        "OPINIAO_POLITICA",
        "ORIGEM_RACIAL_ETNICA",
    }
)

ESTRATEGIAS = (
    ("contraste_mesmo_termo", 0.50),
    ("positivo_vinculo", 0.25),
    ("negativo_sem_vinculo", 0.25),
)

_RE_FICHA = re.compile(
    r"(?i)\b(religi[aã]o|orienta[cç][aã]o sexual|ra[cç]a/?cor|tipo sangu[ií]neo|"
    r"estado civil|filia[cç][aã]o)\s*:"
)
_RE_OFICIO = re.compile(r"(?i)\b(of[ií]cio|despacho|peti[cç][aã]o|senten[cç]a|ata\b|autos)")
_RE_SUJEITO_HUMANO = re.compile(
    r"(?i)\b("
    r"reclamante|reclamad[ao]|autor(?:a|es)?|requerente|interessad[ao]|"
    r"servidor(?:a|es)?|empregad[ao]|trabalhador(?:a|es)?|testemunha|depoente|"
    r"periciand[ao]|paciente|obrei?ro|obrei?ra|"
    r"ele|ela|seu|sua|seus|suas|meu|minha|meus|minhas"
    r")\b"
)
_RE_DESPACHO_PAGAMENTO = re.compile(
    r"(?i)\b("
    r"pagamento de despesa|apropria[cç][aã]o cont[aá]bil|ordenador de despesas|"
    r"liquida[cç][aã]o foi procedida|nota fiscal\b|valor bruto de"
    r")\b"
)


def semente_compativel_com_positivo(texto: str) -> bool:
    """Evita casar hard+ com despacho de pagamento/liquidação sem sujeito humano."""
    if not texto or not texto.strip():
        return False
    if _RE_SUJEITO_HUMANO.search(texto):
        return True
    if _RE_DESPACHO_PAGAMENTO.search(texto):
        return False
    return True


@dataclass(frozen=True)
class PlanoGeracao:
    estrategia: str
    polaridade: str
    modo_meta_valor: str
    cenario: dict[str, Any]
    eixos_lgpd: list[str]


def diretorio_prompts(raiz_geracao: Path, versao: str) -> Path:
    pasta = raiz_geracao / "prompts" / versao
    if not pasta.is_dir():
        raise FileNotFoundError(f"Pasta de prompts não encontrada: {pasta}")
    return pasta


def carregar_texto(caminho: Path) -> str:
    return caminho.read_text(encoding="utf-8").strip()


def carregar_cenarios(pasta_prompts: Path) -> list[dict[str, Any]]:
    caminho = pasta_prompts / "cenarios.json"
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    if not isinstance(dados, list) or not dados:
        raise ValueError(f"cenarios.json inválido: {caminho}")
    return dados


def inferir_modo_meta(texto_semente: str, rng: random.Random) -> str:
    """Evita forçar ficha em ofício/despacho; herda o gênero da semente."""
    if _RE_FICHA.search(texto_semente):
        return "ficha_so_valor"
    # Fora de ficha real, nunca sorteia ficha_so_valor (fica artificial).
    return rng.choice(["prosa_meta_valor", "livre", "livre"])


def sortear_estrategia(rng: random.Random) -> str:
    nomes = [nome for nome, _ in ESTRATEGIAS]
    pesos = [peso for _, peso in ESTRATEGIAS]
    return rng.choices(nomes, weights=pesos, k=1)[0]


def sortear_polaridade(estrategia: str, rng: random.Random) -> str:
    if estrategia == "positivo_vinculo":
        return "positivo"
    if estrategia == "negativo_sem_vinculo":
        return "negativo"
    return rng.choice(["positivo", "negativo"])


def _cenarios_com_eixo(cenarios: list[dict[str, Any]], eixo: str) -> list[dict[str, Any]]:
    return [c for c in cenarios if eixo in (c.get("eixos") or [])]


def _eh_cenario_hard_menos(cenario: dict[str, Any]) -> bool:
    cid = str(cenario.get("id") or "").lower()
    marcadores = (
        "hard_menos",
        "pedido_sem_valor",
        "lugar_sem_pratica",
        "endereco_proximo",
        "citacao_religiosa",
        "tese_abstrata",
        "pergunta_sem_resposta",
        "campo_nao_informado",
        "tema_calendario",
        "lista_lgpd",
        "palestra_tema",
        "sindicato_ente",
        "cipa_ou_assembleia",
        "pericia_determinada",
    )
    return cid.startswith("neutro_") or any(m in cid for m in marcadores)


def _filtrar_por_polaridade(
    candidatos: list[dict[str, Any]], polaridade: str
) -> list[dict[str, Any]]:
    """Alinha cenário à polaridade: hard− puro com negativo; hard+ com positivo."""
    if not candidatos:
        return candidatos
    if polaridade == "negativo":
        so_menos = [c for c in candidatos if _eh_cenario_hard_menos(c)]
        return so_menos or candidatos
    so_mais = [c for c in candidatos if not _eh_cenario_hard_menos(c)]
    return so_mais or candidatos


def sortear_plano(
    cenarios: list[dict[str, Any]],
    rng: random.Random,
    *,
    texto_semente: str | None = None,
) -> PlanoGeracao:
    estrategia = sortear_estrategia(rng)
    polaridade = sortear_polaridade(estrategia, rng)
    if texto_semente:
        modo = inferir_modo_meta(texto_semente, rng)
    else:
        modo = rng.choice(["prosa_meta_valor", "livre", "livre"])
    # Eixo uniforme nos 4 rótulos LGPD (evita viés pelo nº de cenários).
    eixo_alvo = rng.choice(sorted(ROTULOS_LGPD))
    candidatos = _filtrar_por_polaridade(_cenarios_com_eixo(cenarios, eixo_alvo), polaridade)
    if candidatos:
        pesos_cen = [float(c.get("peso") or 1.0) for c in candidatos]
        cenario = rng.choices(candidatos, weights=pesos_cen, k=1)[0]
    else:
        cenario = rng.choice(cenarios)
    eixos = list(cenario.get("eixos") or [])
    if not eixos:
        eixos = [eixo_alvo]
    # Mistos: na maioria das vezes fica só o eixo sorteado (anti-catálogo).
    if len(eixos) > 1 and rng.random() < 0.70:
        eixos = [eixo_alvo]
    return PlanoGeracao(
        estrategia=estrategia,
        polaridade=polaridade,
        modo_meta_valor=modo,
        cenario=cenario,
        eixos_lgpd=eixos,
    )


def formatar_spans_lgpd_semente(spans: list[str]) -> str:
    if not spans:
        return "(nenhum)"
    return "\n".join(f"- {span}" for span in spans)


def montar_mensagens(
    pasta_prompts: Path,
    *,
    texto_semente: str,
    plano: PlanoGeracao,
    max_tokens_doc: int,
    spans_lgpd_semente: list[str] | None = None,
) -> list[dict[str, str]]:
    system = carregar_texto(pasta_prompts / "system.txt")
    regras = carregar_texto(pasta_prompts / "regras_lgpd.txt")
    user_tpl = carregar_texto(pasta_prompts / "user_template.txt")
    arq_estrategia = pasta_prompts / f"estrategia_{plano.estrategia}.txt"
    texto_estrategia = carregar_texto(arq_estrategia).format(polaridade=plano.polaridade)
    texto_modo = carregar_texto(pasta_prompts / "modo_meta_vs_valor.txt").format(
        modo_meta_valor=plano.modo_meta_valor
    )
    few_shots_path = pasta_prompts / "few_shots.txt"
    few_shots = carregar_texto(few_shots_path) if few_shots_path.is_file() else "(sem few-shots)"
    cenario = plano.cenario
    user = user_tpl.format(
        texto_semente=texto_semente,
        texto_estrategia=texto_estrategia,
        cenario_id=cenario.get("id", ""),
        cenario_descricao=cenario.get("descricao", ""),
        eixos_lgpd=", ".join(plano.eixos_lgpd),
        polaridade=plano.polaridade,
        familia_termo=cenario.get("familia_termo", ""),
        texto_modo_meta=texto_modo,
        regras_lgpd=regras,
        few_shots=few_shots,
        estrategia=plano.estrategia,
        max_tokens_doc=max_tokens_doc,
        spans_lgpd_semente=formatar_spans_lgpd_semente(spans_lgpd_semente or []),
    )
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
