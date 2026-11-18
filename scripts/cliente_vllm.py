"""Cliente HTTP para endpoint OpenAI-compatível (vLLM)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any


def normalizar_base_url(base_url: str) -> str:
    return base_url.rstrip("/")


def listar_modelos(base_url: str, api_key: str, timeout_s: int = 60) -> list[str]:
    url = normalizar_base_url(base_url) + "/v1/models"
    headers = {"Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(url, method="GET", headers=headers)
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    dados = payload.get("data") or payload.get("models") or []
    ids: list[str] = []
    for item in dados:
        if isinstance(item, dict) and item.get("id"):
            ids.append(str(item["id"]))
        elif isinstance(item, str):
            ids.append(item)
    return ids


def chat_completions(
    base_url: str,
    api_key: str,
    modelo: str | None,
    mensagens: list[dict[str, str]],
    *,
    temperatura: float = 0.8,
    max_tokens: int = 2048,
    timeout_s: int = 180,
    desativar_thinking: bool = True,
) -> str:
    url = normalizar_base_url(base_url) + "/v1/chat/completions"
    # Neste gateway o served-model é único: enviar `model` (mesmo o id
    # correto em alguns proxies, ou qualquer id divergente) quebra a
    # chamada. O parâmetro `modelo` fica só por compatibilidade de assinatura
    # e é ignorado de propósito.
    _ = modelo
    corpo: dict[str, Any] = {
        "messages": mensagens,
        "temperature": temperatura,
        "max_tokens": max_tokens,
    }
    # Qwen3.x no vLLM: sem isso o content vira raciocínio em inglês.
    if desativar_thinking:
        corpo["chat_template_kwargs"] = {"enable_thinking": False}
    dados = json.dumps(corpo).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(url, data=dados, method="POST", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detalhe = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} em {url}: {detalhe}") from exc

    choices = payload.get("choices") or []
    if not choices:
        raise RuntimeError(f"Resposta sem choices: {payload}")
    msg = choices[0].get("message") or {}
    conteudo = msg.get("content")
    if not isinstance(conteudo, str):
        raise RuntimeError(f"Conteúdo inesperado: {payload}")
    return conteudo
