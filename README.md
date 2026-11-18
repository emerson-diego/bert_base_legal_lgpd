# BERT Base Legal LGPD — Diretrizes, Prompts e Pipeline de Síntese

Repositório público de artefatos metodológicos da dissertação de mestrado voltada ao Reconhecimento de Entidades Nomeadas (REN) no domínio judiciário trabalhista brasileiro (32 classes sob esquema IOB2), com camada dedicada à salvaguarda de dados pessoais sensíveis previstos no art. 5º, II da LGPD.

> **Nota de custódia e sigilo:** por força do sigilo processual e da LGPD, os autos reais do PJe e do PROAD permanecem sob custódia restrita do Tribunal e não integram este repositório. Adicionalmente, exemplos ilustrativos nas diretrizes de anotação e nos *prompts* foram sanitizados e substituídos por identificadores fictícios.

## Estrutura do Repositório

- `diretrizes_anotacao_ner.md`: manual normativo completo de anotação das 32 classes canônicas, critérios de fronteira sintática (*boundary criteria*) e protocolos para dados pessoais sensíveis da LGPD.
- `prompts_avaliacao/`:
  - `prompt_pre_rotulagem_qwen25.txt`: *prompt* histórico utilizado na etapa inicial (*cold start*) de pré-rotulagem com `Qwen-2.5-72B`.
  - `prompt_gold_qwen25.txt`: *prompt* *few-shot* alinhado às 32 classes canônicas para avaliação do *baseline* `Qwen-2.5-72B` no *Gold Standard*.
  - `prompt_gold_qwen38.txt`: *prompt* estruturado com injeção das diretrizes canônicas (`diretrizes_anotacao_ner.md`) para avaliação do *baseline* `Qwen 3.8 27B`.
- `avaliacao/`:
  - `avaliar_llm_ner_gold_standard.py`: *script* de avaliação sob *Exact Match* em nível de entidade, cálculo de F1 micro/macro e *bootstrap* IC 95% (global, por classe e por estrato).
  - `bootstrap_pareado_f1_bert_qwen_gold.py`: *script* de comparação pareada por segmento (*bootstrap* IC 95% para $\Delta\mathrm{F1}$).
- `scripts/`: *pipeline* local de geração sintética estruturada e mitigação de *cold-start* (executado *on-premise* com `Qwen 3.8 27B` via `vLLM` / `Ollama`):
  - `gerar_hard_lgpd_vllm.py`: orquestrador de geração com controle de temperatura, estratégias de contraste e validação sintática.
  - `cliente_vllm.py` e `cliente_ollama.py`: clientes de inferência estruturada via API local.
  - `estrategias.py`: definição dos modos positivo, negativo e contraste semântico.
  - `validacao.py`: validador estrito de conformidade de *spans*, balanceamento e limite de 512 *tokens* para o codificador BERT.
  - `filtrar_quase_duplicados.py`: pós-processamento e deduplicação semântica/estrutural.
  - `prompts/`: coleção de instruções de sistema e exemplos conceituais fictícios (`v1` a `v12`).

## Configuração de Ambiente (Geração Sintética Local)

Configure as variáveis de ambiente locais antes de executar os *scripts* de síntese:

```bash
export VLLM_BASE_URL="http://localhost:8000/v1"
export VLLM_API_KEY="sua_chave_local"
```
