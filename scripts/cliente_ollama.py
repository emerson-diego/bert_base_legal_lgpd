"""Cliente HTTP para Ollama (/api/tags, /api/chat)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any


def normalizar_host(host: str) -> str:
    return host.rstrip("/")


def listar_modelos(host: str, timeout_s: int = 60) -> list[str]:
    url = normalizar_host(host) + "/api/tags"
    req = urllib.request.Request(url, method="GET", headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    nomes: list[str] = []
    for item in payload.get("models") or []:
        if isinstance(item, dict) and item.get("name"):
            nomes.append(str(item["name"]))
    return nomes


def chat(
    host: str,
    modelo: str,
    mensagens: list[dict[str, str]],
    *,
    temperatura: float = 0.8,
    num_predict: int = 2048,
    timeout_s: int = 300,
    desativar_thinking: bool = True,
) -> str:
    """Chamada não-streaming ao /api/chat (resposta JSON completa)."""
    url = normalizar_host(host) + "/api/chat"
    corpo: dict[str, Any] = {
        "model": modelo,
        "messages": mensagens,
        "stream": False,
        "options": {
            "temperature": temperatura,
            "num_predict": num_predict,
        },
    }
    # Qwen3.x no Ollama: thinking ativo por padrão em vários tags.
    if desativar_thinking:
        corpo["think"] = False

    dados = json.dumps(corpo).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=dados,
        method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detalhe = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} em {url}: {detalhe}") from exc

    msg = payload.get("message") or {}
    conteudo = msg.get("content")
    if not isinstance(conteudo, str):
        raise RuntimeError(f"Conteúdo inesperado: {payload}")
    return conteudo
