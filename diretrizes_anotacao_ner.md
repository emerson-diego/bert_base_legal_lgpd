# Documento Base de Definições de Padrões de Texto

## 1. Introdução

Este documento define os padrões de texto que serão utilizados nas soluções de Reconhecimento de Entidades (NER) no âmbito do TRT-13. O objetivo é garantir consistência no reconhecimento e tratamento das informações sensíveis, facilitando a comunicação entre as equipes técnica e negocial.

Estes padrões buscam padronizar o reconhecimento de entidades nas soluções desenvolvidas pelo Núcleo de Inteligência Artificial (NIA) com o objetivo de atender às necessidades das áreas Jurídica e Administrativa do Tribunal.

## 2. Entidades a Reconhecer

### 2.1 Entidades Textuais

| Entidade | Descrição | Exemplos |
|----------|-----------|----------|
| EMAIL | Endereços eletrônicos | `exemplo@dominio.com` |
| ENDERECO | Nomes de locais geográficos (exclusivamente endereços) | `Bairro Jardim Primavera`<br>`Bairro do Cristo`<br>`Rua das Flores nº 85`<br>`Avenida Brasil nº 51`<br>`Travessa das Acácias, num 159`<br>`AV. CORALIO SOARES DE OLIVEIRA, S/N`<br>`Sala 9`<br>`Av Corálio Soares de Oliveira, S/N, Centro (próximo à Praça da Independência)` |
| ESTADO_CIVIL | Estado civil da pessoa | `Solteiro`, `Casado (a)`, `Divorciado` |
| IDENTIFICADOR_DIGITAL | Nomes de usuário (username) em plataformas digitais — **sem** esquema `http://`/`https://` (URL completa → `URL`). Após rótulo `Usuario:` / `USUARIO :`, marque **só o valor** (o rótulo e os `:` ficam fora). Ver observações. | `@usuario_exemplo`<br>`PerfilExemplo#0000`<br>`joaosilva`<br>`facebook.com/perfil_exemplo_oficial`<br>`instagram.com/orgao_exemplo`<br>`exemplo.gov#001`<br>`maria_exemplo.perfil`<br>`DIAS` (após `USUARIO :`) |
| JURISPRUDENCIA | Representa referências a decisões judiciais, acórdãos, súmulas ou outros documentos legais. Inclui súmula **numerada** e menção genérica ao corpo de súmulas do tribunal (`Súmula do TST` / `Súmula do C. TST`). | `Acórdão nº 1234/2020 do TJSP`<br>`Súmula 123`<br>`Súmula Vinculante 10`<br>`Súmula do TST`<br>`Súmula do C. TST`<br>`Súmula do C. TST de n.º 331`<br>`ADC 16`<br>`Tema 725 do ementário de repercussão geral` |
| LEGISLACAO | Referências a normas jurídicas oficiais, como leis, decretos, portarias, resoluções, emendas e outras. Uma norma numerada por span — ver observações. | `Lei nº 8.666/1993`<br>`Decreto nº 9.094/2017`<br>`Portaria nº 123/2021`<br>`Resolução nº 456/2019`<br>`Plano Anual de Aquisições e Contratações – PAAC, exercício 2023`<br>`Decreto nº 5.017, de 12 de março de 2004`<br>`§ 1º da Instrução Normativa nº 2 da STN, de 22.05.2009`<br>`cláusula terceira da CCT` |
| NACIONALIDADE | Nacionalidade da pessoa | `Brasileiro`<br>`Brasileira`<br>`Brasileiro(a)` |
| NOME_PESSOA | Nomes próprios de pessoas | `João Silva`<br>`Maria Oliveira`<br>`Ana Clara Silva Santos`<br>`João Pedro Oliveira Lima`<br>`Mariana Souza Ribeiro`<br>`Lucas Henrique Almeida`<br>`Beatriz Fernandes Costa` |
| ORGANIZACAO | Nomes de empresas e instituições | `Banco do Brasil`<br>`Tribunal do Trabalho`<br>`TST`<br>`TRF-5`<br>`TRT-13`<br>`TRT13`<br>`PODER JUDICIÁRIO TRIBUNAL REGIONAL DO TRABALHO DA 13ª REGIÃO`<br>`8ª Vara do Trabalho de Porto Alegre`<br>`Prefeitura Municipal de Ouro Velho/PB`<br>`SDC do TST`<br>`CEJUSC 1º grau`<br>`VARA DO TRABALHO DE CAMPINA GRANDE/ PB`<br>`JUIZO DA ___VARA DO TRABALHO DE CAMPINA GRANDE/ PB?`<br>`este Juízo` / `Juízo` em `Juízo 100% Digital` (só a palavra juízo — ver nota)<br>`Facebook`<br>`LinkedIn`<br>`Instagram`<br>`Uber`<br>`iFood` |
| PAIS_ESTADO_CIDADE | Países, Estados e Cidades. Topônimo sem rótulo `Cidade`/`Município` (ver nota). | `São Paulo`<br>`Rio de Janeiro`<br>`João Pessoa`<br>`Belo Horizonte - MG`<br>`João Pessoa - PB`<br>`Campina Grande/PB`<br>`João Pessoa, Paraíba`<br>`Brasil`<br>`Itália` |
| URL | Endereços de recursos na internet | `http://www.site.com.br`<br>`https://portal.gov.br/legislacao`<br>`https://api.exemplo.com/v1/usuarios?id=123`<br>`http://localhost:3000/login`<br>`https://sub.dominio.com.br/caminho/recurso` |

**Observações — JURISPRUDENCIA**

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| Súmula **numerada** | ✅ `JURISPRUDENCIA` (um span com número) | `[Súmula 123]`; `[Súmula Vinculante 10]`; `[Súmula do C. TST de n.º 331]` |
| Menção genérica ao conjunto de súmulas do tribunal (sem número) | ✅ `JURISPRUDENCIA` no span coeso | `[Súmula do TST]`; `[Súmula do C. TST]`; `[súmula do STF]` |
| Mesmo trecho: **não** marcar só o tribunal como `ORGANIZACAO` | O `TST`/`STF` entra no span da súmula | `à Súmula do C. TST` → `[Súmula do C. TST]` · ❌ `[TST]` à parte |
| `TST` / `STF` fora de referência a súmula/acórdão/OJ | ✅ `ORGANIZACAO` | `recurso ao TST` → `[TST]` |

**Observações — ORGANIZACAO**

Sigla de tribunal/órgão **com** o número da região forma **um** span: `[TRF-5]`, `[TRT-13]`, `[TRT13]`, `[PRT-13]` (Procuradoria Regional do Trabalho). Não partir em `[TRF]`/`[PR]` + `[-]` + `[13]`.

Sigla de **vara/unidade** após hífen em ofício numerado (`VT01`, `VT02`…) é `ORGANIZACAO`, **separada** do código do documento: `OFÍCIO Nº 007/2024-VT01` → `[OFÍCIO Nº 007/2024]` (`CODIGO_IDENTIFICADOR`) · `[VT01]` (`ORGANIZACAO`). Ver **CODIGO_IDENTIFICADOR**.

**ORGANIZACAO × sindicato**

O nome do sindicato **sozinho**, sem indício de vínculo com pessoa, é **`ORGANIZACAO`**. Se houver **qualquer indício** de ligação a uma pessoa (filiação, militância, cargo sindical, possessivo, reclamante/servidor vinculado, etc.), marque **`OPINIAO_POLITICA`**.

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| Nome isolado / ente processual sem vínculo pessoal (réu, autor, empregador, cabeçalho) | ✅ `ORGANIZACAO` · ❌ `OPINIAO_POLITICA` | `[Sindicato dos Bancários]`; `[SINDICATO DOS MEDICOS DO ESTADO DA PARAIBA]`; `citado o [Sindicato dos Trabalhadores… — SINTRAFI]` |
| Qualquer indício de vínculo com pessoa (filiado, membro, dirigente, “seu sindicato”, contribuição da pessoa, militância) | ✅ `OPINIAO_POLITICA` (preferir span coeso) · ❌ `ORGANIZACAO` no mesmo papel | `[filiado ao Sindicato dos Bancários]`; `[membro do Sindicato dos Professores…]`; `[dirigente sindical]`; `sua filiação ao [Sindicato…]` |

**ORGANIZACAO × plataformas digitais / redes sociais**

Nome da plataforma ou app (rede social, mensageiro, streaming, marketplace digital) é **sempre** `ORGANIZACAO` — seja como meio (“postou no Facebook”) ou como parte/empresa (“processa o Pinterest”). Não deixar sem label.

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| Nome isolado da plataforma | ✅ `ORGANIZACAO` | `[Facebook]`; `[LinkedIn]`; `[Instagram]`; `[Twitter]`; `[YouTube]`; `[TikTok]`; `[WhatsApp]`; `[Telegram]`; `[Twitch]`; `[Reddit]`; `[Pinterest]`; `[Uber]`; `[iFood]` |
| Perfil / username ao lado | ✅ plataforma = `ORGANIZACAO` · ✅ handle = `IDENTIFICADOR_DIGITAL` | `no [Facebook] [@denuncia_fabrica_perigo]` |
| Path `dominio.com/user` sem `http` | ✅ **só** `IDENTIFICADOR_DIGITAL` no path inteiro · ❌ não fatiar `[Facebook]` dentro de `facebook.com/…` | `[facebook.com/Analista_Contabil_FO_Oficial]` |
| URL com `https://…` | ✅ **só** `URL` · ❌ não marcar a plataforma à parte dentro da URL | `[https://www.instagram.com/trt6pe/]` |
| `WhatsApp:` / `WhatsApp` como prefixo colado ao telefone | o número segue a regra de `TELEFONE`; se `WhatsApp` ficar **fora** do span do telefone, marque `[WhatsApp]` como `ORGANIZACAO` | — |

**ORGANIZACAO × `juízo` / `Juízo`**

Marque `juízo` só quando **nomeia o órgão** (endereçamento) ou o **rito/procedimento** (“Juízo 100% Digital”). Locuções idiomáticas (“em juízo” = judicialmente) **não** são `ORGANIZACAO`.

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| Endereçamento ao juízo / juízo da vara | ✅ `ORGANIZACAO` | `[este Juízo]`; `[ao Juízo]`; `[Juízo da ___ Vara do Trabalho…]`; `[JUIZO DA ___VARA…]` |
| Rito digital/online (`Juízo 100% Digital` / `ONLINE` / etc.) | ✅ `ORGANIZACAO` **só** em `[Juízo]` / `[JUÍZO]` / `[JUIZO]` · ✅ `PORCENTAGEM` em `[100%]` / `[100 %]` · `Digital`/`ONLINE` ficam **fora** dos dois spans | `Juízo 100% Digital` → `[Juízo]` + `[100%]` · ❌ `[Juízo 100% Digital]` como um único `ORGANIZACAO` |
| Qualquer `100%` / `100 %` | ✅ sempre `PORCENTAGEM` (inclusive no rito digital e em `tramitação/forma/rito 100% digital`, `FORMA 100% TELEPRESENCIAL`) | `[100%]` |
| Locução “em juízo” / “posto em juízo” / “postular em juízo” / “homologado em juízo” / “depositado em juízo” / “depor em juízo” / “trazer a juízo” | ❌ **não** marcar | `postular em juízo pelo pagamento` · `acordo homologado em juízo` · `valores depositados em Juízo` |

**ORGANIZACAO × PAIS_ESTADO_CIDADE**

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| Topônimo **no nome** da unidade (cidade/UF colados ao órgão) | **um** `ORGANIZACAO` | `[8ª Vara do Trabalho de Porto Alegre]`; `[VARA DO TRABALHO DE CAMPINA GRANDE/ PB]` |
| `Delegacia de \<cidade\> — Distrito de \<bairro/local\>` (unidade policial + distrito no cabeçalho) | **um** `ORGANIZACAO`; ❌ não partir o distrito como `ENDERECO` | `[Delegacia de Bayeux — Distrito de Jardim São Bento]` |
| Locução **`no estado do/da X`** (ou `, no Estado da …`) **após** o órgão | **dois** spans | `[TRT-13]` + `[estado da Paraíba]`; `[Justiça do Trabalho]` + `[estado do Acre]`; `[Tribunal Regional do Trabalho da 13ª Região]` + `[Estado da Paraíba]` |

O GEO inclui o topônimo (`estado do Acre`, `Estado da Paraíba`) — não marcar só `estado do` / `Estado da`.

**`Cidade` / `Município` × topônimo**

`Cidade`, `Cidade de`, `Município`, `Município de` (e variantes) são **rótulo** — ficam **fora** do span. Marque só o topônimo (`Santa Rita/PB`, `Campina Grande-PB`).  
`Estado da Paraíba, na cidade de João Pessoa` → `[Estado da Paraíba]` · `[João Pessoa]` (dois spans).  
❌ `[Cidade Santa Rita/PB]` · ❌ `[município]` sozinho.

**ORGANIZACAO × grupos de apoio (12 passos)**

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| Nome próprio do grupo (`Narcóticos Anônimos`, `Alcoólicos Anônimos`) | ✅ **`ORGANIZACAO`** — mesmo se o texto diga “não clínico / grupo de pares” | `[Narcóticos Anônimos]`; `[Alcoólicos Anônimos]` |
| Núcleo/local colado ao nome (`… da Prata`, `… de Mandacaru`) | ✅ **um** `ORGANIZACAO` | `[Narcóticos Anônimos da Prata]` |
| `do/no bairro da/de X` após o nome | ORG no nome + `ENDERECO` no bairro | `[Narcóticos Anônimos]` · `[bairro da Prata]` |
| Menção ao grupo **não** vira `DADO_SAUDE_VIDA_SEXUAL` | ❌ saúde só se houver diagnóstico/CID/tratamento clínico à parte | `Grupo de apoio: Narcóticos Anônimos (não clínico)` → só ORG |

**ORGANIZACAO × evento / campanha de SST**

| Situação | Decisão |
|----------|---------|
| `SIPAT` (Semana Interna de Prevenção de Acidentes) | ❌ **não** é `ORGANIZACAO` — nome de **semana/evento**, não empresa nem órgão |
| `CIPA` (comissão) | ✅ pode ser `ORGANIZACAO` quando nomeia a comissão como ente; ❌ `OPINIAO_POLITICA` |

**ORGANIZACAO × setor interno do tribunal**

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| Corregedoria **Regional** (ou outro setor) **do TRT** — unidade interna, não autônoma | ❌ não marcar o setor; ✅ só o tribunal | `CORREGEDORIA REGIONAL DO TRT-13` → `[TRT-13]`; `Corregedoria do TRT13` → `[TRT13]` |
| Corregedoria **Nacional** / **Geral** (CNJ, CGJT, CGU, etc.) — órgão com identidade própria | ✅ `ORGANIZACAO` | `[Corregedoria Nacional de Justiça]`; `[Corregedoria-Geral da Justiça do Trabalho]` |

**ORGANIZACAO × DADO_BANCARIO (nome do banco)**

A decisão depende do **contexto**, não do nome isolado.

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| Nome do banco como empresa/instituição (empregador, parte, sede, menção genérica) | ✅ `ORGANIZACAO` · ❌ `DADO_BANCARIO` | `[Banco do Brasil]`; `[Itaú]`; `trabalhou no [Banco do Brasil]`; `citado o [Bradesco]` |
| Nome do banco **acompanhado** de agência, conta, operação ou dados de conta (mesmo trecho / bloco contíguo) | ✅ `DADO_BANCARIO` no span coeso (banco + dados) · ❌ não marcar o banco à parte como `ORGANIZACAO` | `[Banco do Brasil Agência 1234-5 Conta 12345-6]`; `[Itaú agência 9876 conta corrente nº 1234567-8]` |
| Só agência / conta / operação (sem nome do banco) | ✅ `DADO_BANCARIO` | `[Agência 12345-6]`; `[Conta corrente nº 1234567-8]`; `[Op. 12]` |

**Observações — ENDERECO**

- Não considerar setores internos de uma organização, como SETIC, SEGEPE, SGP.
- Em `Fórum de João Pessoa` / `centro de Campina Grande` (e variantes), marque o local físico como **`ENDERECO`** — incluindo `Fórum` / `centro` quando nomeiam o endereço. ❌ não existem mais os labels `Localidade` nem `PCE`.

**ENDERECO × bairro × PAIS_ESTADO_CIDADE**

| Situação | Label |
|----------|--------|
| Logradouro + nº + complemento + **bairro** (contíguos, antes do CEP/município) | **um** `ENDERECO` — o bairro **não** é `PAIS_ESTADO_CIDADE` |
| Município / UF após o endereço | `PAIS_ESTADO_CIDADE` (span à parte) |
| Só o bairro nomeado (`Bairro Jardim Primavera`, `bairro do Cristo`) | `ENDERECO` |

| Texto | Spans |
|-------|-------|
| `BARÃO DO TRIUNFO, 520 - CJ 42 - BROOKLIN PAULISTA CEP …` | `[BARÃO DO TRIUNFO, 520 - CJ 42 - BROOKLIN PAULISTA]` `ENDERECO` · `CEP …` |
| `Rua X, 10, Miramar, João Pessoa/PB` | `[Rua X, 10, Miramar]` `ENDERECO` · `[João Pessoa/PB]` `PAIS_ESTADO_CIDADE` |
| ❌ partir bairro como cidade | `[… CJ 42]` + `[BROOKLIN PAULISTA]` como GEO |

**Observações — NOME_PESSOA**

Devem ser explicitamente excluídos da anotação quaisquer títulos, cargos, pronomes de tratamento ou descrições de função que precedam ou sucedam o nome. Isso inclui termos como "Dr.", "Dra.", "Excelentíssimo Senhor", "Presidente", "Juiz", "Reclamante", "Testemunha", "perito", entre outros.

**URL × IDENTIFICADOR_DIGITAL**

| Forma no texto | Label | Exemplo |
|----------------|-------|---------|
| Endereço com esquema `http://` ou `https://` (perfil de rede incluso) | **URL** — um span inteiro | `[https://www.instagram.com/trt6pe/]` · `[https://twitter.com/TRT6_PE]` |
| Perfil / username **sem** esquema (handle, path ou `dominio.com/user`) | **IDENTIFICADOR_DIGITAL** | `[@trt6pe]` · `[trt6pe]` · `[instagram.com/trt6pe]` · `[facebook.com/Analista_Contabil_FO_Oficial]` |
| Nome da plataforma **fora** da URL/path (`no Facebook`, `via WhatsApp`) | **ORGANIZACAO** (sempre) — ver nota em ORGANIZACAO | `[Facebook]` + `[@user]` |

Não fatiar URL completa em domínio (`URL`) + path (`IDENTIFICADOR_DIGITAL`). Não marcar `https://…` como `IDENTIFICADOR_DIGITAL`. Não fatiar `facebook.com/user` para extrair `[Facebook]` à parte.

**Observações — IDENTIFICADOR_DIGITAL**

Login / conta identificados pelo rótulo **`Usuario`** / **`USUARIO`** (com ou sem acento, maiúsculas/minúsculas) seguido de `:` ou espaços + `:`: o **nome (ou handle) que vier depois** é `IDENTIFICADOR_DIGITAL`. O prefixo `Usuario` / `USUARIO` e os `:` **não entram** no span — só o identificador.

| Texto | Span |
|-------|------|
| `USUARIO : DIAS` | `[DIAS]` |
| `Usuario: jvnascimento` | `[jvnascimento]` |
| `USUÁRIO: CaçadorNoturno#8877` | `[CaçadorNoturno#8877]` |
| `usuario : ana_relatos.pessoais` | `[ana_relatos.pessoais]` |

❌ Não marcar o rótulo `USUARIO` / `Usuario` como `NOME_PESSOA` ou `ORGANIZACAO`. Se o valor após `:` for URL com `http://`/`https://`, prevalece `URL` (span da URL inteira).

**Observações — LEGISLACAO**

Inclui **leis, decretos, resoluções, portarias, emendas** e normas equivalentes numeradas. **Portaria é sempre `LEGISLACAO`**, nunca `CODIGO_IDENTIFICADOR` (mesmo com número: `Portaria Nº 123/2024`, `PORTARIA TRT13 DG nº 372/2023`).

Uma norma numerada = um span. Não juntar duas leis/resoluções/decretos/portarias no mesmo span só porque o texto usa “Leis nºs”, “Resoluções”, “Portarias” ou “e”.

| Texto | Spans |
|-------|-------|
| `Leis n.ºs. 5.584/70 e 1.060/50` | `[Leis n.ºs. 5.584/70]` e `[1.060/50]` |
| `Leis nº 11.232/2005 e 11.382/2006` | `[Leis nº 11.232/2005]` e `[11.382/2006]` |
| `Resoluções 105/2010 e 354/2020 do CNJ` | `[Resoluções 105/2010]` e `[354/2020 do CNJ]` |
| `Resoluções nº 345/2020 e 354/2020 ambas do Conselho Nacional de Justiça` | `[Resoluções nº 345/2020]` e `[354/2020 ambas do Conselho Nacional de Justiça]` — o órgão (e `ambas do`) fica no **segundo** span de `LEGISLACAO`; ❌ não marcar o Conselho à parte como `ORGANIZACAO` nesse vínculo |
| `Portaria Nº 123/2024` / `Portaria Conjunta TRT… Nº 123/2024` | `[Portaria Nº 123/2024]` / span coeso da portaria (**LEGISLACAO**) |
| `art. 840 da CLT e art. 319 do CPC` | `[art. 840 da CLT]` e `[art. 319 do CPC]` |

O prefixo (`Leis n.ºs.`, `Lei nº`, `Resoluções`, `Portaria`) fica só no **primeiro** span. O segundo leva o número e, se vier colado, o órgão emissor (`do CNJ`, `ambas do Conselho Nacional de Justiça`, etc.) — tudo em `LEGISLACAO`, sem `ORGANIZACAO` à parte nesse vínculo.

Não separar artigos/incisos da **mesma** norma quando formam uma referência única (`art. 5º, incisos V e X da CF/88` → um span).

### 2.2 Entidades Numéricas

| Entidade | Descrição | Exemplos |
|----------|-----------|----------|
| CEP | Código de Endereçamento Postal. Marcar **somente o número**; prefixos como `CEP`, `CEP:`, `CEP nº` ficam **fora** do span. | `12.345-678`<br>`12345-678`<br>`12.345.678`<br>`12345.678`<br>`12345 678`<br>`12345678` (sem separadores) |
| CNPJ | Cadastro Nacional de Pessoa Jurídica (e CGC legado). Marcar **somente o número**; siglas, `sob o nº`, `Inscrição:` e o nome oficial ficam **fora** do span. Ver regras detalhadas abaixo. | `12.345.678/0001-95`<br>`12345678000134` |
| CODIGO_IDENTIFICADOR | Qualquer código que **identifique algo** (processo, protocolo, documento, unidade, classificação, ticket, hash de autenticação etc.). Prefixo que nomeia o tipo entra no span. Não usar se já couber em CPF/CNPJ/OAB/MATRICULA/IDENTIDADE/LEGISLACAO. Ver regras detalhadas. | Ver seção detalhada abaixo |
| CPF | Cadastro de Pessoa Física. Marcar **somente o número** (incluindo variantes mascaradas com `*`/`X`); prefixos como `CPF:`, `CPF nº`, `CPF/MF sob o nº` ficam **fora** do span. | `123.456.789-09`<br>`123456789-09`<br>`12345678901`<br>`12345678900`<br>`***.456.789-**` |
| CTPS | Carteira de Trabalho e Previdência Social. Marcar **somente o número/série** (ex.: `0012345, Série 0001-PB`, `0123/45-SP`); prefixos como `CTPS nº`, `Carteira n.`, `carteira de trabalho nº` ficam **fora** do span. Forma abreviada `Carteira n.` + número (contexto trabalhista) também é CTPS — não `MATRICULA`. | `123.123.123/12345-AB`<br>`0012345, Série 0001-PB`<br>`0123/45-SP`<br>`01234567`<br>`2.441` (em `Carteira n. 2.441`) |
| DADO_BANCARIO | Agência, conta, operação e demais dados de conta. Nome do banco **só** entra se vier colado a esses dados (ver `ORGANIZACAO × DADO_BANCARIO`). Nome isolado do banco → `ORGANIZACAO`. | `Agência 12345-6`<br>`agência: 9876543 2`<br>`Agência. 1234-5`<br>`agência 1234567.`<br>`Agência: 123 4`<br>`Conta corrente nº1234567-8`<br>`conta poupança no 9876543 2`<br>`Conta corrente 12345-6`<br>`conta 123456789-0`<br>`Conta poupança n° 1234 5`<br>`Operação 123456`<br>`operação 98765`<br>`Operação 1234`<br>`operação 12345678`<br>`Operação 12`<br>`Conta poupança nº 12345.678-9`<br>`Conta corrente no 9876.5432-1`<br>`Conta poupança n° 1234.56789-0`<br>`Conta corrente nº 123.45678-9`<br>`Conta poupança no 12345.6789-0`<br>`CC: nº 12345.678-9`<br>`CC no 9876.5432-1`<br>`CC n° 1234.56789-0`<br>`CC: n. 123.45678-9`<br>`CC nº 12345.6789-0`<br>`C/C: nº 12345.678-9`<br>`C/C no 9876.5432-1`<br>`C/C n° 1234.56789-0`<br>`C/C: n. 123.45678-9`<br>`C/C nº 12345.6789-0`<br>`Op. 12`<br>`op. 123`<br>`Op. 45`<br>`op. 99`<br>`Op. 100`<br>`Banco do Brasil Agência 1234-5 Conta 12345-6`<br>`Itaú agência 9876 conta corrente nº 1234567-8` |
| HORARIO | Representa qualquer informação que indique hora | `HH:MM` (ex: `14:30`)<br>`HH:MM:SS` (ex: `14:30:15`)<br>`HHhMM` (ex: `14h30`)<br>`180` (cento e oitenta) horas<br>`duas horas`<br>`7 às 12h`<br>`50 minutos`<br>`16h às 18h` |
| IDENTIDADE | Número de documento de identidade (RG, CNH, CRM/CREA etc.). Marcar **somente o número**; prefixos (`RG nº`, `CNH:`, `CRM/MG`, `CREA nº`, `cédula de identidade nº`), `2ª via`, `órgão emissor` e `expedida em` ficam **fora** do span. Órgão/UF emissor (`SSP/PB`, `SSDS/PB`, `DETRAN/PB`) → `ORGANIZACAO`; data de expedição → `PERIODO_TEMPO`. Título de eleitor → `CODIGO_IDENTIFICADOR`. | `1234567`<br>`1.234.567`<br>`999999999`<br>`00123456789` |
| IP | Identificadores numéricos atribuídos a dispositivos em redes de computadores, podendo ser no formato IPv4 ou IPv6. Marcar **somente o número**; prefixos (`IP`, `IP:`, `IP nº`, `Endereço de IP:`, `Endereço IP:`) ficam **fora** do span. | `192.168.1.1`<br>`10.0.0.254`<br>`2001:0db8:85a3:0000:0000:8a2e:0370:7334`<br>`fe80::1ff:fe23:4567:890a` |
| MATRICULA | **Qualquer** matrícula: funcional/institucional de servidor, de imóvel (RI), inscrição cadastral imobiliária, nº de porta e demais variantes. Marcar **somente o número/código** (ex.: `100.200.300`, `F000123`); prefixos como `Matrícula nº`, `SIAPE`, `MATR. COMPL.` ficam **fora** do span. ❌ não usar `CODIGO_IDENTIFICADOR`. | `100.200.300`<br>`10020030-0`<br>`100200300`<br>`111.222.333`<br>`F000123`<br>`459` (em `nº 459 de porta`) |
| NUMERO_GENERICO | Numerais **arábicos** ou **cardinais por extenso** que não se enquadram nas outras categorias. Algarismos romanos (`I`, `II`, `V`, `X`, `XIII` etc.) **não** entram — não marcar como número. Se o cardinal por extenso já integrar outro label (`duas horas` → `HORARIO`; `três dias` → `PERIODO_TEMPO`; extenso de dinheiro/porcentagem), prevalece esse label — ❌ não marcar o numeral à parte. | `1`<br>`10`<br>`56`<br>`3.6`<br>`dois`<br>`duas`<br>`três`<br>`vinte e quatro` |
| OAB | Número da Ordem dos Advogados do Brasil. Marcar **somente o número/código** (incluindo letra/seccional se vier **após** o número, ex.: `12345/PB`, `1234-A`); o prefixo institucional (`OAB`, `OAB/PB`, `OAB-PB`) é marcado como `ORGANIZACAO` e conectivos (`nº`, `sob o nº`) ficam **fora** do span. | `12345/PB`<br>`PB12345`<br>`12345B/PB`<br>`1234-A`<br>`12.345`<br>`123.456` |
| PERIODO_TEMPO | Representa qualquer informação que indique data. **Data e dia da semana do mesmo dia = um span.** Inclui deícticos temporais (`ontem`, `hoje`, `amanhã`) quando ancoram evento no tempo. Ver regras detalhadas abaixo. | `01/01/2021`<br>`01/01/21`<br>`25 de dezembro de 2023`<br>`Dia 01/01/2021` (incluir a palavra dia)<br>`Mês de fevereiro`<br>`Ano de 2024`<br>`2023`<br>`Século X`<br>`abril`<br>`5 dias`<br>`ontem`<br>`hoje`<br>`amanhã`<br>`Data: 15 em 15 dias`<br>`de 1/1/2020 até 31/8/2021`<br>`01/01/2020 a 31/10/2020`<br>`de 06.06.2022 a novembro/2024`<br>`01/04/2022 SEXTA-FEIRA`<br>`20/06/2025 (sexta-feira)`<br>`sexta-feira` (sozinho) |
| PIS | Programa de Integração Social (PIS/PASEP/NIT). Marcar **somente o número**; prefixos como `PIS`, `PIS:`, `PIS n.º`, `PIS/PASEP:`, `NIT:` ficam **fora** do span. | `012.34567.89-0`<br>`123.45678.90-1`<br>`12345678901` |
| PORCENTAGEM | Valores percentuais que indicam uma proporção, fração ou taxa em relação a 100 | `10%`<br>`99,9%`<br>`0,5%`<br>`100%`<br>`25,75%`<br>`6%` (seis por cento) |
| TELEFONE | Número de telefone, fax, celular ou ramal (interno), com ou sem DDD. Marcar **somente o número**; prefixos (`Telefone:`, `Fone:`, `WhatsApp:`, `Celular` etc.) ficam **fora** do span. Exceção: `ramal`/`Ramal` permanece no span (`ramal 205`). Ver regras detalhadas abaixo. | Ver seção detalhada abaixo |
| VALOR_MONETARIO | Valores financeiros em reais. Com `R$` ou, sem `R$`, só com contexto monetário. Ver regras detalhadas abaixo. | Ver seção detalhada abaixo |

#### PERIODO_TEMPO — regras detalhadas

Qualquer menção a **data**, **período**, **mês/ano** ou **dia da semana** com valor concreto.

**Data × dia da semana — um span (mesmo dia)**

Quando a data e o dia da semana referem o **mesmo dia** na mesma menção (espaço, vírgula, hífen, parênteses, “do dia”, etc.), marque **um** `PERIODO_TEMPO` contínuo — do início da data (ou do weekday) até o fim do outro. Separadores leves entre os dois **entram** no span.

| Texto | Span |
|-------|------|
| `01/04/2022 SEXTA-FEIRA` | `[01/04/2022 SEXTA-FEIRA]` |
| `20/06/2025 (sexta-feira)` | `[20/06/2025 (sexta-feira)]` |
| `dia 03/10/2025, sexta-feira` | `[dia 03/10/2025, sexta-feira]` |
| `03/12/2025 - quarta-feira` | `[03/12/2025 - quarta-feira]` |
| `sexta-feira, dia 26/09/2025` | `[sexta-feira, dia 26/09/2025]` |
| `quarta-feira do dia 19/11/2025` | `[quarta-feira do dia 19/11/2025]` |
| `domingo (26/10/2025)` | `[domingo (26/10/2025)]` |

Dia da semana **sozinho** (sem data na menção) continua um span: `[SEXTA-FEIRA]`, `[sábado]`.

**Intervalo de dias da semana — um span**

`segunda a sábado`, `segunda a sexta-feira`, `terça a domingo`, etc. → **um** `PERIODO_TEMPO` do primeiro ao último dia. Não marcar só o dia final (`[sábado]`). O `de` preparatório (`sempre de segunda a sábado`) **fica fora** do span.

| Texto | Span |
|-------|------|
| `sempre de segunda a sábado` | `[segunda a sábado]` |
| `horário de segunda a sexta-feira` | `[segunda a sexta-feira]` |
| ❌ | `[sábado]` sozinho quando o texto é `segunda a sábado` |

Não unir weekday de um dia com a data do **dia seguinte** (ex.: linha `07/08/2021 sábado` e linha seguinte `08/08/2021` → não fundir `sábado` com `08/08/2021`).

O prefixo `dia`/`Dia` colado à data numerada **entra** no span (`[Dia 01/01/2021]`, `[dia 22/01/2018]`).

Intervalos de datas (`de 1/1/2020 até 31/8/2021`) já são **um** span.

**Lista de datas distintas — um span por data**

`dias 24/02/2025, 26/02/2025 e 28/05/2025` → **um** `PERIODO_TEMPO` por data (não fundir a lista; não juntar só as primeiras). O prefixo `dias`/`dia` fica só no **primeiro** span; vírgulas e `e` ficam fora.

| Texto | Spans |
|-------|-------|
| `dias 24/02/2025, 26/02/2025 e 28/05/2025` | `[dias 24/02/2025]` · `[26/02/2025]` · `[28/05/2025]` |
| ❌ um span com a lista inteira | |
| ❌ `[dias 24/02/2025, 26/02/2025]` + `[28/05/2025]` | |

**Aproximação + duração — só a duração**

Hedge de aproximação (`aproximadamente`, `cerca de`, `por volta de`, `quase`, `em torno de`, `mais ou menos`) **fica de fora** do span. Marque só a duração (ou o `HORARIO`, se for hora/minuto).

| Texto | Span | Label |
|-------|------|-------|
| `aproximadamente seis meses` | `[seis meses]` | `PERIODO_TEMPO` |
| `cerca de 2 anos` | `[2 anos]` | `PERIODO_TEMPO` |
| `quase 30 dias` | `[30 dias]` | `PERIODO_TEMPO` |
| `aproximadamente 150 horas` | `[150 horas]` | `HORARIO` |

❌ `[aproximadamente]` — não é período.  
❌ `[aproximadamente seis meses]` — o hedge não entra.

**Dias corridos / úteis**

`corridos` / `úteis` (e variantes) **entram** no span com a quantidade, quando houver prazo numerado.

| Texto | Span |
|-------|------|
| `60 dias corridos` | `[60 dias corridos]` |
| `30 dias úteis` | `[30 dias úteis]` |

❌ `[60 dias]` quando o texto traz `60 dias corridos`.

**Sem quantidade** — marque `[dias úteis]` / `[dias corridos]` quando a expressão **ancora o calendário/regime de dias** (modalidade ou frequência), não quando for só título/rótulo de tabela.

| Texto | Span |
|-------|------|
| `praticamente todos os dias úteis` | `[dias úteis]` (`praticamente todos os` fora) |
| `contagem dos prazos… em dias úteis` | `[dias úteis]` |
| `publicações… em dias úteis` | `[dias úteis]` |
| `considerando os dias úteis` | `[dias úteis]` |
| `horas dos dias úteis` | `[dias úteis]` |
| `adicional de 50% (dias úteis)` | `[dias úteis]` (o `50%` é `PORCENTAGEM`) |
| ❌ cabeçalho/lista `DIAS ÚTEIS e SUBSTITUIÇÃO` | não marcar |

**Deícticos temporais (`ontem`, `hoje`, `amanhã`)**

Marque quando a palavra **ancora no tempo** um fato, prazo, protocolo, audiência, despacho, reunião, postagem etc. Colada a data absoluta na mesma menção, preferir **um** span contínuo (`[hoje, 25 de abril de 2024]`, `[19 de maio de 2026 (amanhã)]`, `[data de ontem, 11.05.2022]`).

| ✅ Marcar | ❌ Não marcar |
|----------|--------------|
| `expediente de ontem`, `protocolado hoje`, `na data de hoje`, `tarde/manhã de hoje`, `Hoje, às 11h48…`, `a partir de ontem, 07/07/2025`, `termina amanhã`, `depôs hoje` | Metáfora / urgência: `mandar embora para ontem` |
| | “Nowadays”: `hoje em dia`, `valores hoje praticados`, `o Tribunal possui hoje links…` |
| | Cotação / estado: `o dólar hoje é…`, `embora hoje se declare…` |
| | Retórica sem data: `para que não se alegue amanhã falta de…` |

#### CNPJ — regras detalhadas

Cadastro Nacional de Pessoa Jurídica (14 dígitos: raiz + ordem + DV). Forma canônica `AA.BBB.BBB/CCCC-DD` ou bloco de 14 dígitos. Legado `CGC` / `CGC/MF` conta como CNPJ.

**Princípio do prefixo**

Marcar **somente o número**. Siglas (`CNPJ`, `CNPJ:`, `CNPJ/MF`, `CGC`, `CGC/MF`, `CNPJ/CEI`, `CPF/CNPJ`), conectivos (`nº`, `sob o nº`, `de número`), `Inscrição:` e o nome oficial (`Cadastro Nacional de Pessoa(s) Jurídica(s)`) funcionam como **contexto** (`O`) e ficam **fora** do span.

**Contexto que autoriza marcar (mas fica fora do span)**

- Siglas / rótulos curtos antes do número: `CNPJ`, `CNPJ:`, `CNPJ/MF`, `CGC`, `CGC/MF`, `CNPJ/CEI` (quando o número for CNPJ), `MEI`, `Inscrição:` (**somente** se o número for padrão CNPJ)
- Compostos de rótulo: `CPF/CNPJ`, `CNPJ/CPF`, `CNPJ/MF/CPF` (o número define o label — ver compostos abaixo)
- Variantes de numeração coladas ao rótulo: `nº`, `n.º`, `n°`, `sob o nº`, `sob nº`, `de número`
- Nome oficial: `Cadastro Nacional de Pessoa Jurídica`, `Cadastro Nacional de Pessoas Jurídicas`

**Não marcar**

- Menção conceitual sem número: `CNPJ válido`, `CNPJ da Secretaria…`, `CNPJ (matriz ou filial) distinto…`
- Nome de documento/comprovante sem número: `Comprovante de Inscrição e de Situação Cadastral…` (se houver número, marcar **só o número**)
- `Inscrição:` de CRF, FGTS ou outro documento cujo número **não** é padrão CNPJ

**Sem rótulo CNPJ/CGC**

Número sozinho **pode e deve** ser marcado quando for inequívoco:

- Formatado clássico `AA.BBB.BBB/CCCC-DD`
- Bloco de exatamente 14 dígitos

**Não marcar** sem rótulo quando for: 8–13 dígitos soltos, ~20 dígitos (processo PJe), UG (`080005`), código de barras, trecho de URL ou nome de arquivo sem contexto de CNPJ.

**Um span**

| Texto | Span |
|-------|------|
| `12.345.678/0001-95` | `[12.345.678/0001-95]` |
| `12345678000134` | `[12345678000134]` |
| `CNPJ: 11.111.111/0001-11` | `[11.111.111/0001-11]` |
| `CNPJ/MF sob o n.º 22.222.222/0001-22` | `[22.222.222/0001-22]` |
| `CGC de número 33.333.333/0001-33` | `[33.333.333/0001-33]` |
| `Cadastro Nacional de Pessoas Jurídicas sob nº 33.333.333/0002-14` | `[33.333.333/0002-14]` |
| `CNPJ sob o nº 44.444.444/0001- 44` (OCR com espaço) | `[44.444.444/0001- 44]` (um span se os 14 dígitos forem recuperáveis) |
| `CNPJ nº 12.345.678` (raiz incompleta, com prefixo) | `[12.345.678]` |

**Dois ou mais spans**

| Texto | Spans |
|-------|-------|
| `55.555.555/0001-55 - 55555555000155` | `[55.555.555/0001-55]` e `[55555555000155]` |
| `CNPJ 11.111.111/0001-11 e 22.222.222/0001-22` | `[11.111.111/0001-11]` e `[22.222.222/0001-22]` |

**Critério de split**

1. Outro CNPJ completo (formatado ou 14 dígitos) → novo span.
2. Formatado e 14 dígitos lado a lado (mesmo estabelecimento) → **dois** spans (não um span com 28 dígitos).

**Compostos `CPF/CNPJ`, `CNPJ/CPF`, `CNPJ/MF/CPF`**

O prefixo composto fica **fora** do span. O **número** define o label:

- 14 dígitos / padrão CNPJ → `CNPJ`
- 11 dígitos / padrão CPF → `CPF`
- `CNPF` + 11 dígitos (typo) → `CPF`, não `CNPJ`

**OCR**

- Rótulo tipográfico (`CPNJ`, `GNPJ`, `CNP)`) fica **fora** do span; o número é marcado como `CNPJ`.
- Espaço ou quebra de linha no meio do número: um span se 14 dígitos forem recuperáveis.
- Número incompleto **com** prefixo que nomeia o tipo (`CNPJ nº 12.345.678`, só a raiz): **marcar** somente o número presente no texto (`[12.345.678]`). Sem prefixo e sem 14 dígitos / formatado clássico → não marcar.

**Não marcar**

- Conceitual sem número (`CNPJ válido…`)
- Processo PJe / identificador processual (~20 dígitos)
- UG / gestão (`080005 / 00001`)
- Código sindical ou outro código de 14 dígitos **sem** ser CNPJ no contexto
- Span só com a palavra `Código`
- CPF puro (11 dígitos / formato CPF)

| Texto | Decisão |
|-------|---------|
| `CNPJ válido, endereço físico ou canal de atendimento` | ❌ não marcar |
| `Comprovante … Situação Cadastral … 66.666.666/0001-66` | `[66.666.666/0001-66]` |
| `00012345620235000001` (processo) | ❌ não marcar como CNPJ |
| `CNPF/MF sob o nº 123.456.789-00` | `CPF`, não `CNPJ` |

#### CODIGO_IDENTIFICADOR — regras detalhadas

Qualquer sequência que funcione como **código de identificação de algo** (documento, processo, protocolo, unidade administrativa, classificação, ticket, anexo referenciado, autenticidade digital etc.).

**Princípio**

1. Se for **claramente um código para algo** → marcar.  
2. Se houver **prefixo** que nomeia o tipo/sistema (`PROAD`, `Processo nº`, `UG:`, `Ofício`, `código CRC`, `doc.`) → o prefixo **entra no span**.  
3. Se já existir label mais específico (CPF, CNPJ, OAB, matrícula, identidade, legislação) → **não** usar `CODIGO_IDENTIFICADOR`.

**O que entra (inclusão)**

**A) Processos e protocolos**

- Número CNJ/PJe: `0001234-56.2025.5.00.0001`, `PROCESSO Nº: 0001234-56.2023.5.02.0001`, `TRT- 2 00012345620235000002 SP`
- PROAD / SEI / protocolo interno: `PROAD 00001/2023`, `PROAD n.º 00002/2025`, `SEI 0000001/2024-00`, `Processo SEI 00002/2023`
- Processo administrativo / ordinário numerado: `Ordinário 00001/23`, `processo 0003/2026`
- Prefixo curto de recurso/feito colado ao número: `Recursos 00012345620234000001`, `RECURSO INOMINADO CÍVEL / SP 0001234-56.2020.4.00.0001` — o hífen separador antes do prefixo (`TRF-5 - Recursos…`) fica **fora** do span

**B) Documentos e atos numerados**

- `Contrato nº 43/2023`, `Contrato TRT n.º 17/2021`
- `Ofício Circular (CSJT) n. 44/2024`, `OFÍCIO CIRCULAR TST.GP Nº726`, `Petição nº 789/2024`
- Ofício **com** sufixo de unidade após hífen (`…/AAAA-VT01`, `…/AAAA-VT02` etc.): **dois** spans — o documento numerado é `CODIGO_IDENTIFICADOR`; a sigla da unidade/vara é `ORGANIZACAO`. O hífen separador fica **fora** dos dois. Ex.: `OFÍCIO Nº 007/2024-VT01` → `[OFÍCIO Nº 007/2024]` (`CODIGO_IDENTIFICADOR`) · `[VT01]` (`ORGANIZACAO`)
- `Ata de Registro de Preços n° 03/2024`
- Pregão / licitação **com número**: `Pregão Eletrônico nº 02/2023`, `Pregão Eletrônico Nº 23/2020`
- Referência a anexo/peça no autos: `doc. 01`, `DOC 6`, `doc.3` (o `doc.` é prefixo)

**C) Unidades, tickets e sequenciais**

- `UG : 080005`, `UG/UASG: 80005`, `080005` (quando for UG/UASG no contexto)
- Função/cargo comissionado: `FC-05`, `FC-01`, `CJ-01`, `CJ 01` — **um** span completo (não `[FC]`/`[C]`/`[-]` isolados)
- `Jira PROJ-00001`, `sequencial 006`, `Seq. 13`, `#0000001`, `Nº 0000001`
- Título de eleitor: `TIT. ELEITOR: 000000000001`, `Título de Eleitor Número: 000000000002` (código de inscrição; prefixo no span)
- Senha / código de acesso numerado: `Senha de acesso: 000000`, `ID da reunião: 000 0000 0000`

**D) Códigos de classificação / domínio**

- Natureza / elemento de despesa: `Natureza de Despesa 339037`, `Natureza da Despesa / Elemento: 449052`
- Célula orçamentária (bloco de códigos): `Célula Orçamentária 1 167986 1000000000 339036 80043`
- Amparo / modalidade em tabela: `Amparo Legal 174`, `Amparo Legal 126`, `PREGAO 1` (código de célula/tipo na planilha)
- CNAE / código sindical (quando não forem outro label): `CNAE 8011-1/01`, `Código Sindical …`
- Espécie de benefício INSS: `B91`, `código B91` (o prefixo `código` entra no span; `espécie`/`benefício`/`modalidade` ficam fora). Não confundir com CID colado (`CID-10B91` → `DADO_SAUDE_VIDA_SEXUAL`)

**E) Autenticidade / verificação**

- `código verificador 0000001`, `código CRC AAAA0000`, `Código Validação: Exemplo123…`
- Variantes com versão de documento SEI: `0000001v1` (código do artefato)

**Prefixo no span**

| Entra no span (colado ao código) | Não é obrigatório no span |
|----------------------------------|---------------------------|
| `PROAD`, `PROAD n.º`, `SEI`, `Processo nº`, `Ofício… nº`, `Contrato nº`, `UG:`, `UG/UASG:`, `doc.`, `DOC`, `código verificador`, `código CRC`, `Código Validação:`, `Jira`, `Natureza de Despesa`, `Amparo Legal`, `Célula Orçamentária`, `CNAE`, `Pregão Eletrônico nº`, `Senha de acesso:`, `TIT. ELEITOR:`, `ID da reunião:` | Frases longas descritivas (“conforme o processo em epígrafe”, “juntado aos autos”) — marque só o código (+ prefixo curto) |

Número CNJ **sem** a palavra “processo” → ✅ marcar o número (formato já identifica).

**O que não entra (exclusão)**

| ❌ Não marcar como CI | Motivo / destino |
|----------------------|------------------|
| CPF, CNPJ/CGC, OAB, PIS, CTPS, CEP | Labels próprios |
| RG, CNH, CRM/CREA etc. | → `IDENTIDADE` |
| Título de eleitor / `TIT. ELEITOR:` | ✅ **CI** (código de inscrição eleitoral; prefixo entra no span) — não usar `IDENTIDADE` |
| Qualquer **matrícula** (funcional/institucional, de imóvel/RI, inscrição cadastral imobiliária, nº de porta) | → `MATRICULA` — ❌ não CI |
| **Portaria**, lei, decreto, resolução, súmula numerados | → **`LEGISLACAO`** / `JURISPRUDENCIA` — Portaria **não** é CI |
| Valor em reais, percentual, horário, data isolada | → `VALOR_MONETARIO` / `PORCENTAGEM` / `HORARIO` / `PERIODO_TEMPO` |
| Contagem ou ordinal sem ser código (`página 3`, “item 2”, adicional noturno `7.179349444`) | → `NUMERO_GENERICO` |
| **Fragmento** de código maior (dígito no meio de CNPJ/CPF/CNJ/SKU/código de barras) | ❌ — marque o **código completo** (ou o label certo), não o pedaço |
| Dígito solto sem prefixo e sem formato (`04` sozinho) | Preferir span com prefixo (`DOCS. 02 a 04`, `POP 014`, `5/2023`) ou `NUMERO_GENERICO` |
| IP, URL | → `IP` / `URL` |

**CI × número (dígito curto / boleto)**

| Texto | Decisão |
|-------|---------|
| `DOCS. 02 a 04` | ✅ CI (um span coeso ou cada `doc. N`) |
| `POP 014` e `128` | ✅ CI — não marcar só `01` no meio de `014` |
| `Notas Técnicas nºs 5/2023, 6/2023` | ✅ CI em cada `5/2023`, `6/2023` (não só o `5`) |
| `boletos nº 00000.00000 00000.000000 …` | ✅ CI (nosso número / identificador do boleto) |
| `R$9750.0000` / `50.00001` em valor ofertado | ❌ CI · ✅ `NUMERO_GENERICO` ou `VALOR_MONETARIO` |
| `Portaria Nº 123/2024` | ❌ CI · ✅ `LEGISLACAO` |
| `D03.02.4.2.0.3` (código clínico) | ✅ CI o código **inteiro** — não os dígitos `0`/`1` isolados |

**Fronteiras com outros labels**

| Situação | Label |
|----------|--------|
| `Lei 10.520/2002` / `Portaria Nº 123/2024` ao lado de `Amparo Legal 126` | **LEGISLACAO** na lei/portaria; CI no amparo/pregão-código |
| `Título de Eleitor Número: 045…` / `TIT. ELEITOR: 000…` | **CI** (código; prefixo no span) — não `IDENTIDADE` |
| `CBO: 4141-05` / `CBO 5165-05` (Classificação Brasileira de Ocupações) | **CI** (código de classificação + prefixo) — ❌ não `IDENTIDADE` |
| `CNPJ: 22.222.222/0001-22` e `UG: 80005` na mesma ficha | CNPJ + CI (dois spans) |
| Qualquer matrícula (`Matrícula N.º 111.222.333`, RI, censo imobiliário, nº de porta) | **MATRICULA** — ❌ não CI |
| Número ambíguo curto com rótulo `Nº` de ofício/contrato/processo | **CI** (o rótulo do documento decide) |
| Número ambíguo sem rótulo e sem formato CNJ/SEI/PROAD | `NUMERO_GENERICO` (ou não marcar) |
| `OFÍCIO Nº 007/2024-VT01` (e variantes `Ofício nº …/AAAA-VTnn`) | **CI** em `[OFÍCIO Nº 007/2024]` · **ORGANIZACAO** em `[VT01]` · hífen fora · ❌ não um único CI engolindo a unidade · ❌ não deixar `VT01` sem label |

**Um span × vários**

| Texto | Spans |
|-------|-------|
| `OFÍCIO Nº 007/2024-VT01` | `[OFÍCIO Nº 007/2024]` (`CODIGO_IDENTIFICADOR`) · `[VT01]` (`ORGANIZACAO`) |
| `código verificador 0000001 e o código CRC AAAA0000` | `[código verificador 0000001]` e `[código CRC AAAA0000]` |
| `PROAD 00001/2023` repetido depois só `00001/2023` | dois spans se forem menções distintas |
| `SEI 0000001/2024-00` e na linha seguinte `0000001/2024-00` | dois spans (cada ocorrência) |
| Célula orçamentária (uma linha de códigos) | **um** span coeso do bloco |
| `doc. 01` e `doc. 02` | dois spans |

Não colar CRC + número SEI no mesmo span só porque estão na mesma frase (`código CRC X . 0000003/2024-00` → CRC num span; SEI/nº noutro, se ambos forem códigos).

**Formato e OCR**

- Espaço/`\n` no meio do código: um span se o código continuar recuperável.
- Prefixo presente + número truncado: marcar prefixo + o que houver (`PROAD n.º 00002`).
- Sem prefixo e sem formato reconhecível → não forçar CI.

**Exemplos narrativos**

- `0001234-56.2025.5.00.0001` → ✅  
- `PROAD 00001/2023` / `SEI 0000001/2024-00` → ✅ (prefixo dentro)  
- `Ofício Circular (CSJT) n. 44/2024` → ✅  
- `UG : 080005` → ✅  
- `doc. 01` (procuração anexa) → ✅  
- `código verificador 0000001` + `código CRC AAAA0000` → ✅ ambos  
- `Natureza de Despesa 339037` / `Amparo Legal 174` → ✅  
- `Pregão Eletrônico nº 02/2023` → ✅  
- `Jira PROJ-00001` → ✅  
- `Senha de acesso: 000000` → ✅  
- `Imóvel urbano de nº 459 de porta` / matrícula ou inscrição imobiliária → ❌ CI · ✅ `MATRICULA`  
- `TIT. ELEITOR: 000000000001` → ✅ CI (não `IDENTIDADE`)  
- `Portaria Nº 123/2024` → ❌ CI · ✅ `LEGISLACAO`  
- `DOCS. 02 a 04` / `5/2023` (nota técnica) / `00000.000000` (boleto) → ✅ CI  
- `7.179349444` (total de adicional) / `9750.0000` (valor ofertado) → ❌ CI · ✅ `NUMERO_GENERICO`  
- `CNPJ 22.222.222/0001-22` → ❌ CI · ✅ `CNPJ`

#### TELEFONE — regras detalhadas

Número de telefone, fax, celular ou **ramal** (interno), com ou sem DDD.

Marcar **somente o número** (incluindo DDI `+55` e código de operadora `0xx83`). Prefixos de tipo ou canal (`Telefone:`, `Telefones:`, `Fone:`, `Fones:`, `Fax:`, `Tel.`, `Mobile:`, `Pbx:`, `Celular`, `WhatsApp:`, frases descritivas e dono/setor) ficam **fora** do span como contexto.

**Única exceção:** para **ramal** (`ramal 205`, `Ramal 3043 7414`), a palavra `ramal` **entra no span**, pois 3–4 dígitos isolados são ambíguos com `NUMERO_GENERICO`.

**Não entra no span**

- Prefixos de tipo/canal: `Telefone:`, `Telefones:`, `Fone:`, `Fax:`, `Tel.`, `Mobile:`, `Pbx:`, `Celular:`, `WhatsApp:`
- Frase descritiva: `Telefone para contato:`, `Contato de WhatsApp:`, `contato telefônico n°`, `telefone número`, `telefone celular`
- Dono/setor antes do número: `Telefone do SESMT (83)…`, `Telefone do RH: (83)…` → span só o número; o setor (`SESMT`, `CAPS`, `PAE`…) pode ser `ORGANIZACAO` à parte
- Lixo de OCR/UI no fim: `(T)`, `(Fix) Wapp`, o sufixo `(WhatsApp)` ou `(telefone/WhatsApp)` depois do número

**Um span**

| Texto | Span |
|-------|------|
| `(11) 91234-5678` | `[(11) 91234-5678]` |
| `1191234-5678` | `[1191234-5678]` |
| `Telefone: (81) 0000-0000` | `[(81) 0000-0000]` |
| `Fone: (83) 0000-0001 / 0002` | `[(83) 0000-0001 / 0002]` |
| `ramal 205` | `[ramal 205]` |
| `Ramal 3043 7414` | `[Ramal 3043 7414]` |

Extensão de 3 a 5 dígitos após `/` na mesma linha permanece no **mesmo** span. `0002` sozinho sem prefixo/contexto de ramal/telefone não é TELEFONE.

`Ramal` + dois grupos só com espaço → **um span**. Dois ramais só com separador explícito (`ramal 3043 / 7414`, `ramais 3043 e 7414`).

**Dois ou mais spans**

| Texto | Spans |
|-------|-------|
| `Telefones: (83) 0000-0000,, (83) 0000-0001` | `[(83) 0000-0000]` e `[(83) 0000-0001]` |
| `telefone (85) 99999-8888, ramal 123` | `[(85) 99999-8888]` e `[ramal 123]` |

**Critério de split**

1. Outro número **com DDD** → novo span.
2. `ramal` + número depois de um telefone completo → novo span.
3. Extensão curta (3–5 dígitos) após `/` → mesmo span.
4. Dois grupos após `Ramal` separados só por espaço → mesmo span.

#### VALOR_MONETARIO — regras detalhadas

Valores financeiros em reais (R$).

**Com `R$` (ou equivalente)**

- Marcar o valor incluindo o `R$` quando estiver imediatamente antes do número.
- Extenso contíguo entra no span: `R$ 10.028,02 (dez mil, vinte e oito reais e dois centavos)`.
- Se o OCR partir o parêntese do extenso, marcar só `R$` + número (não meia frase).
- OCR com `R$` duplicado (`R$\nR$ 1.621,41`, `R$ R$ 0,00`, `R$\nR$\nR$\n69,93`): use só o **último** `R$` colado ao número — ❌ não incluir `R$` órfãos anteriores.

Exemplos: `R$ 1.000,00`, `R$1000,00`, `R$ 0,99`, `R$ 8,37`.

**Sem `R$` — só com contexto monetário**

Número no formato de valor (`1.000,00`, `21,61`, `0,99`, `0,00`) **pode e deve** ser marcado quando o contexto indicar dinheiro. O `R$` muitas vezes não aparece no texto; a decisão é pelo entorno.

Contexto que autoriza marcar (exemplos):

- salário, vencimento, custas, condenação, indenização, honorários, FGTS, parcela, crédito, débito
- “no valor de”, “quantia de”, “importe de”, “pagará”, “fixado em”
- coluna / rubrica / tabela de liquidação ou de valores (ex.: coluna “Valor (R$)”)
- `0,00` em extrato, resumo de valores ou rubrica zerada

Contexto que **não** autoriza marcar (mesmo formato numérico):

- quantidade física: litros, metros, kg, horas, alunos, eventos
- consumo, medição, contagem (“Diesel: 1.669,53 litros”)

| Texto | Span |
|-------|------|
| `pagará … a quantia de R$ 2.000,00` | `[R$ 2.000,00]` |
| `custas no importe de 21,61` | `[21,61]` |
| `Valor (R$) … 858,76` (célula de tabela de cálculo) | `[858,76]` |
| `R$ 10.028,02 (dez mil, vinte e oito reais e dois centavos)` | span com número + extenso |
| `R$\nR$ 1.621,41 (hum mil, … centavos)` | `[R$ 1.621,41 (hum mil, … centavos)]` — sem o 1º `R$` |
| `Diesel: 1.669,53 litros` | ❌ não marcar |
| `Gasolina: 7.701,86 litros` | ❌ não marcar |

**Não marcar**

- Inteiro isolado sem contexto monetário (`3`, `0` sozinhos)
- Porcentagem (`50%` → `PORCENTAGEM`)

### 2.3 Dados Sensíveis LGPD

#### Regra 1 — A Regra do Vínculo: Distinguindo Suporte/Conceito de Conteúdo Pessoal

**Princípio Fundamental:** O dado só é considerado sensível se descrever a realidade de uma pessoa específica.

- Se o termo refere-se a um objeto físico/digital (documento) ou a um tema abstrato sem vínculo pessoal, **NÃO MARQUE**.
- Se o termo, mesmo que genérico, substitui o dado específico e confirma uma condição ou comportamento do indivíduo, **MARQUE**.

Aplique o **Teste do Vínculo**: *"Este termo é apenas o nome de um papel/direito ou está descrevendo a vida de alguém?"*

##### 1. NÃO ROTULAR: Suportes e Conceitos Genéricos (O "Container" Desvinculado)

Não marque nomes de documentos, sistemas ou categorias sociais quando citados como objetos administrativos, meios de prova ou temas institucionais. O dado sensível é o conteúdo (a doença, a crença), não o papel que o carrega.

**O Suporte Físico/Administrativo**

- ❌ O Prontuário / O Relatório (Refere-se ao documento)
- ❌ A empresa exige atestado para abono de faltas. (Regra geral, não descreve uma doença específica)
- ❌ Verificar no prontuário ou na ficha de admissão. (Instrução administrativa)
- (Nota: Se o texto for "Atestado de Esquizofrenia", marque apenas `[Esquizofrenia]`)

**Conceitos, Direitos e Categorias Abstratas**

- ❌ A Constituição garante a liberdade de expressão. (Conceito jurídico)
- ❌ O debate abordou temas como desigualdade racial e cotas. (Tema social)
- ❌ A empresa promoveu palestra sobre fé e diversidade. (Assunto genérico)

##### 2. DEVEM SER ROTULADAS: Meta-Marcação e Inferência (O Conteúdo Vinculado)

**Exceção à Regra de Abstração:** Termos genéricos, descrições de hábitos ou menções abstratas deixam de ser "conceitos" e tornam-se Dados Pessoais Sensíveis quando estão vinculados a uma pessoa específica e confirmam sua condição ou comportamento privado.

O objetivo é evitar que o dado sensível seja deduzido pelo contexto (anonimização por inferência).

**Vínculo com a Pessoa (Confirmação da existência do dado)**

- ❌ devido à sua `condição de saúde` **sem** qualificador nem valor (meta nua — insuficiente)
- ✅ comprovação de sua `[condição de saúde debilitada]` / `[condição de saúde precária]` (qualificador colado — gravidade/tipo entra no mesmo span)
- ✅ o funcionário solicitou afastamento para `[tratamento médico]` (cuidado do titular — marcar)
- ❌ a empresa revisou a `política de tratamento médico` (procedimento institucional — não marcar)
- ❌ `avaliação das condições de saúde do Reclamante` / designação de perito / exame pedido sem achado (ato/procedimento — não marcar)
- ✅ discriminado por sua `[convicção religiosa]` (A frase confirma que a pessoa possui uma fé específica. Marcar)
- ✅ comprovada a `[filiação partidária]` (Confirma o vínculo político do titular. Marcar)
- ❌ `controles internos de filiação` / lista LGPD (procedimento/tema — não marcar)
- ✅ apresentou `[histórico de saúde]` complexo (Descreve a biografia clínica do titular. Marcar)

##### Meta × Valor (regra única para todas as entidades sensíveis)

Há dois tipos de span válidos. Não confundir “rótulo/categoria” com “valor concreto”.

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| **Valor concreto** (com vínculo) | ✅ Marcar sempre | `[diabetes]`, `[homossexual]`, `[O+]`, `[CID F32.1]`, `[Candomblé]` |
| **Rótulo/categoria com vínculo** que **afirma** atributo/cuidado **e** traz qualificador, valor colado, discriminação explícita ou cuidado solicitado/recebido | ✅ Meta-marcação | `sua [condição de saúde precária]`; `sua [orientação sexual]` (em “discriminado por…”); `uso do [nome social]`; `sua [convicção religiosa]`; `solicitou afastamento para [tratamento médico]` |
| **Meta nua de saúde** (`sua condição de saúde` / `suas condições de saúde` **sem** qualificador nem doença/valor) | ❌ Não marcar | `devido à sua condição de saúde`; `discriminado por sua condição de saúde` **sem** precária/debilitada/doença nomeada |
| **Rótulo/categoria sem vínculo** (tema, palestra, campo vazio) **ou só procedimento/política/avaliação/perícia/exame pedido** | ❌ Não marcar | palestra sobre orientação sexual; `avaliação das condições de saúde do Reclamante`; `política de tratamento médico da empresa`; `controles internos de filiação` |
| **Rótulo e valor na prosa com separador** (verbo, preposição ou vírgula entre eles, com vínculo) | ✅ **Dois spans** (rótulo **e** valor) | `sua [orientação sexual], declarando-se [bissexual]`; `sua [religião] é o [Candomblé]`; `[identidade de gênero] como [mulher trans]` |
| **Rótulo + valor colados na prosa** (sem separador no meio, com vínculo) | ✅ **Um span único** (sintagma contínuo) | `[identidade de gênero feminina]`; `[identidade de gênero não binária]`; `[orientação sexual homossexual]` |
| **Formulário `Campo: Valor`** (rótulo é nome do campo) | ✅ **Somente o valor** | `Orientação Sexual:\n[Heterossexual]`; `Religião: [Católica]`; `Tipo Sanguíneo/Fator RH:[O+]` |
| **Exceção — nome social** (valor é nome de pessoa) | ✅ **Dois spans**, labels distintas | `utiliza o nome social Caio` → `[nome social]` (`DADO_SAUDE_VIDA_SEXUAL`) e `[Caio]` (`NOME_PESSOA`) |

**Teste da meta (vale para os 4 rótulos LGPD):** marque a meta **somente** se o texto **afirma atributo ou cuidado do titular**. Possessivo/`sua`/`dele` sozinho **não basta**. Tampouco basta quando o sintagma nomeia política, benefício, programa, procedimento, **avaliação, perícia ou exame pedido**. Para **`condição(ões) de saúde`**, exige-se ainda **qualificador** (`precária`, `debilitada`, `crônica`, `mental`…) **ou** valor/doença na mesma menção (prosa meta+valor) — meta nua ❌.

| ✅ Meta (atributo/cuidado do titular) | ❌ Não é meta (ato/política/procedimento/meta nua) |
|--------------------------------------|-------------------------------------------|
| `solicitou afastamento para [tratamento médico]` | `política de tratamento médico da empresa` |
| `sua [condição de saúde precária]` / `[condição de saúde debilitada]` | `sua condição de saúde` (sem qualificador); `avaliação das condições de saúde do Reclamante` |
| `discriminado por sua [religião]` / `sua [convicção religiosa]` | palestra sobre religião; campo `Religião:` vazio |
| `registro de sua [filiação]` / `sua [filiação partidária]` | `controles internos de filiação`; lista LGPD |
| `ofensas sobre sua [origem racial]` | “dado pessoal sobre origem racial…” (tema normativo) |

**Por quê dois spans quando há separador na prosa:** a redação só do valor deixa no texto `sua orientação sexual, declarando-se ████` — a meta continua visível. O rótulo com vínculo confirma *que* a pessoa tem o atributo; o valor diz *qual*. Os dois vazam, e permanecem em spans distintos quando há palavra/pontuação entre eles (ex.: `orientação sexual, declarando-se bissexual`, `identidade de gênero como mulher trans`). Quando vêm **colados** sem separador (`identidade de gênero feminina`, `orientação sexual homossexual`), formam um único span contínuo para evitar quebra artificial de fronteira BIO.

**Por quê só o valor na ficha:** `Orientação Sexual:` / `Religião:` / `RAÇA/COR:` são nome de campo (container), não dado da pessoa. Campo vazio continua ❌.

**Nome social é exceção:** o valor vai para `NOME_PESSOA`, não para `DADO_SAUDE_VIDA_SEXUAL`. Sem a meta `[nome social]`, some o eixo de identidade de gênero. Marque os dois (offsets distintos; nunca o mesmo intervalo com duas labels).

#### Regra 2 — A Regra do Vínculo (Span Mínimo e Vínculo Explícito)

O vínculo pessoal é o que transforma uma informação em dado pessoal sensível. Sem vínculo com pessoa, não há dado sensível.

##### Sub-Regra 2a — Vínculo com PESSOA (Nome Próprio ou Identificação Explícita)

- ✅ Maria tem câncer. → `[câncer]` (DADO_SAUDE_VIDA_SEXUAL)
- ✅ Maurício é negro. → `[negro]` (ORIGEM_RACIAL_ETNICA)
- ✅ Ana é filiada ao PT. → `[filiada ao PT]` (OPINIAO_POLITICA)
- ✅ Laura era praticante do Espiritismo. → `[Espiritismo]` (CONVICCAO_RELIGIOSA — `praticante` e `adepto(a)` ficam **fora** do span; já `membro [ativo]`, `filiado(a)`, `filiação`, `frequentador(a)` e `integrante` **entram** no span junto da instituição/igreja/partido/sindicato)

##### Sub-Regra 2b — Vínculo sem PESSOA (Pronome, Função, Papel ou Grupo)

Aplica a tabela **Meta × Valor** acima.

- ❌ palestra sobre religião / campo “religião” do formulário sem dado da pessoa → não marcar (rótulo sem vínculo)
- ✅ discriminado por sua `[religião]` / sua `[orientação sexual]` → meta-marcação (rótulo com vínculo; valor ausente)
- ✅ religião do funcionário é o Candomblé → `[religião]` e `[Candomblé]` (prosa: rótulo **e** valor)
- ✅ `Religião: Candomblé` (ficha) → `[Candomblé]` (só o valor)
- ✅ a funcionária sofre de enxaqueca → `[enxaqueca]` (valor concreto)

##### Sub-Regra 2c — Distância Máxima do Vínculo

O dado sensível deve estar na mesma sentença ou oração do vínculo pessoal.

- ✅ O reclamado foi chamado de macumbeiro. → `[macumbeiro]` (CONVICCAO_RELIGIOSA)

#### Regra 3 — A Regra do Padrão (Span Contextual para Ambiguidade ou Ação)

Usada para entidades que precisam de contexto para não serem confundidas com termos comuns.

**(A) Ambiguidade Semântica**

Aplicável a entidades cujo termo isolado pode ser genérico. Marcar o span contextual completo apenas se necessário para desambiguar.

- ✅ mulher negra → `[negra]` (ORIGEM_RACIAL_ETNICA) — `mulher`/`homem`/`pessoa` (gênero ou papel) ficam **fora** do span; o atributo racial/étnico é só a cor/raça/etnia
- ✅ fé na umbanda → `[fé na umbanda]` (CONVICCAO_RELIGIOSA)
- ❌ liberdade religiosa → conceito abstrato, não dado pessoal

#### Regra 4 — A Regra da Crença (Específica para CONVICCAO_RELIGIOSA)

Representa a crença, fé, descrença ou sistema espiritual de uma pessoa ou filiação a instituição religiosa. Detalhamento operacional: ver **CONVICCAO_RELIGIOSA — regras detalhadas**.

**1. Vínculo Pessoal Obrigatório:** Marque apenas se a crença estiver associada a uma pessoa.

- ❌ A empresa promoveu palestra sobre fé.
- ✅ O reclamante foi alvo de piadas por sua `[fé na umbanda]`.

**2. Prioridade ao Específico (Meta × Valor):**

Termos genéricos e práticas (`dízimo`, `culto`, `missa`, `reza`, `rituais`) com vínculo pessoal ✅. Vale a tabela **Meta × Valor**: rótulo sozinho com vínculo ✅; prosa com rótulo + valor → **os dois**; ficha `Campo: Valor` → **só o valor**.

- ✅ `[contribuía com o dízimo]` e `[cultos]` (práticas com vínculo; adjetivos/advérbios de periodicidade como `semanais`, `diárias`, `dominical` ficam fora)
- ✅ comprometimento com a `[fé]` e suas `[práticas religiosas]` — meta **sem** valor concreto no trecho
- ✅ discriminado por sua `[convicção religiosa]` (meta; valor ausente)
- ✅ `sua fé, sendo ele umbandista` → `[fé]` e `[umbandista]` (prosa: os dois)
- ✅ `Religião: ateu` (ficha) → `[ateu]`
- ✅ `[fé evangélica]` / `[espírita kardecista]` / `[católica praticante]` / `[praticante do espiritismo]` / `[devota da Umbanda]` / `[membro da Igreja Presbiteriana]` (compostos com `praticante`, `devoto(a)` ou `membro` formam **um** span; já termos genéricos como `adepto(a) de` ou `seguidor(a) de` ficam **fora** do span)

**Sobre `fé` isolado:** não é proibido por ser a palavra “fé”. É ❌ se for tema/palestra/sem vínculo; ✅ meta se `sua/dele` confirma atributo. Se na prosa houver valor (`umbandista`), marque **os dois** (`[fé]` e `[umbandista]`), salvo composto já específico (`[fé evangélica]`).

**3. Termos correlatos ou pejorativos:**

- ✅ `[macumbeiro]`, `[crente]`, `[obsessão religiosa]` quando atribuem crença à pessoa
- ❌ gíria/expressão sem alvo de fé (`isso é macumba`) — ver regras detalhadas

**4. Descrença também é dado sensível:**

- ✅ `[ateu]`, `[agnóstico]`, `[sem religião]`

---

| Entidade | Descrição | Exemplos / Critérios |
|----------|-----------|----------------------|
| CONVICCAO_RELIGIOSA | Crença, fé, descrença, prática ou filiação religiosa/espiritual de pessoa específica. Vale **Meta × Valor**. Não marcar lista LGPD, endereço/topônimo, palestra nem voto político (mesmo com “valores cristãos”). Ver regras detalhadas. | Ver seção detalhada abaixo |
| DADO_SAUDE_VIDA_SEXUAL | **Escopo (um só rótulo):** saúde física/mental **e** vida sexual, orientação sexual, identidade de gênero e meta de nome social de pessoa específica. Não é “estilo de vida” genérico (só vício/dependência com vínculo). Exclusões duras mesmo com pessoa perto: afastamento/licença sozinhos, razões/recomendações/orientação médica sozinhas, bem-estar/saúde/estresse isolados, plano de saúde, nome de documento. Vale **Meta × Valor** e regras detalhadas. | Ver seção detalhada abaixo |
| OPINIAO_POLITICA | Posicionamento político **ou** filiação política/sindical/a movimento social de pessoa específica. Inclui voto, militância, pejorativos políticos e filiação a partido/sindicato/movimento. Não é CIPA, previdência nem crítica só à gestão interna da empresa. Vale **Meta × Valor**. Ver regras detalhadas. | Ver seção detalhada abaixo |
| ORIGEM_RACIAL_ETNICA | Cor/raça, etnia, povo ou ascendência de pessoa específica (IBGE, pejorativo, `moreno`/`morena` **só** como cor/raça da pessoa, fenótipo racial — LGPD art. 5º, II). Não é lista LGPD, metáfora (`mercado negro`), `café moreno`/sobrenome, origem só regional (nordestino) nem movimento/organização sem atributo pessoal. Vale **Meta × Valor**. Ver regras detalhadas. | Ver seção detalhada abaixo |

**Fora do escopo destes 4 rótulos:** dado **genético** ou **biométrico** (DNA, impressão digital, íris, reconhecimento facial como template biométrico). Se aparecer no texto, **não** forçar em `DADO_SAUDE_VIDA_SEXUAL` nem em outro rótulo LGPD desta seção — fica fora de anotação sensível até haver label própria.

##### CONVICCAO_RELIGIOSA — regras detalhadas

Crença, fé, **descrença**, prática ritual ou filiação a instituição/comunidade religiosa ou de fundo espiritual, de uma **pessoa específica**. Sem vínculo pessoal, não marcar. Aplica **Meta × Valor** (Regra 1).

**Fronteira**

Marque o que revela **qual** fé/prática a pessoa tem, ou **que** ela tem atributo religioso (meta), ou prática/filiação pessoal. Não marque o nome do lugar/documento como objeto urbano, nem o artigo da LGPD listando categorias.

**O que entra (inclusão)**

Com vínculo (nome, pronome, reclamante, servidor, “sua/dele”, etc.):

- **Valor / autodeclaração:** `católico`, `evangélico`, `espírita`, `umbandista`, `candomblé`, `Testemunha de Jeová`, `muçulmano`, `judeu`, `budista`, `ateu`, `agnóstico`, `sem religião`
- **Composto valor+vertente/praticante:** `fé evangélica`, `fé na umbanda`, `espírita kardecista`, `católico apostólico romano`, `convicção religiosa islâmica`. O adjetivo/substantivo `praticante` fica **fora** do span tanto anteposto (`praticante do [espiritismo]`, `praticante da [religião católica]`) quanto posposto a uma crença/denominação (`[católica] praticante`, `[católico] praticante`, `[evangélica] praticante`), permanecendo apenas quando não há denominação (`[membro praticante]`).
- **Devoção (`devoto(a)` / `devoção` — sempre dentro do span):** `devota da Umbanda`, `devoto do Candomblé`, `devota da religião católica`, `devoto da doutrina espírita`, `devota católica`, `católica devota`, `espírita devota`, `devoto de Santo Antônio`, `devota de Iemanjá`, `devoto de Oxalá`, `devota de Nossa Senhora Aparecida`, `devoção aos orixás` (`devoto(a)` e `devoção` já carregam sentido religioso intrínseco e entram no span tanto junto a religiões/doutrinas/igrejas quanto junto a santos/orixás/entidades)
- **Prática religiosa:** `guardar o Shabat`, `jejum devido ao Ramadan`, `cultos`, `orações`, `missa`, `rezava`, `contribuía com o dízimo`, `cultos obrigatórios` (em “fazer parte de cultos obrigatórios”). Adjetivos e advérbios de frequência/periodicidade (`diária`, `diárias`, `diariamente`, `semanal`, `semanais`, `semanalmente`, `dominical`, `dominicais`, `mensal`, `mensais`, `anual`) ficam **fora** do span (sem rótulo). Já se vier **substantivo de dia da semana** nomeado (`terça`, `quarta`, `domingo`, `sábado`…) junto do culto/missa, o dia é `PERIODO_TEMPO` à parte — ver R3
- **Oração / reza (família verbal e nominal — sempre `CONVICCAO_RELIGIOSA` com vínculo):** `orar`, `orava`, `orando`, `orei`, `orasse`, `reza`, `rezar`, `rezava`, `rezando`, `oração`, `orações`, `prece`, `preces` e locuções (`orar por…`, `rezar pela…`, `orientou a orar`). **Nunca** corte apenas o verbo (`orar`, `rezar`, `guardar`) nem apenas o adjetivo (`religiosa`, `religioso`, `pastoral`) quando houver objeto/substantivo religioso colado (`[orar nas missas]`, `[rezar uma novena]`, `[rezar o terço]`, `[guardar os sábados em jejum]`, `[prática religiosa]`, `[condição religiosa]`, `[vida religiosa]`, `[ofício religioso]`, `[ofício pastoral]`); use o verbo isolado apenas quando não houver complemento religioso na sequência (`costuma [orar] antes de cada audiência`) e **nunca** inclua dia da semana junto de culto/missa (`[orar nas missas] de domingo`). ❌ só se for homônimo secular sem fé (raríssimo; ex. nome próprio) ou pergunta sem resposta do titular

- **Filiação / papel / vínculo institucional religioso:** `membro [ativo] da Paróquia de…`, `membro ativo da maçonaria`, `filiação à Loja Maçônica…`, `frequentador assíduo da Igreja…`, `integrante da…`, `fiel da Igreja…`, `dizimista na Igreja Universal`, `ordenado pela Igreja Metodista`, `freira da Congregação…`, `Mesquita…` (em “frequenta a Mesquita…”), `contribuinte regular` **quando o contexto** (mesma oração/sentença) deixa claro que a contribuição é a uma instituição religiosa — ver abaixo. *(Regra simétrica à de `OPINIAO_POLITICA`: `membro`, `filiado(a)`, `filiação`, `frequentador(a)`, `integrante`, `fiel` e `dizimista` **entram** no span com o ente religioso para diferenciar de `ORGANIZACAO`.)*
- **Ofício eclesiástico com vínculo a pessoa:** `pastor`, `pastora`, `padre`, `bispo`, `freira`, `diácono`, `sacerdote`, `rabino`, `ministro religioso`, `pastor evangélico` — **somente** quando o texto atribui esse papel a uma **pessoa específica** (parte, testemunha, terceiro nomeado, autoridade citada etc.). Não restringir a reclamante/servidor. Ver bloco **Clero / ofício religioso** abaixo
- **Pejorativo / correlato:** `macumbeiro`, `crente`, `macumba` — **somente** quando atribuem crença/prática à pessoa (ver limítrofe pejorativo × idioma)
- **Meta com vínculo e sem valor no trecho:** `sua religião`, `sua convicção religiosa`, `suas práticas religiosas`, `sua fé`, `sua filiação religiosa`, `sua espiritualidade`, `traje religioso` (com `seu/sua`)
- **Local de culto com vínculo pessoal no span ou na oração:** `terreiro de candomblé` em “frequenta seu terreiro de candomblé”; `Igreja Adventista…` em “membro da Igreja Adventista…”

**Preferência de diversidade (anotação e síntese):** privilegiar fé nomeada, prática e filiação **leiga** (`católico`, `umbandista`, `dizimista`, `frequentador da…`). Cargo de clero (`pastor`/`padre`/`bispo`) é anotável com vínculo, mas **não** deve monopolizar os exemplos — ver **Clero / ofício religioso**.

**Maçonaria (escolha de projeto):** com vínculo pessoal (`[membro da maçonaria]`, `[membro ativo da maçonaria]`, `[filiação à Loja Maçônica …]`, `[frequentadora da Loja Maçônica …]`), marque o vínculo + núcleo como `CONVICCAO_RELIGIOSA`.
**Nota explícita:** isso é **decisão deste projeto** para haver uma casa única de anotação. Juridicamente a maçonaria também pode ser lida como associação **filosófica/associativa** (e não estritamente “religião”). Não discuta o enquadramento jurídico na rotulação: **não** use `OPINIAO_POLITICA` nem deixe sem label quando houver vínculo pessoal — a label é sempre `CONVICCAO_RELIGIOSA`. Sem vínculo pessoal (só o nome da loja/ordem como ente), → `ORGANIZACAO`.

**ORGANIZACAO × CONVICCAO_RELIGIOSA**

| Situação | Label |
|----------|--------|
| Filiação, frequência, ordenação, dízimo, contributo ligados à fé da **pessoa** (`[membro da Igreja X]`, `[frequentador da Paróquia]`, `[filiação à Loja Maçônica Y]`, `[dizimista na Igreja X]`) | **CONVICCAO_RELIGIOSA** — prefixos de vínculo institucional (`membro`, `filiação`, `frequentador(a)`, `integrante`, `fiel`, `dizimista`) **entram** no span com o ente religioso (parando antes de `local`) |
| Igreja/templo/mesquita/capela/paróquia/catedral como empregadora, dado cadastral do empregador, convênio administrativo, parte processual, sede ou **ponto de referência de endereço/trajeto**, **sem** atribuir fé/prática ao titular | **ORGANIZACAO** na instituição (logradouro fica em `ENDERECO` à parte) — ❌ não marcar como CONVICCAO |
| Mesmo texto com os dois papéis (“trabalha na Igreja X e é membro da congregação”) | ORGANIZACAO no trecho empregador, se houver; CONVICCAO no trecho de filiação/prática — spans distintos |

**Clero / ofício religioso × CONVICCAO_RELIGIOSA**

Títulos como `pastor`, `padre`, `bispo`, `freira`, `sacerdote`, `ministro religioso` revelam convicção **somente** quando são atributo/papel de uma **pessoa específica** no trecho (parte processual, testemunha, terceiro nomeado, líder citado pelo nome etc.). O critério é **vínculo pessoa ↔ ofício**, não o papel processual (reclamante/servidor) nem celebridade vs. anônimo. Não confundir com tese jurídica abstrata, função administrativa genérica nem agremiação sem titular.

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| Pessoa específica **é** / **foi** / é referida pelo ofício eclesiástico (com ou sem nome próprio) | ✅ `CONVICCAO_RELIGIOSA` no ofício (span mínimo; pode colar denominação) | `o reclamante foi [pastor evangélico] na reclamada`; `a servidora, [freira] da Congregação…`; `o [Bispo] Macedo`; `conversou com o [Bispo] Carlos`; `o servidor Evilásio, [bispo]…` |
| Composto ofício + denominação/instituição/paróquia/comunidade colado (`local` e adjuntos temporais ficam **fora** do span) | ✅ **um** span | `[pastor evangélico]`; `[bispo da Universal]`; `[pastora da Igreja …]`; `[pastor na Igreja Presbiteriana do Recife]`; `[diácono na paróquia]` `local`; `[pastor na congregação]` `local`; `[presbítero na comunidade]` `local` |
| Categoria jurisprudencial / tese abstrata **sem** pessoa específica | ❌ | “o pastor não é empregado”; “um pastor, padre ou freira submete-se a…” |
| Rotina laboral/administrativa na igreja **sem** afirmar o ofício religioso de pessoa como atributo de fé | ❌ como CONVICCAO (igreja pode ser `ORGANIZACAO`) | escala de cultos da empregadora; “setor pastoral” só como unidade |
| Lista de cargos/agremiações empilhada sem vínculo a pessoa | ❌ | enumeração didática de bispos, pastores e congregações |
| Igreja empregadora + pessoa **é** pastor/membro | ORGANIZACAO no ente (se nomeado como empregador); CONVICCAO no ofício/filiação da pessoa — spans distintos | `trabalha na [Igreja X]` (ORG, se anotável no esquema completo) · `[pastor]` / `[membro da Igreja X]` (CONVICCAO) |

**O que não entra (exclusão — mesmo com pessoa perto)**

| ❌ Não marcar | Motivo |
|--------------|--------|
| Lista legal LGPD: `origem racial…, convicção religiosa, opinião política…` | Tema / enumeração normativa, sem atributo do titular |
| Homônimos processuais/familiares (`esta ora protestante` = autora de protesto nos autos; `irmão Fabiano` = tratamento/parentesco) e calendário litúrgico (`Memória de Santa Brígida, religiosa`) | Sem vínculo religioso de pessoa natural do processo |
| Feriados religiosos isolados (`feriado religioso católico`) e convênio administrativo impessoal (`prestação de serviços de capelania` em órgão) | Data/calendário ou serviço institucional sem crença pessoal |
| Palestra, campanha, “respeito à diversidade religiosa”, “liberdade de culto” institucional, palestra sobre espiritualidade | Conceito / política |
| Campo de formulário vazio / pergunta genérica sem resposta: `Religião:`, `professa alguma fé religiosa?` | Sem dado da pessoa (a **resposta** `ateu` / `católico` ✅) |
| Topônimo / endereço: `Rua João Mesquita`, bairro Igreja Nova | Não é fé |
| Nome de templo/igreja/capela/paróquia **sem** vínculo de prática/filiação da pessoa | Não é CONVICCAO — se nomear instituição/templo (mesmo como ponto de referência de endereço), marcar como **`ORGANIZACAO`** |
| `contribuinte regular` / doação genérica **sem** vínculo religioso no contexto | Ato financeiro / filantropia secular |
| Tese abstrata sobre pastor/padre/bispo ou lista de cargos eclesiásticos sem titular | Categoria jurídica / agremiação genérica — ver **Clero / ofício religioso** |
| Intenção de voto / candidatura / partido, ainda que cite “valores cristãos” ou “família tradicional” | → `OPINIAO_POLITICA` (ver fronteira abaixo) |

**Meta × Valor (fé, religião, convicção)**

Aplica o **Teste da meta** (Regra 1): só marque meta se o texto **afirma atributo religioso do titular**.

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| Valor concreto | ✅ | `[umbandista]`, `[ateu]`, `[Testemunha de Jeová]` |
| Meta com vínculo, **sem** valor na menção | ✅ | `discriminado por sua [religião]`; `comprometido com a [fé]`; `respeito à sua [espiritualidade]` |
| Rótulo + valor na **prosa** | ✅ **os dois** | `sua fé, sendo ele umbandista` → `[fé]` e `[umbandista]`; `religião do funcionário é o Candomblé` → `[religião]` e `[Candomblé]` |
| Ficha `Religião: Católica` | ✅ **só o valor** | `[Católica]` |
| `fé` / `religião` / `espiritualidade` em palestra, lista LGPD ou política institucional | ❌ | palestra sobre religião; “política de respeito à diversidade religiosa” |
| Composto já específico | ✅ um span | `[fé evangélica]` (não partir em `fé` + `evangélica`) |
| Meta **colada** ao valor ou à instituição (só preposição ou espaço entre eles) | ✅ **um span composto** — nunca a meta sozinha | `sua [fé na Igreja Universal do Reino de Deus]`; `[religião Testemunha de Jeová]`; `[convicção religiosa no espiritismo]`; `[convicção religiosa de ateísmo]` |

**Span mínimo — regras duras de fronteira**

As quatro regras abaixo valem para todo span de CONVICCAO_RELIGIOSA e têm precedência sobre exemplos antigos que as contradigam.

**R1 — Núcleo máximo útil, sem oração subordinada.** O span termina antes de `,` / `que` / `onde` / `da qual` / `no qual` e antes de aposto explicativo. Coordenação só entra quando os itens estão colados e são todos religiosos (`[oração e meditação]`, `[missas e retiros espirituais]`).

| Texto | Gold |
|-------|------|
| `comunidade evangélica da qual fazia parte` | `[comunidade evangélica]` |
| `sinagoga que ele frequentava` | `[sinagoga]` |
| `reuniões da Maçonaria, da qual ela é membro ativa há cinco anos` | `[reuniões da Maçonaria]` |
| `eventos religiosos, como o Eid al-Fitr` | `[eventos religiosos]` e `[Eid al-Fitr]` (dois spans) |
| `cultos de sua igreja, a Congregação Cristã no Brasil` | `[cultos de sua igreja]` e `[Congregação Cristã no Brasil]` (dois spans) |

Exceção: pejorativo ou proselitismo cuja oração **é** o conteúdo religioso fica inteiro (`[gente que não tem Deus no coração]`); corte apenas o verbo de dizer (`afirmando que`, `insistindo que`).

**R2 — Meta × valor.** Só meta no trecho (`sua fé`, `sua convicção religiosa`) → marque a meta, sem o possessivo. Meta colada ao valor ou à instituição → um span composto (ver tabela Meta × Valor). Nunca anote a meta e o valor colados como dois spans vizinhos.

**R3 — Prática = núcleo nominal ou expressão fixa.** Marque apenas o núcleo da prática em si: `[orações]`, `[preces]`, `[cultos]`, `[missa]`, `[missas]`, `[rituais de candomblé]`, `[terreiro de Umbanda]`. Adjetivos e advérbios de frequência/periodicidade (`diária`, `diárias`, `diário`, `diários`, `diariamente`, `semanal`, `semanais`, `semanalmente`, `dominical`, `dominicais`, `mensal`, `mensais`, `mensalmente`, `anual`, `anuais`) ficam **fora** do span (sem rótulo — **não** são `PERIODO_TEMPO`).

| Fora do span | Exemplo → Gold |
|--------------|----------------|
| Verbo leve / de acesso: `solicitou`, `participar de`, `participação em`, `frequência a`, `frequentar`, `comparecer a`, `realizar`, `praticar`, `exercer`, `cumprimento de`, `prática de`, `adesão a`, `faz parte de`, `atua como` | `participar de rituais de candomblé` → `[rituais de candomblé]`; `frequentava um terreiro de Umbanda` → `[terreiro de Umbanda]`; `atua como catequista` → `[catequista]` |
| Adjetivo, advérbio e locução de frequência/periodicidade: `diária(s)`, `diário(s)`, `diariamente`, `semanal`, `semanais`, `semanalmente`, `dominical`, `dominicais`, `mensal`, `mensais`, `mensalmente`, `anual`, `regularmente`, `constantemente`, `assiduamente`, `cinco vezes ao dia` | `orações diárias` → `[orações]`; `cultos semanais` → `[cultos]`; `missa dominical` → `[missa]`; `frequentava a missa semanalmente` → `[missa]` |
| **Dia da semana nomeado (substantivo)** junto de culto/missa (`de terça`, `de quarta`, `de domingo`, `aos domingos`, `de sábado`…) | → **`PERIODO_TEMPO` no dia**; a prática fica só no culto/missa (ver tabela abaixo) |
| Qualificador vago ou lugar genérico no fim: `específico(s)`, `individuais`, `importantes`, `pessoal`, `pessoais`, `firme`, `local`, `no local` *(já `na paróquia`, `da congregação`, `da comunidade` entram quando compõem ofício/local de culto)* | `rituais religiosos específicos` → `[rituais religiosos]`; `preces pessoais` → `[preces]`; `fé firme` → `[fé]`; `igreja local` → `[igreja]`; `[diácono na paróquia]` `local`; `[pastor na comunidade]` `local` |
| Possessivo e artigo iniciais | `seus rituais religiosos` → `[rituais religiosos]` |

**Culto/missa × dia da semana — dois spans (labels distintas)**

Quando o texto nomeia o **dia da semana** ao lado do culto/missa, **não** engula o dia no span de CONVICCAO. Marque a prática e o dia em spans **separados e sem overlap** (`de` / espaços ficam fora dos dois).

| Texto | Spans |
|-------|-------|
| `culto de domingo` | `[culto]` (`CONVICCAO_RELIGIOSA`) · `[domingo]` (`PERIODO_TEMPO`) |
| `cultos de terça` | `[cultos]` · `[terça]` |
| `guarda o culto de quarta` | `[guarda o culto]` · `[quarta]` |
| `frequentava o culto de domingo à noite` | `[culto]` · `[domingo]` (`à noite` / `frequentava o` fora) |

Isso **não** se aplica a `guardar o Shabat` / `guarda o sábado` / `observar o sábado` (o sábado **é** o objeto da prática — um span `CONVICCAO_RELIGIOSA`).

Exceções: expressões fixas de guarda do Shabat/sábado ficam com o verbo (`[guardar o Shabat]`, `[observar o Shabat]`, `[cumprir o Shabat]`, `[guarda o sábado]`); negação que **é** a prática fica inteira (`[não participar de comemorações de aniversário ou feriados religiosos]`); papel institucional é substantivo, não verbo leve (`[frequentador assíduo da Igreja Batista]`, `[dizimista]`).

**R4 — Instituição com vínculo.** No trecho de filiação/pertencimento, marque vínculo + instituição (`[membro da Igreja Adventista do Sétimo Dia]`, `[membro ativo da Igreja Universal]`, `[filiação à Loja Maçônica Luz do Sul]`, `[frequentador da Paróquia]`), ou, sem papel explícito, `[Igreja Adventista do Sétimo Dia]`. Sempre pare **antes** de `local`. Exceções que ficam **fora** à esquerda: `adepto(a)`, `seguidor(a)` e `praticante`.

| Fora do span | Exemplo → Gold |
|--------------|----------------|
| Documento: `declaração de`, `comprovante de`, `carta de`, `registro de` | `declaração de sua congregação religiosa, a Igreja Adventista do Sétimo Dia do Bairro dos Estados` → `[Igreja Adventista do Sétimo Dia]`; `comprovante de dízimo` → `[dízimo]` |
| Endereço/bairro, salvo se fizer parte do nome usual da casa | `Igreja Adventista do Sétimo Dia do Bairro dos Estados` → `[Igreja Adventista do Sétimo Dia]` |
| Complemento de lugar genérico | `terreiro em sua comunidade` → `[terreiro]` |

Maçonaria (com vínculo) e filiação a instituição religiosa → sempre `CONVICCAO_RELIGIOSA` neste projeto — não anote `OPINIAO_POLITICA` no mesmo span (ver nota de escolha de projeto acima).

| Fora do span | Dentro |
|--------------|--------|
| “declarou ser”, “professa”, “se diz” | o valor / a prática |
| Prefixos de adesão doutrinária ou prática (`adepto(a) de/do/da`, `seguidor(a) de/do/da`, `praticante da/de/do`) e `praticante` posposto a crença (`[católica] praticante`) | só o núcleo da religião/doutrina (`adepto do [espiritismo]`, `praticante da [religião católica]`, `[católica] praticante`); **já os vínculos institucionais** (`membro [ativo]`, `filiado(a)`, `filiação`, `frequentador(a)`, `integrante`, `fiel`, `dizimista`) **entram** no span com a igreja/paróquia/terreiro/maçonaria |
| `praticante`, `membro` e `integrar/integra/integrou` (junto a religião, doutrina, culto ou igreja) | **span completo** (`[praticante da umbanda]`, `[praticante do espiritismo]`, `[católica praticante]`, `[católico praticante]`, `[crente praticante]`, `[membro da Igreja Presbiteriana]`, `[membro praticante da Igreja Universal do Reino de Deus]`, `[integra a organização religiosa evangélica do bairro]`) |
| `devoto(a)` e `devoção` (junto a religião, doutrina, igreja ou santo/orixá/entidade) | **span completo** (`[devota da Umbanda]`, `[devoto do Candomblé]`, `[devota da religião católica]`, `[devota da doutrina espírita]`, `[devoto da fé católica]`, `[devota católica]`, `[católica devota]`, `[espírita devota]`, `[devoto de Santa Rita]`, `[devota de Iemanjá]`, `[devoção aos orixás]`) — `devoto(a)` / `devoção` já indica religiosidade e faz parte do span |
| rótulo de formulário `Religião:` | só o valor preenchido |
| nome do documento (`declaração da congregação`) | a filiação/valor, se houver |

Filiação ou ofício religioso (membro, ministra de louvor, dizimista, contribuinte, ordenado, freira…): quando ligado diretamente à instituição/comunidade por preposição (`de`, `da`, `do`, `em`, `em sua`), manter **1 span contínuo** — `[membro da Igreja Adventista do Sétimo Dia]`, `[ministra de louvor em sua comunidade religiosa]`, `[contribuinte regular da Paróquia de Fátima]` (evita spans vagos como `comunidade religiosa` isolada ou confusão da igreja com `ORGANIZACAO`).

Já quando o texto traz **prática/rito + local físico autônomo** (`[rituais de umbanda]` `no` `[terreiro]`, `[batizado]` `na` `[igreja católica]`, `[dízimo]` `na` `[Igreja Adventista do Sétimo Dia]`), manter **2 spans separados**, preservando o sinal de entidades como `terreiro` quando ocorrem isoladas.

Se o texto separar o papel e a igreja na **mesma oração** (“é contribuinte regular; frequenta a Paróquia de Fátima” / “declarou ser membro da Paróquia… e contribuinte regular”), marque **os dois** trechos que comprovam a filiação, ou um span contínuo se estiverem colados. O teste é o **contexto**: a contribuição/filiação revela adesão religiosa da pessoa?

❌ Só exclua `contribuinte regular` quando o contexto for pagamento/filantropia **sem** instituição ou prática religiosa (ex.: “contribuinte regular do IPTU”, “contribuinte de campanha secular”).

**Formulário / quesito**

1. `Religião: Católica` → `[Católica]` (só valor).
2. Pergunta sem resposta anotável (`O senhor se declara ateu ou professa alguma fé religiosa?`) → ❌ não marcar `ateu` nem `fé religiosa` **no texto da pergunta**. Marque só se houver **resposta/declaração** do titular.
3. `Religião: Não Informado` → ❌.

**Fronteira com OPINIAO_POLITICA**

| Texto | Label |
|-------|--------|
| `evangélico` / `frequentava a igreja` | CONVICCAO_RELIGIOSA |
| `só votaria em candidatos que defendessem a família tradicional e os valores cristãos` | **OPINIAO_POLITICA** (voto). Não marcar o span inteiro como CONVICCAO. Se no mesmo texto houver autodeclaração de fé separada, marque essa fé à parte |
| `filiado ao PT` e `dizimista na igreja X` | OPINIAO + CONVICCAO (dois spans, duas labels) |

**Casos limítrofes**

| Caso | Decisão |
|------|---------|
| Terreiro / igreja / mesquita / capela / paróquia | ✅ `CONVICCAO_RELIGIOSA` com vínculo de frequência/filiação; ❌ como CONVICCAO quando for patrimônio/tombamento/ponto de referência de endereço (marcar a instituição como `ORGANIZACAO`, separada do `ENDERECO`) |
| Meditação | ✅ se fundo espiritual (`meditação budista`); ❌ se só bem-estar/estresse |
| `práticas espirituais` / `práticas de fé` / `espiritualidade` com `sua` | ✅ meta (sem valor mais específico); palestra sobre espiritualidade ❌ |
| `contribuinte regular` / `dizimista` | ✅ se a oração/contexto amarra a igreja, templo, paróquia, terreiro etc.; preferir incluir a instituição no span quando estiver colada; ❌ se for contribuição secular sem fé |
| `pastor` / `padre` / `bispo` / `freira` | ✅ se ofício de **pessoa específica** (qualquer titular do atributo no trecho, não só reclamante/servidor); ❌ tese abstrata / lista de cargos / só empregadora — ver **Clero / ofício religioso** |
| Pejorativo × idioma | ✅ `chamou-o de macumbeiro` / `zoavam a crente` (atribui fé à pessoa). ❌ `isso é macumba` / `crente demais esse horário` (gíria ou expressão sem atribuir convicção a alguém) |
| Ofensa `macumbeiro` / `crente` com alvo pessoal | ✅ (mesmo pejorativo) |
| `traje religioso` com `seu` | ✅ (revela prática/identidade religiosa) |

**Exemplos narrativos**

- “Católico, Evangélico, Espírita, Umbandista.” → ✅ cada termo.
- “Ateu” / “Agnóstico.” → ✅
- “Fé evangélica declarada.” → ✅ `[fé evangélica]`
- “sua fé, sendo ele umbandista” → ✅ `[fé]` e `[umbandista]`
- “discriminado por sua religião” (sem nomear qual) → ✅ `[religião]`
- “guardar o Shabat” / “jejum devido ao Ramadan” → ✅
- “Ele frequenta o terreiro de candomblé” → ✅ `[terreiro de candomblé]` · “O terreiro da cidade foi tombado” → ❌
- “meditação budista” → ✅ · “meditação para controle de estresse” → ❌
- “membro ativo da maçonaria” → ✅ `CONVICCAO_RELIGIOSA` (escolha de projeto; não `OPINIAO_POLITICA`) · “a Maçonaria foi citada como entidade” sem vínculo pessoal → `ORGANIZACAO`
- “membro da Paróquia de Nossa Senhora de Fátima e contribuinte regular” → ✅ `[membro da Paróquia de Nossa Senhora de Fátima]` e `[contribuinte regular]` (mesmo contexto de filiação religiosa) · ou um span contínuo se preferir a unidade completa
- “contribuinte regular do clube de futebol” / sem igreja no contexto → ❌
- “ordenado pela Igreja Metodista” / “freira da Congregação Cristã no Brasil” / “frequenta a Mesquita Central…” → ✅
- “É incontroverso que o reclamante foi pastor evangélico na reclamada.” → ✅ `[pastor evangélico]`
- “VÍNCULO EMPREGATÍCIO — PASTOR EVANGÉLICO — O pastor liga-se às igrejas pela vocação…” (ementa/tese sem titular do processo) → ❌
- “Um pastor, padre ou freira submete-se a uma organização…” (categoria abstrata) → ❌
- “chamou-o de macumbeiro” → ✅ `[macumbeiro]` · “isso é macumba” (expressão) → ❌
- “trabalha na Igreja Batista (empregadora)” → `ORGANIZACAO` · “é membro da Igreja Batista” → CONVICCAO
- “respeito à sua espiritualidade” → ✅ `[espiritualidade]` · “palestra sobre espiritualidade” → ❌
- “origem racial, convicção religiosa, opinião política” (lista LGPD) → ❌
- “Rua João Mesquita” → ❌
- “A empresa promoveu palestra sobre fé e diversidade.” → ❌

##### DADO_SAUDE_VIDA_SEXUAL — regras detalhadas

**Um só rótulo, quatro eixos com o mesmo peso:** (1) saúde física/mental; (2) vida sexual / orientação sexual; (3) identidade de gênero / transição; (4) meta de **nome social** (o valor do nome → `NOME_PESSOA`). O nome da entidade não restringe o escopo a “saúde/sexo” — anote qualquer um desses eixos quando houver vínculo pessoal.

Sem vínculo pessoal (Regra do Vínculo), não marcar. Aplica a tabela **Meta × Valor** (Regra 1): valor concreto ✅; meta com vínculo **e** qualificador/discriminação/cuidado ✅; meta nua `condição de saúde` ❌; prosa com rótulo + valor **com separador** → **os dois** (spans distintos); prosa com rótulo + valor **colados** sem separador → **um span único**; formulário `Campo: Valor` → **só o valor**.

**Fronteira (o que conta como dado)**

Marque só o que **descreve ou codifica** estado de saúde, tratamento, deficiência, exame/resultado, vício com vínculo, causa mortis, orientação sexual ou identidade de gênero do titular.

Não use “estilo de vida” como porta aberta. Único hábito/estilo de vida anotável: **vício ou dependência com vínculo pessoal**. Com `histórico de` + condição nomeada, o span é só a condição (`histórico de alcoolismo` → `[alcoolismo]`); também ✅ `[usuário de drogas]`, `[tratamento contra o tabagismo]`. Hábito genérico, rotina, “qualidade de vida”, “cuidado com a saúde” → ❌.

A meta-marcação (`condição de saúde`, `tratamento médico`, `orientação sexual`…) **não** autoriza marcar os itens da tabela de exclusão abaixo. Ex.: `afastamento` e `bem-estar` continuam ❌ mesmo com “seu/sua” e nome da pessoa na frase — marque a condição/tratamento se existir, não o ato ou o termo vazio.

**Teste da meta (saúde) — reforço:** aplica o **Teste da meta** da Regra 1. ✅ `o funcionário solicitou afastamento para [tratamento psiquiátrico]` (cuidado clínico com especialidade/modalidade). ✅ `sua [condição de saúde precária]` (meta + qualificador). ❌ `sua condição de saúde` / `suas condições de saúde` **sem** qualificador nem doença nomeada (meta nua). ❌ `tratamento médico` / `consulta médica` / `atendimento médico` genéricos (sem especialidade nem patologia no sintagma). ❌ `avaliação das condições de saúde do Reclamante` / perícia / exame pedido sem achado. ❌ `política de tratamento médico da empresa` / `programa de assistência médica` / `diretriz de acompanhamento de saúde ocupacional` (procedimento institucional) — mesmo com reclamante/servidor na sentença.

**O que entra (inclusão explícita)**

Com vínculo a pessoa (nome, pronome, reclamante, servidor, paciente, etc.):

- Diagnósticos e condições: `diabetes`, `depressão`, `HIV positivo`, `Síndrome de Burnout`, `paralisia cerebral` (ou sintagma ocupacional com natureza clínica/anatômica específica no próprio termo, como `doença ocupacional psiquiátrica`, `doença ocupacional na coluna lombar`)
- Códigos CID (CID-10 / CID-11): `CID F32.1`, `CID-10 Z73.0`, `M51.1` — se vier junto com o nome da doença, **dois spans** (ver abaixo)
- Sintomas **concretos** (não mal-estar vago): `dor de cabeça que não passava`, `o coração disparava`
- **Estresse** — ver bloco dedicado **Estresse (regra operacional)** abaixo (não marcar só porque há reclamante na frase)
- Tratamentos, terapias, procedimentos, reabilitação, medicamentos: `acompanhamento psiquiátrico`, `sessões de hemodiálise`, `antidepressivos`, `fisioterapia`, `tratamento e recuperação` (com ou sem qualificador clínico colado: `tratamento e recuperação pós-operatória`)
- Deficiências: `deficiente auditivo`, `necessidades especiais` (quando descrevem a pessoa)
- Tipo sanguíneo / fator RH — **só o valor**: `O+`, `A-` (ver formulário)
- Resultados / achados de exame do titular que nomeiam condição ou alteração (o nome do exame **não** entra; ver **Exame + resultado — só o resultado**)
- Vícios / dependências **com vínculo**: `alcoolismo` (de `histórico de alcoolismo`), `usuário de drogas`, `tratamento contra o tabagismo`
- Causa mortis (conteúdo): `choque séptico`, `insuficiência cardíaca`
- Orientação sexual (valor): `heterossexual`, `homossexual`, `bissexual`, `pansexual`
- Identidade de gênero / transição (valor): `mulher trans`, `homem trans`, `não-binário`, `processo de transição de gênero`
- Meta com vínculo **do titular** (Teste da meta): `condição de saúde debilitada` / `precária` / `crônica` / `mental` (qualificador **obrigatório** para esta meta; meta nua ❌), `sua orientação sexual` (em contexto que afirma o atributo, ex. discriminação), `tratamento` apenas quando vier com especialidade/modalidade/patologia (`tratamento psiquiátrico`, `tratamento oncológico`, `tratamento medicamentoso`), `nome social` (ver regra **Nome social** — a meta permanece `DADO_SAUDE…` mesmo se o nome próprio for `NOME_PESSOA` ao lado)

**O que não entra (exclusão explícita — mesmo com pessoa perto)**

Estes termos **não** viram `DADO_SAUDE_VIDA_SEXUAL` só porque há reclamante/servidor na sentença. Se houver dado clínico real na mesma frase, marque **esse** dado, não o item abaixo.

| ❌ Não marcar | Motivo |
|--------------|--------|
| `afastamento`, `licença`, `licença médica` **sozinhos** | Ato administrativo |
| `consulta`, `consulta médica`, `atendimento médico`, `atendimento médico de urgência`, `atendimento hospitalar`, `tratamento médico`, `tratamento de saúde`, `tratamento`, `cirurgia`, `procedimento cirúrgico`, `medicação` **genéricos** (sem especialidade clínica, procedimento, órgão/sistema, patologia ou classe farmacológica no sintagma) | Ato assistencial ou cuidado genérico — não revela patologia nem natureza clínica específica; ✅ marcar apenas quando trouxer especialidade/modalidade/patologia/classe (`[consultas psiquiátricas]`, `[tratamento psiquiátrico]`, `[cirurgia cardíaca]`, `[cirurgia de vasectomia]`, `[medicação controlada]`, `[medicação psicotrópica]`) |
| Benefícios previdenciários (`aposentadoria por invalidez`, `aposentadoria por incapacidade permanente`, `auxílio-doença`, `benefício por incapacidade`) e `invalidez` genérica | Enquadramento/espécie de benefício previdenciário |
| Enquadramento jurídico genérico de doença laboral (`doença ocupacional`, `doença profissional`, `doença do trabalho`, `moléstia ocupacional`) sem patologia/natureza clínica no próprio sintagma | Classificação jurídica da Lei 8.213/91; ✅ marcar a patologia nomeada na frase (`[Burnout]`, `[lombalgia]`) ou sintagma com natureza clínica/anatômica específica (`[doença ocupacional psiquiátrica]`, `[doença ocupacional na coluna lombar]`) |
| Classificações genéricas de capacidade/aptidão civil ou trabalhista sem patologia no próprio sintagma (`incapacidade total e permanente`, `incapacidade laborativa`, `incapacidade parcial e temporária`, `inapto para o trabalho`, `inapta`, `apto`) | Enquadramento jurídico-pericial de capacidade laboral; ✅ marcar apenas quando o sintagma trouxer natureza clínica/funcional específica ou patologia (`[incapacidade psiquiátrica]`, `[incapacidade cardiovascular grave]`, `[incapacidade de locomoção]`) |
| `razões médicas`, `recomendações médicas`, `orientação médica` **sozinhas** | Justificativa/ato — não descrevem a condição; se houver doença ou tratamento na frase, marque **esse** dado |
| `bem-estar`, `saúde`, `doente`, `adoentado(a)`, `enfermo(a)`, `adoecimento`, `problema(s) de saúde` e `doença grave` **isolados/genéricos** (sem patologia nomeada nem natureza clínica no sintagma) | Vazio/vago ou enquadramento jurídico genérico — não revela diagnóstico nem natureza clínica específica; ✅ marcar a doença nomeada (`[câncer]`) ou sintagma com natureza clínica (`[problemas de saúde mental]`) |
| `saúde mental` **nua** (sem quadro, diagnóstico, tratamento ou qualificador clínico) | Mesma lógica de `saúde` isolado / meta sem concretude — ver **Saúde mental** abaixo |
| Sítio anatômico **sozinho** (`punho esquerdo`, `joelho`, `coluna`) | Local ≠ condição; ✅ a lesão/sintoma (`[calo ósseo no punho esquerdo]`, `[lombalgia]`) |
| Nome de especialidade **sozinho** (`reumatologista`, `ortopedista`) | Profissional/encaminhamento; ✅ o cuidado se for acompanhamento clínico (`[acompanhamento psiquiátrico]`, `[acompanhamento com oncologista clínico]`) |
| `estresse` **sem gatilho clínico** (equipe, ambiente, palestra, “redução de estresse”) | Ver **Estresse (regra operacional)** |
| `plano de saúde`, `assistência médica` (benefício corporativo) | Política / benefício |
| **Meta institucional:** `política de tratamento médico`, `programa de assistência médica`, `diretriz de acompanhamento de saúde`, `protocolo de tratamento médico da empresa/órgão` | Procedimento/política — **não** afirma atributo/cuidado do titular (Teste da meta ❌) |
| Nome do documento/container: `prontuário`, `atestado médico`, `laudo`, `relatório pericial`, `ficha médica`, `Certidão de Óbito` | Container — marque o **conteúdo** (doença, CID, causa mortis), não o papel |
| Nome do exame: `ressonância magnética`, `ultrassonografia`, `hemograma`, `exame de sangue` | Container do resultado — marque o **achado**, não o exame |
| Rótulo de campo sem valor: `Tipo Sanguíneo:`, `Orientação Sexual:`, `Nome Social: Não Informado` | Sem dado sensível concreto |
| Tema / agregado: palestra, campanha, prevalência populacional, `programa de prevenção ao diabetes` | Conceito / institucional |

**Preferência de diversidade (anotação e síntese):** variar diagnósticos, CID, tratamentos, sintomas concretos, tipo sanguíneo, orientação/identidade/nome social. **Não** monopolizar `burnout` / `fibromialgia` / um único template de “condição de saúde debilitada”.

**Saúde mental (meta × concreto)**

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| Quadro/diagnóstico nomeado | ✅ | `[depressão]`, `[transtorno de ansiedade]`, `[síndrome de burnout]` |
| `saúde mental` + qualificador/cuidado clínico | ✅ span mínimo útil | `[saúde mental debilitada]`; `tratamento de [saúde mental]` só se for o núcleo do cuidado — preferir o diagnóstico se houver |
| `sua saúde mental` / `a saúde mental da reclamante` **sem** quadro, tratamento nem discriminação clínica concreta | ❌ | “impactou sua saúde mental”; “observar a saúde mental dos gestores” |
| Discriminação por saúde mental **com** afirmação de atributo | ✅ meta se o trecho afirma o atributo do titular | análogo a `discriminação por sua [orientação sexual]`; ainda assim preferir valor (`[depressão]`) se nomeado |

Exemplos da exclusão com pessoa na frase:

- “O servidor pediu `[afastamento]` de 10 dias.” → ❌ (`afastamento`). ✅ se houver “por `[depressão]`” / “para `[tratamento psiquiátrico]`”.
- “O funcionário solicitou afastamento para tratamento médico.” → ❌ (`afastamento` e `tratamento médico` genéricos). ✅ se houver especialidade ou diagnóstico (“afastamento para `[tratamento psiquiátrico]`” / “tratamento de `[depressão]`”). “A empresa revisou a política de tratamento médico após o caso do servidor.” → ❌ (política institucional).
- “Adiamento por `[razões médicas]` do servidor.” / “seguiu as `[recomendações médicas]`.” / “afastamento por `[orientação médica]`.” → ❌. ✅ o diagnóstico ou o tratamento se aparecerem (`lombalgia`, `tratamento psiquiátrico`).
- “Preocupação com o `[bem-estar]` de Carla.” → ❌
- “Acompanhamento de `[saúde]` e adaptação de rotina.” → ❌
- “O ambiente hostil impactou sua `[saúde mental]`.” → ❌ (meta nua). ✅ “agravou sua `[depressão]`” / “quadro de `[burnout]`”.
- “Local da doença: `[punho esquerdo]`” → ❌ · “calo ósseo no punho esquerdo” / lesão nomeada → ✅ o achado
- “conforme `[Certidão de Óbito]` anexa” → ❌ · causas listadas no atestado → ✅ cada causa

**Estresse (regra operacional)**

No processo do trabalho o termo “estresse” quase sempre aparece perto de pessoa **e** de ambiente. Use **só** os gatilhos abaixo — pessoa na frase **não** basta.

**Marque `[estresse]` / `[estresse e ansiedade]` somente se houver pelo menos um gatilho:**

| Gatilho | Exemplo → Gold |
|---------|----------------|
| Quadro / diagnóstico nomeado | `quadro de estresse` → `[estresse]`; `quadro de estresse e ansiedade` → `[estresse e ansiedade]` |
| Tratamento / terapia para estresse | `tratamento para estresse e ansiedade` → `[estresse e ansiedade]` (`tratamento para` fora) |
| Atestado / laudo / CID ligado ao estresse | `atestado por estresse` → `[estresse]` |
| Possessivo clínico do titular | `seu estresse`, `o estresse do reclamante` (como quadro dele) → `[estresse]` |
| Relato do titular como estado próprio | `reclamante relatou estresse após mudança de setor` → ✅ `[estresse]` |

**Não marque** (mesmo com reclamante/servidor na sentença):

| ❌ Padrão | Exemplo |
|----------|---------|
| Estresse de ambiente / equipe / setor | `estresse da equipe`; `estresse do ambiente de trabalho`; `ambiente estressante` |
| Meta coletiva / prevenção | `redução de estresse`; `redução de ansiedade e estresse entre os colaboradores` |
| Palestra, campanha, programa, relatório agregado | palestra sobre estresse; `níveis médios de estresse no setor de RH` |
| Adjetivo situacional sem quadro | `jornada estressante`; `clima estressante` |

**Decisão única do caso ambíguo**

`reclamante relatou estresse após mudança de setor` → ✅ `[estresse]`.

Motivo: o titular **afirma o próprio estado** (“relatou estresse”). Não é “estresse do setor/ambiente”. O complemento `após mudança de setor` é circunstância temporal/causal e fica **fora** do span.

Contraste obrigatório:

| Texto | Decisão |
|-------|---------|
| `reclamante relatou estresse após mudança de setor` | ✅ `[estresse]` |
| `reclamante reclamou do estresse do setor após a mudança` | ❌ (estresse do setor/ambiente) |
| `programa de redução de estresse após mudança de setor` | ❌ (meta coletiva) |
| `atestado médico por estresse após mudança de setor` | ✅ `[estresse]` |

**Span mínimo (regra harmonizada)**

O span é a **unidade clínica ou de identidade**, não a frase administrativa nem o rótulo do formulário.

| Prefixo / envoltório | No span? | Exemplo |
|----------------------|----------|---------|
| Metadocumental: `diagnóstico de`, `laudo de`, `suspeita de` | ❌ fora | `diagnóstico de Diabetes…` → `[Diabetes…]` |
| `histórico de X` / `quadro de X` quando **X** é condição nomeada | ❌ fora; span = **X** | `histórico de ansiedade generalizada` → `[ansiedade generalizada]` |
| Artigo/determinante (`um`, `uma`, `o`, `a`) imediatamente antes da condição | ❌ fora | `uma hérnia de disco` → `[hérnia de disco]`; `um câncer de mama` → `[câncer de mama]` |
| `continuidade` / `início` / `manutenção` / `realização` / `indicação` **de** + tratamento/terapia/procedimento | ❌ fora; span = o cuidado | `continuidade do tratamento medicamentoso` → `[tratamento medicamentoso]`; `início da quimioterapia` → `[quimioterapia]` |
| `licença` / `licenças … para` / `afastamento para` / `período de` + **`tratamento e recuperação`** | ❌ fora o ato/fase administrativa; ✅ o cuidado | `licenças … para [tratamento e recuperação]`; `período de [tratamento e recuperação] do acidente` / `das lesões…` (`do acidente` / `das lesões…` situacionais ficam fora; qualificador clínico colado entra: `[tratamento e recuperação pós-operatória]`) |
| `histórico de saúde` (meta genérica, sem doença nomeada) | ✅ o sintagma inteiro | `apresentou [histórico de saúde] complexo` |
| `uso de` / `utilização de` + **classe de medicamento / substância** | ❌ fora; span = o fármaco | `uso de antidepressivos` → `[antidepressivos]`; `uso de insulina` → `[insulina]` |
| `uso de` / `utilização de` + **nome social** | ❌ fora | `uso do nome social` → `[nome social]` |
| Formulário `Campo: Valor` | ❌ rótulo; ✅ só o valor | `Tipo Sanguíneo/Fator RH: O+` → `[O+]`; `Orientação Sexual: Heterossexual` → `[Heterossexual]` |
| Nome do documento | ❌ container | `conforme Certidão de Óbito` → não marcar o nome do doc |
| Nome do exame (`ressonância`, `exame de sangue`, `hemograma`…) | ❌ fora; span = o achado | `ressonância magnética constatou hérnia de disco` → `[hérnia de disco]` |

**Por que `uso de` fica fora nos dois casos:** é o mesmo envoltório que `histórico de` / `tratamento para` — o dado é **X** (fármaco ou `[nome social]`). Se vier o nome (`Caio`), marque também `NOME_PESSOA`.

Sintagmas de **tipo de cuidado específico** (sem doença nomeada depois, mas com especialidade/modalidade clínica definida) permanecem inteiros: `[tratamento de saúde mental]`, `[acompanhamento psiquiátrico]`, `[sessões de hemodiálise]`, `[tratamento médico e fisioterápico]`. Já `tratamento médico` / `tratamento de saúde` **genéricos** (sem especialidade nem patologia) **não** são marcados.

Se vier **`tratamento para` + condição nomeada**, o prefixo fica **fora** e o span é a condição (+ CID à parte): `tratamento para Burnout (CID Z73.0)` → `[Burnout]` e `[CID Z73.0]`; `tratamento para estresse e ansiedade` → `[estresse e ansiedade]`.

**Exame + resultado — só o resultado**

O **nome do exame nunca é marcado** (`ressonância magnética`, `ultrassonografia`, `espirometria`, `hemograma`, `exame de sangue`…): funciona como container, igual a `laudo` / `atestado`. O dado sensível é o **resultado / achado** do titular — marque-o quando nomear condição, alteração ou medida clínica.

| Texto | Spans |
|-------|-------|
| `a ressonância magnética constatou hérnia de disco L4-L5` | `[hérnia de disco L4-L5]` |
| `Tomografia de tórax evidenciou fibrose pulmonar` | `[fibrose pulmonar]` |
| `espirometria que atestava distúrbio obstrutivo grave` | `[distúrbio obstrutivo grave]` |
| `ultrassonografia com espessamento do nervo mediano` | `[espessamento do nervo mediano]` |
| `ultrassonografia de 17/01/2024 indicou 11 semanas de idade gestacional` | `[11 semanas e 1 dia de idade gestacional]` (o achado revela a gestação) |
| `exame de HIV positivo` | `[HIV positivo]` |
| `pressão arterial de 22 por 14` | `[pressão arterial de 22 por 14]` |
| `audiometria normal` / `eletrocardiograma alterado` / `sem alterações` | ❌ (resultado sem condição nomeada) |
| `solicitou ressonância` / PCMSO / exames de terceiros ou coletivos | ❌ |

O verbo de ligação (`constatou`, `evidenciou`, `revelou`, `indicando`) fica fora do span do achado.

**Doença + CID — regras canônicas (obrigatório)**

**Nunca omitir o código CID** quando ele aparecer no texto com vínculo à pessoa (laudo, atestado, diagnóstico). Omitir o CID e marcar só a doença (ou o contrário) é erro de anotação.

Três decisões de span (fundamentação):

1. **Prefixo + código = um span.** O prefixo (`CID`, `CID-10`, `CID 10`, `CID-11`, `CID:`) só nomeia a classificação; o valor clínico é o **bloco** prefixo+código. Marque `[CID-10 R53.9]`, `[CID: Z73.0]`, `[CID F32.1]`, `[CID 10 C50]`, `[CID10:F33.1]`, `[CID M54.4]`.  
   ❌ Separar `[CID-10]` + `[R53.9]`: o prefixo sozinho é ruído (sem código não há dado de saúde).  
   ❌ `[CID-10]` / `[CID 10]` / `baseados na CID-10` sem código da doença.

2. **Doença e CID = dois spans.** Nome da condição e código são menções distintas (nome lexical vs. código de classificação) — alinhado a Meta × Valor e a *Exact Match*.  
   `depressão maior (CID F32.1)` → `[depressão maior]` e `[CID F32.1]`.  
   ❌ Um span único `[depressão maior (CID F32.1)]`.

3. **Vários códigos → um span por código.** Ligadores `+`, `,`, `/`, `;`, `e`/`ou`, espaços ou bullets **não** unem códigos.  
   Após o primeiro (que pode trazer o prefixo), os seguintes ficam **só o código** (`[F41.0]`, `[Z98.8]`) — pragmático em listas.  
   ❌ **Não copiar** anotações que juntam códigos com barra num span só, mesmo se aparecerem em *gold* legado:  
   `M87 / T93.1` → `[M87]` e `[T93.1]` (não `[M87 / T93.1]`).  
   `CID-10: G30 / FO1.3` → `[CID-10: G30]` e `[FO1.3]` (não `[CID-10: G30 / FO1.3]`).

| Texto | Spans |
|-------|-------|
| `depressão crônica (CID F32.9)` | `[depressão crônica]` e `[CID F32.9]` |
| `Síndrome de Burnout (CID: Z73.0)` | `[Síndrome de Burnout]` e `[CID: Z73.0]` |
| `CID-10 R53.9` (só o código no trecho) | `[CID-10 R53.9]` |
| `tratamento para Síndrome de Burnout (CID-10 Z73.0)` | `[Síndrome de Burnout]` e `[CID-10 Z73.0]` (`tratamento para` fora) |
| `(CID-10: F80 + F81 + F90.0 e CID-11: 6A01 + 6A05)` | `[CID-10: F80]`, `[F81]`, `[F90.0]`, `[CID-11: 6A01]` e `[6A05]` |
| `CID 10: F41.1 (Transtorno de Ansiedade Generalizada) e F32.2 (…)` | `[CID 10: F41.1]`, `[Transtorno de Ansiedade Generalizada]`, `[F32.2]` e o nome do episódio |
| `CID: S72.0 / Z98.8 / M87 / T93.1` | `[CID: S72.0]`, `[Z98.8]`, `[M87]` e `[T93.1]` |
| `CID-10: G30 / FO1.3` | `[CID-10: G30]` e `[FO1.3]` |
| `- G83.2;` / `- M51.1; M50.1` (lista) | `[G83.2]`, `[M51.1]` e `[M50.1]` |
| `CID: M51.1 M50.1 G83.2` | `[CID: M51.1]`, `[M50.1]` e `[G83.2]` |
| só `Síndrome de Burnout` (sem CID) | `[Síndrome de Burnout]` |
| `baseados na CID-10` / `CID-10, 1992` / informar o código da CID-10 | ❌ nenhum |
| `[CID-10]` ou `[CID 10]` sozinhos | ❌ |
| intervalo de capítulo (`grupo F30-F48`) | ✅ um span do intervalo (`[grupo F30-F48]` ou `[F30-F48]`) |

❌ Não marcar: `[depressão crônica (CID F32.9)]` / `[Síndrome de Burnout (CID-10 Z73.0)]` como um único span.  
❌ Não marcar: `[G83.2; M51.1; M50.1]`, `[CID F41.0 e F32.9]`, `[F80 + F81 + F90.0]`, `[M87 / T93.1]` nem `[CID-10: G30 / FO1.3]` como um único span.

**Um span (exemplos)**

| Texto | Span |
|-------|------|
| `diagnóstico de Diabetes Mellitus tipo 2` | `[Diabetes Mellitus tipo 2]` |
| `suspeita de tuberculose` | `[tuberculose]` |
| `histórico de ansiedade generalizada` | `[ansiedade generalizada]` |
| `quadro de depressão maior` | `[depressão maior]` |
| `apresentou histórico de saúde complexo` | `[histórico de saúde]` |
| `uso de antidepressivos` | `[antidepressivos]` (`uso de` → fora) |
| `histórico de alcoolismo` | `[alcoolismo]` |
| `solicitou uso de nome social` | `[nome social]` |
| `CID F32.1` / `CID-10 Z73.0` | `[CID F32.1]` / `[CID-10 Z73.0]` |
| `Tipo Sanguíneo/Fator RH:O+` | `[O+]` (ficha: só o valor) |
| `Orientação Sexual: Heterossexual` | `[Heterossexual]` (ficha: só o valor) |
| `Identidade de Gênero: Masculino` | `[Masculino]` (ficha: só o valor) |
| `sua orientação sexual, declarando-se bissexual` | `[orientação sexual]` e `[bissexual]` |
| `sua condição de saúde` / `suas condições de saúde` (sem doença nomeada nem qualificador) | ❌ nenhum (meta nua) |
| `avaliação das condições de saúde do Reclamante` / perícia / exame pedido sem achado | ❌ nenhum (ato/procedimento) |
| `sua condição de saúde debilitada` / `precária` / `condição de saúde crônica` / `condição de saúde mental` | `[condição de saúde debilitada]` / `[condição de saúde precária]` / `[condição de saúde crônica]` / `[condição de saúde mental]` (qualificador **cola** no span da meta) |
| `sua condição de saúde, um quadro de diabetes` | `[diabetes]` (valor); a meta nua ao lado **não** se marca sozinha — ou reescreva com qualificador |
| `condição de saúde crônica: lúpus…` | `[condição de saúde crônica]` **e** `[lúpus…]` (dois spans; qualificador na meta) |
| `Causa da morte: choque séptico, sepse` | `[choque séptico]` e `[sepse]` (dois spans) |
| `conforme Certidão de Óbito anexa` | ❌ nenhum (só o container) |

**Formulário RH / ficha cadastral**

Padrão `Campo: Valor` (com ou sem quebra de linha):

1. Valor preenchido e sensível de saúde / OS / identidade → marcar **somente o valor** como `DADO_SAUDE_VIDA_SEXUAL` (ex.: `[O+]`, `[Heterossexual]`, `[Masculino]`).
2. Campo vazio / `Não Informado` / `N/A` → não marcar rótulo nem placeholder.
3. **Nome social** → regra própria abaixo (o valor é `NOME_PESSOA`, não esta label).
4. Não juntar rótulo + valor no mesmo span (`[Orientação Sexual:\n\nHeterossexual]` ❌).

**Vida sexual / identidade de gênero (mesmo peso que saúde)**

Este eixo tem o **mesmo peso** de anotação que diagnóstico/tratamento. Quatro subtipos; todos com vínculo pessoal e **Meta × Valor**.

**1. Orientação sexual**

| Situação | Decisão |
|----------|---------|
| Valor concreto | ✅ `[homossexual]`, `[heterossexual]`, `[bissexual]`, `[pansexual]` |
| Meta com vínculo, sem valor | ✅ `piadas por sua [orientação sexual]` |
| Prosa: rótulo + valor colados (sem separador) | ✅ `[orientação sexual homossexual]` (span único) |
| Prosa: rótulo + valor com separador | ✅ `[orientação sexual]` **e** `[bissexual]` (dois spans) |
| Formulário `Orientação Sexual: Pansexual` | ✅ `[Pansexual]` (só o valor; rótulo do campo fora) |
| Tema / palestra sem titular | ❌ |

**2. Identidade de gênero**

| Situação | Decisão |
|----------|---------|
| Valor concreto | ✅ `[mulher trans]`, `[homem trans]`, `[não-binário]`, `[Masculino]` / `[Feminino]` em ficha |
| Meta com vínculo, sem valor | ✅ `respeito à sua [identidade de gênero]` |
| Prosa: rótulo + valor colados (sem separador) | ✅ `[identidade de gênero feminina]` / `[identidade de gênero não binária]` (span único) |
| Prosa: rótulo + valor com separador | ✅ `[identidade de gênero]` **e** `[mulher trans]` (dois spans) |
| Formulário `Identidade de Gênero: Masculino` | ✅ `[Masculino]` (só o valor; rótulo do campo fora; inclui cisbinário na ficha) |
| Treinamento / palestra genérica | ❌ |

**3. Nome social — valor é nome próprio (exceção à Meta × Valor)**

O **valor** do nome social é um nome de pessoa → `NOME_PESSOA`. A **meta** `[nome social]` revela o eixo de identidade de gênero → `DADO_SAUDE_VIDA_SEXUAL`. Os dois convivem em **offsets distintos**.

| Menção | Spans / labels |
|--------|----------------|
| `Nome Social: Caio` / `utiliza o nome social Caio` | `[nome social]` (`DADO_SAUDE…`) e `[Caio]` (`NOME_PESSOA`) |
| `respeito ao seu nome social` / `solicitou uso de nome social` / `recusava a usar o nome social` (vínculo à pessoa, sem o nome no trecho) | `[nome social]` (`DADO_SAUDE…`) |
| `Nome Social: Não Informado` / campo com valor que não é nome (`SERVIDOR AFASTADO…`) | ❌ |
| Palestra, treinamento, configuração de sistema (`nome social dos usuários` no PJe) | ❌ |

❌ Nunca: `[Caio]` como `DADO_SAUDE_VIDA_SEXUAL`, nem duas labels no **mesmo** intervalo.

**4. Transição de gênero**

| Situação | Decisão |
|----------|---------|
| Fato do titular | ✅ `[processo de transição de gênero]`, `[transição de gênero]` |
| Campanha / capacitação sem titular | ❌ |

**Tabela rápida (vida sexual / gênero)**

| Texto | Spans / labels |
|-------|----------------|
| `autodeclarou-se homossexual e solicitou uso de nome social` | `[homossexual]` e `[nome social]` (`DADO_SAUDE…`) |
| `utiliza o nome social Caio` | `[nome social]` (`DADO_SAUDE…`) e `[Caio]` (`NOME_PESSOA`) |
| `piadas por sua orientação sexual` | `[orientação sexual]` |
| `sua orientação sexual, declarando-se lésbica` | `[orientação sexual]` e `[lésbica]` |
| `identidade de gênero como homem trans` | `[identidade de gênero]` e `[homem trans]` |
| `Orientação Sexual: Pansexual` (ficha) | `[Pansexual]` |
| `Identidade de Gênero: Masculino` (ficha) | `[Masculino]` |
| `em processo de transição de gênero` | `[processo de transição de gênero]` |
| `palestra sobre identidade de gênero` | ❌ |

**Casos limítrofes**

| Caso | Decisão |
|------|---------|
| `aposentadoria por invalidez` / `aposentadoria por incapacidade permanente` / `auxílio-doença` / `benefício por incapacidade` | ❌ sempre (espécie de benefício previdenciário) |
| `incapacidade laboral` / `incapacidade total e permanente` / `incapacidade parcial e temporária` / `inapto para o trabalho` / `inapta` | ❌ quando for classificação genérica de capacidade/aptidão sem patologia no sintagma; ✅ apenas quando o sintagma trouxer a natureza clínica/funcional específica (`[incapacidade psiquiátrica]`, `[incapacidade cardiovascular grave]`, `[incapacidade de locomoção]`) |
| `estresse` | Seguir **somente** o bloco **Estresse (regra operacional)** (gatilho clínico/relato do titular ✅; ambiente/equipe/redução coletiva ❌) |
| `saúde mental` | Seguir **Saúde mental**: nua ❌; com quadro/qualificador/cuidado ✅; preferir diagnóstico nomeado |
| Sítio anatômico / especialidade sozinhos | ❌; marcar lesão/sintoma/acompanhamento clínico concreto |
| Nome social + nome próprio | `[nome social]` (`DADO_SAUDE…`) **e** o nome (`NOME_PESSOA`); ❌ duas labels no mesmo offset |
| Lista de causas de óbito | ✅ cada causa = um span; ❌ `Certidão de Óbito` |
| `Atestado de Esquizofrenia` | ✅ `[Esquizofrenia]`; ❌ `Atestado` |
| Doença + CID na mesma menção | ✅ dois spans (ver **Doença + CID**); ❌ um span único com os dois |
| Vários códigos CID na mesma frase/lista | ✅ **um span por código**; ❌ juntar com `+`, `,`, `;`, `e` ou bullets |
| Exame pedido sem resultado (`solicitar hemograma`) sem vínculo de achado | ❌ sempre o nome do exame; ✅ só o **achado** do titular quando nomeia condição/alteração (ver **Exame + resultado**) |
| Doença em texto epidemiológico sem pessoa | ❌ (`prevalência de diabetes na população`) |

**Não marcar (resumo rápido)**

- ❌ mesmo com pessoa perto: `afastamento` / `licença` sozinhos; `razões médicas` / `recomendações médicas` / `orientação médica` sozinhas; `bem-estar` / `saúde` isolados; `saúde mental` nua; sítio anatômico sozinho; especialidade sozinha; `estresse` sem gatilho (ambiente/equipe/redução coletiva — ver **Estresse**); `plano de saúde` / `assistência médica` (benefício); nome de documento (prontuário, atestado, laudo, certidão de óbito); nome do exame (ressonância, ultrassonografia, hemograma — marque só o achado)
- ❌ agregados e temas sem titular (palestra, prevalência, campanha)
- ✅ saúde: CID **com código** (`[CID-10 Z73.0]`, não `[CID-10]` sozinho), tipo sanguíneo (só valor), causa mortis, deficiência, sintoma concreto (`fadiga crônica` com relato do titular), vício com vínculo, diagnóstico, tratamento — **diversificar** (não só burnout/fibromialgia)

**Anti-contaminação (hard− local ≠ segmento vazio)**

Um trecho negativo (`estresse organizacional`, `sem CID especificado`, perícia/avaliação sem achado, palestra/campanha) **não** autoriza zerar o segmento se noutro trecho houver afirmação de atributo/cuidado. Avalie **span a span**.

| Texto (mesmo segmento) | Gold |
|------------------------|------|
| `quadro de ansiedade generalizada, mas sem CID… relatou estresse organizacional e fadiga crônica` | ✅ `[ansiedade generalizada]` · ✅ `[fadiga crônica]` · ❌ `estresse organizacional` · ❌ `CID` sem código |
| só `clima de estresse organizacional` / palestra de redução de ansiedade (coletivo) | ❌ nenhum |
- ✅ vida sexual/gênero: orientação, identidade, transição; `[nome social]` (`DADO_SAUDE…`) com vínculo; o valor do nome → `NOME_PESSOA` (dois spans se os dois aparecerem)

**Exemplos narrativos**

- “O prontuário médico do servidor Pedro confirmou diagnóstico de Diabetes Mellitus tipo 2.” → ✅ `[Diabetes Mellitus tipo 2]` (não marcar `prontuário` nem `diagnóstico de`).
- “A funcionária iniciou `[tratamento de saúde mental]` após o diagnóstico.”
- “O colaborador faz uso de `[antidepressivos]` regularmente.” (`uso de` → fora; span = o fármaco)
- “solicitou uso de nome social” → ✅ `[nome social]` (`DADO_SAUDE…`; `uso de` → fora).
- “A funcionária utiliza o nome social Caio.” → ✅ `[nome social]` (`DADO_SAUDE…`) e `[Caio]` (`NOME_PESSOA`).
- “histórico de ansiedade generalizada” → ✅ `[ansiedade generalizada]` (`histórico de` → fora)
- “Foi necessário `[acompanhamento psiquiátrico]` quinzenal.”
- “O laudo indica necessidade de `[sessões de hemodiálise]`.” → marca o tratamento; não o `laudo`.
- “depressão crônica (CID F32.9)” → ✅ `[depressão crônica]` e `[CID F32.9]` (dois spans).
- “Causa da morte: choque séptico, sepse, insuficiência cardíaca.” → ✅ `[choque séptico]`, `[sepse]`, `[insuficiência cardíaca]`.
- “O funcionário Carlos se autodeclarou homossexual e solicitou uso de nome social.” → ✅ `[homossexual]` e `[nome social]`.
- “foi alvo de piadas por sua orientação sexual, declarando-se bissexual.” → ✅ `[orientação sexual]` e `[bissexual]`.
- “Orientação Sexual: Heterossexual” / “Identidade de Gênero: Masculino” (ficha) → ✅ `[Heterossexual]` e `[Masculino]` (rótulos do campo fora).
- “A empresa oferece plano de saúde e palestras sobre bem-estar emocional.” → ❌
- “O relatório técnico analisou níveis médios de estresse entre trabalhadores do setor de RH.” → ❌ (agregado; ver **Estresse**)
- “reclamante relatou estresse após mudança de setor” → ✅ `[estresse]` · “reclamou do estresse do setor” → ❌

##### OPINIAO_POLITICA — regras detalhadas

Posicionamento político (opinião, militância, voto, pejorativo) **e/ou filiação** política, sindical ou a movimento social, de uma **pessoa específica**. Sem vínculo pessoal, não marcar. Aplica **Meta × Valor** (Regra 1).

Este rótulo cobre **dois eixos** com o mesmo peso:

1. **Opinião / posicionamento** — o que a pessoa defende, critica ou declara no campo político-ideológico  
2. **Filiação** — vínculo formal ou informal a **partido**, **sindicato** ou **movimento social/político**

**Fronteira**

Marque o que revela *qual* posição/filiação a pessoa tem, ou *que* ela tem atributo político/sindical (meta). Não marque enumeração da LGPD, namoro com “política” de RH/empresa, nem órgãos de segurança do trabalho (CIPA).

**Preferência de diversidade (anotação e síntese):** equilibrar **(i)** papel/filiação sindical (`dirigente sindical`, `representante sindical`, `filiado ao Sindicato…`), **(ii)** filiação/rótulo partidário (**variar** partidos — não só PT) e **(iii)** posição/voto/pauta. **Não** monopolizar o template `filiado ao PT` / `filiado ao Partido dos Trabalhadores`. Nome de sindicato **sozinho** (sem vínculo pessoal) → `ORGANIZACAO`, nunca `OPINIAO_POLITICA`.

**O que entra (inclusão)**

Com vínculo (nome, pronome, reclamante, servidor, “sua/dele”, etc.):

**A) Filiação política (partido / organização política)**

- `filiado ao Partido dos Trabalhadores (PT)`, `filiação ao PDT`, `militante do PSOL`, `filiado ao MDB`, `filiada ao NOVO` (diversificar siglas)
- `contribuía mensalmente com o diretório municipal` (no contexto de partido)
- `associada ao Movimento Brasil Livre (MBL)`, `membro do MBL`
- Cargo/papel político-partidário pessoal: `militante ativo`, `dirigente do diretório` (com o partido/movimento no contexto)

**B) Filiação sindical**

- `membro do Sindicato dos Professores…`, `filiado ao Sindicato dos Bancários`
- `dirigente sindical`, `representante sindical`, `delegado sindical`, `diretor(a) de base`, `presidente do sindicato` **sempre que atribuídos a pessoa natural, inclusive em atas de audiência** (`Sindicato X, representado(a) pelo(a) representante sindical Sr.(a)...`)
- `contribuição para a CUT` / `Força Sindical` (com vínculo da pessoa)
- `militante ativo nas manifestações do sindicato de sua categoria`
- ❌ Nome isolado do sindicato como ente/parte (`Sindicato dos Metalúrgicos` no cabeçalho/intimação) → `ORGANIZACAO`

**C) Opinião / posicionamento / voto**

- Intenção ou declaração de voto/apoio: `[votaria em candidatos de esquerda]`, `[apoiou o candidato Jair Bolsonaro]`, `[votou em Marina Silva para o Senado]`, `[apoiou a candidatura de Marcos Vinícius Tavares (PT) para o cargo de vereador]`
- Exercício de mandato eletivo político atribuído a pessoa natural (`foi [vereador]`, `foi [vice-prefeito]`, `ex-[prefeito]`, `[mandato de deputado]`), ficando fora apenas referências administrativas impessoais ao órgão/autoridade (`ofício do Prefeito Municipal`)
- Defesa/crítica a política **pública / de governo / de Estado**: `[defendia as cotas raciais]`, `[criticava a política de desmatamento]`, `[contra a reforma da previdência]`
- Militância em movimento social com pauta política/trabalhista: `[participa de movimentos sociais em defesa dos direitos trabalhistas]` (com vínculo e pauta). Para greve/protesto/assembleia → ver bloco dedicado abaixo
- Petição / publicação em rede com posicionamento político vinculado à pessoa (`[carta de apoio à candidatura de Tereza Lins para a diretoria do sindicato local]`, `[manifesto de apoio à candidatura de Tadeo Silva para a prefeitura local]`)

**Greve / protesto / assembleia (regra operacional)**

Participar de evento coletivo **não** é, por si, opinião política. No JT, assembleia e greve misturam fato laboral e militância — use os gatilhos abaixo.

| Situação | Decisão | O que marcar |
|----------|---------|--------------|
| Greve / protesto / manifestação com **pauta política ou sindical explícita** (contra reforma, em defesa de direitos, convocada pelo sindicato com pauta) | ✅ | span da participação/pauta (`[greve]` / `[protesto contra a reforma…]` / span coeso) |
| Greve / protesto **sem** pauta nem filiação/militância no trecho | ❌ | — (fato noticioso ou participação vazia) |
| Notícia genérica de greve **sem titular** | ❌ | — |
| `assembleia da categoria` / assembleia ordinária **sozinha** | ❌ | fato laboral/procedimental — **não** marcar `[assembleia da categoria]` |
| Assembleia **com** filiação, militância ou posição no trecho (`dirigente sindical`, `filiado`, `como delegado`) | ✅ | marque a **filiação/papel/posição** (preferível); a assembleia sozinha continua fraca demais como span único |
| Só meta de filiação no mesmo texto (`sua filiação sindical`) | ✅ | `[filiação]` / `[filiação sindical]` — **não** use a assembleia como substituto da meta |

**Decisões únicas**

| Texto | Gold |
|-------|------|
| `participou da assembleia da categoria em 20/02/2026` | ❌ nenhum `OPINIAO` (só `[20/02/2026]` como `PERIODO_TEMPO` se anotar data) |
| `participou da assembleia da categoria em 20/02/2026, na condição de dirigente sindical` | ✅ `[dirigente sindical]` · `[20/02/2026]` (`PERIODO_TEMPO`) · ❌ não marque só `[assembleia da categoria]` |
| `aderirou-se à greve deflagrada pelo sindicato contra a reforma trabalhista` | ✅ (pauta explícita) |
| `faltou ao serviço durante a greve` (sem pauta/filiação) | ❌ |

**D) Pejorativo / rótulo político atribuído à pessoa**

- `comunista`, `petista`, `bolsonarista`, `bolsonarista convicto`, `ecochato`, `cidadã de bem`, `antagonista do sistema`, `mentalidade subversiva` — quando atribuem posição política a alguém
- Rótulo político + xingamento genérico colado (`petista vagabundo`, `petista vagabunda`, `comunista safado`): marque **só o rótulo político** (`[petista]`, `[comunista]`); o adjetivo pejorativo fica **fora** do span

**E) Meta com vínculo e sem valor concreto no trecho**

Confirma que a pessoa **tem** o atributo (mesmo sem nomear partido/sindicato):

- `sua opinião política`, `suas opiniões políticas`, `posicionamento político`
- `sua filiação partidária`, `sua filiação sindical`, `sua filiação política`
- **`sua filiação` / `sua filiação.`** — ✅ meta: o possessivo já indica que o titular é filiado. Marque `[filiação]`
- ❌ `filiação` **sem** vínculo possessivo/pessoal (ex.: “controles internos de filiação”, lista LGPD, rótulo de campo vazio)

Se na **mesma** menção vier o valor (`sua filiação ao PT`, `sua filiação, sendo petista`): na **prosa**, marque o rótulo **e** o valor (ou um span coeso `[filiação ao PT]`). Na **ficha** (`Partido: PT`) → só o valor.

Se o contexto da filiação for **religioso** (`sua filiação e prática religiosa…`) → `CONVICCAO_RELIGIOSA`, não OPINIAO.

**O que não entra (exclusão — mesmo com pessoa perto)**

| ❌ Não marcar | Motivo |
|--------------|--------|
| Lista LGPD: `… convicção religiosa, opinião política, filiação a sindicato…` | Enumeração normativa, sem atributo do titular |
| Teses jurídicas, súmulas e ementas abstratas (`Súmula 369 do TST`, `art. 543 da CLT`, `art. 8º, VIII, da CF`, ementa genérica sobre `movimento paredista`) sem pessoa natural identificada | Enunciado normativo/jurisprudencial abstrato, sem titular identificável |
| Expressões hipotéticas ou neutras (`filiação ou não`, `eventual filiação`) | Não revelam se a pessoa é ou não filiada |
| **CIPA** / `membro da CIPA` / `eleição para a CIPA` / `estabilidade de membro da CIPA` | Comissão de segurança do trabalho / estabilidade CLT — **não** é filiação política nem sindical |
| Previdência / fundo: `FUNCEF`, `PREVI`, `filiado ao plano de previdência` | Vínculo previdenciário, não político |
| Associação profissional/de classe **sem** natureza sindical/política (`Anajustra`, instituto social, clube) | Associação ≠ partido/sindicato/movimento político |
| Crítica só à **gestão interna** da empresa (jornada, metas, política interna de RH) | Não é opinião política (ver exemplos) |
| Sindicato/partido como réu, empregador, local de prestação de serviços terceirizados (`barbeiro`, `manutenção`) ou fundo assistencial (`Fundo de desempregados...`), **sem** filiação/posição do titular | → `ORGANIZACAO` (ou `O` se termo genérico como `Partido Político` / `sindicato` empregador) |
| Figura histórica / terceiro sem ser o titular do segmento (ex.: Zumbi, Stallman, “Senador X — PT/RS” só como autor de ato) | Não é opinião/filiação do reclamante/servidor do texto |
| `pt` em URL (`view=pt`), sigla ambígua sem contexto de partido | Não é Partido dos Trabalhadores |
| Palestra/treinamento genérico sobre “cidadania” / “democracia” sem posição da pessoa | Tema institucional |
| Enquadramento sindical / representação sindical de categoria (`enquadramento sindical`, `representação sindical do reclamante no Sindicato X`, CCT/ACT por atividade preponderante) sem filiação/mandato pessoal | Regra trabalhista de categoria — não é filiação pessoal nem `OPINIAO_POLITICA`; o nome do sindicato citado como ente representativo da categoria → `ORGANIZACAO` *(marcar `OPINIAO_POLITICA` apenas para mandato/cargo pessoal, ex. `[mandato de representação sindical]`)* |
| `filiação` sem possessivo/vínculo pessoal (“registros de filiação”, campo vazio) | Rótulo administrativo / tema — não confirma atributo do titular |
| `assembleia da categoria` / assembleia ordinária / `assembleia geral` **sem** filiação/militância/posição | Fato laboral — ver **Greve / protesto / assembleia** |
| Greve/protesto **sem** pauta política/sindical nem filiação/militância | Participação vazia / notícia — ver bloco operacional |

**Meta × Valor**

Aplica o **Teste da meta** (Regra 1): só marque meta se o texto **afirma atributo político/sindical do titular** — não procedimento de RH nem tema normativo.

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| Valor concreto (partido, sindicato, rótulo, voto) | ✅ | `[filiado ao PT]`, `[bolsonarista]`, `[votaria em candidatos de esquerda]` |
| Meta com vínculo, **sem** valor na menção | ✅ | `ofensas sobre sua [opinião política]`; `registro de sua [filiação sindical]`; `em virtude de sua [filiação]` (contexto político/sindical) |
| Rótulo + valor na **prosa** | ✅ **os dois** (ou span coeso de filiação) | `sua [filiação], sendo [petista]`; preferir `[filiação ao PT]` quando o texto já cola rótulo+ente |
| Ficha `Partido: PT` | ✅ **só o valor** | `[PT]` |
| `filiação` sem vínculo **ou** só procedimento institucional | ❌ | “controles internos de filiação” / lista LGPD / “política de registro de filiação partidária” |
| Composto já específico | ✅ um span | `[filiação ao Partido dos Trabalhadores (PT)]`, `[bolsonarista convicto]` |
| Meta **colada** ao conteúdo da posição (`em favor de`, `sobre`, `de esquerda`, adjetivo político…) | ✅ **um** span composto · ❌ não só a meta | `[opiniões políticas em favor de uma reforma agrária radical]` · `[opiniões políticas de esquerda]` · ❌ só `[opiniões políticas]` quando o texto já traz o complemento |
| Verbo leve + possessivo antes da meta | ❌ fora do span | `expressar publicamente suas [opiniões políticas em favor de…]` · `expressava [opiniões políticas conservadoras]` |

**Span mínimo**

| Fora do span | Dentro |
|--------------|--------|
| Verbos leves/declarativos (“declarou [ser/seu]”, “manifestou [seu]”, “expressou [sua]”, “afirmou ter”, “assinou a”, “foi chamado de”, “conhecido como”), `eleito(a)` (antes ou depois do cargo: `foi eleito [dirigente sindical]`, `[dirigente sindical] para o qual foi eleito`), possessivo `seu/sua/suas` e pronome oblíquo `se` antes de `filiado/associado/associar/filiou` (`tinha se filiado no...`) | o núcleo substantivo ou adjetivo do posicionamento/filiação — incluindo substantivos de tomada de posição como `apoio`, `adesão` e `oposição` + preposição (`[apoio explícito à chapa oposicionista]`, `[adesão à campanha do candidato...]`, `[oposição à reforma...]`), além de `[voto em candidatos do partido Novo]`, `[carta/manifesto/petição de apoio à candidatura...]`, `[filiado no Sindicato dos Trabalhadores Rurais de Serra Redonda]`, `[dirigente sindical]`, `[mandato sindical]`. Já verbos de ação política direta (`votou/votar/votado`, `apoiou/apoiar/apoiado`, `defendeu`, `militou`, `discursou`, `distribuiu panfletos`) **entram** no span (`[votou em candidato do Partido Verde]`, `[apoiou a candidatura de...]`) |
| Xingamento genérico colado ao rótulo (`vagabundo`, `vagabunda`, `safado`, `preguiçoso`…) | só o rótulo político (`[petista]` em `petista vagabunda`) |
| “participou da/de”, “participar da/de”, “participei da/de” (verbo de participação) | o evento/filiação **quando anotável** (`assembleias sindicais` / greve com pauta; assembleia ordinária sozinha → ver restrição greve/assembleia) |
| `membro`, `filiado(a)`, `militante`, `dirigente sindical`, `delegado(a) sindical`, `representante sindical` e `integrar/integra/integrou/integrado/integrando` (+ nome do sindicato/partido e seu topônimo colados) | **entram num único span coeso** (`[filiado no Sindicato dos Trabalhadores Rurais de Serra Redonda]`, `[dirigente sindical no Sindicato dos Químicos de Joinville]`, `[membro do Sindicato dos Professores do Estado da Paraíba]`, `[integrou a chapa proporcional do Partido Socialista Brasileiro (PSB)]`). ❌ Não cortar o nome do sindicato após `dirigente/representante/delegado sindical` e ❌ não partir a cidade/UF que integra o nome do sindicato como `PAIS_ESTADO_CIDADE` (só separar em `PAIS_ESTADO_CIDADE` se houver locução destacada após o nome, como `, no Estado da Paraíba` ou `com sede em João Pessoa`) |
| Cargo/função disputado e especificador do candidato, cargo ou greve (`para o cargo de vereador/prefeito`, `ao Senado`, `à prefeitura de X`, `para a direção do sindicato`, `do candidato a prefeito da cidade`, `no candidato do patrão`, `da categoria`, `dos servidores do tribunal`, `do setor`, `do setor de saúde`) | **entram no mesmo span** de `OPINIAO_POLITICA` (`[apoiou a candidatura de Lúcia Farias (PSD) para o cargo de prefeita]`, `[votou no candidato a prefeito da sua cidade]`, `[não votar no candidato do patrão]`, `[apoio à pauta de greve dos servidores do tribunal]`, `[apoio à greve geral da categoria]`, `[liderado a assembleia de greve do setor]`) |
| Adjuntos de evento eleitoral/tempo/lugar/qualificadores genéricos ao final (`local`, `pessoal`, `na frente da empresa`, referência final à pessoa `de [Nome]`, `nas eleições [municipais/gerais/sindicais]`, `na última eleição`, `no [último] pleito`, `durante as eleições / a campanha eleitoral`, `no expediente`, `em via pública`) | **ficam fora do span** de `OPINIAO_POLITICA`, parando logo após o candidato/partido/cargo (`[dirigente da entidade sindical] local`; `[filiação partidária] de Jorge`; `[defender o candidato do PT]` `nas eleições de` `[2024]`; `[votado na candidata a vereadora Marta Siqueira]` `nas eleições municipais de` `[2024]`). *Exceção única:* quando `nas eleições...` / `durante a campanha...` for o único complemento político do verbo (`[votou nas eleições municipais]`, `[distribuiu panfletos em praça pública durante a campanha eleitoral]`) |
| Ano / data (`em 2022`, `de 2024`, `desde 2015`, `em 20/02/2026`, `de março de 2023`) colados ao evento, eleição, campanha ou filiação | → **`PERIODO_TEMPO` à parte** (as preposições `em`, `de`, `desde` ficam fora dos dois spans: ex. `[defender o candidato do PT]` `nas eleições de` `[2024]`; `[filiado ao Partido dos Trabalhadores (PT)]` `desde` `[2015]`; `[integrou a chapa proporcional do partido]` `em` `[2022]`) |
| Nome do documento (`ficha de filiação`, `ata sindical`) | o conteúdo (partido/sindicato/posição), se houver |
| Rótulo de formulário `Opinião política:` / `Partido:` | só o valor preenchido |

Preferir span coeso de filiação/composição: `[filiado ao Sindicato dos Bancários]`, `[membro do Sindicato dos Professores do Estado da Paraíba]`, `[integrou a chapa sindical]`, `[integra a diretoria do sindicato da categoria]`, não só o nome do ente/chapa se o texto traz “filiado ao / membro do / integrou a…”.

Para assembleia/greve, siga o bloco **Greve / protesto / assembleia** (não use o verbo “participou” para forçar span no evento se faltarem os gatilhos).

**ORGANIZACAO × OPINIAO_POLITICA**

| Situação | Label |
|----------|--------|
| Nome do **sindicato** isolado / sem vínculo com pessoa | **ORGANIZACAO** |
| Sindicato com **qualquer indício** de vínculo pessoal (filiado, membro, dirigente, “seu sindicato”, etc.) | **OPINIAO_POLITICA** (span pode incluir o nome do sindicato) |
| Pessoa filiada / militante / dirigente de partido ou movimento | **OPINIAO_POLITICA** (span pode incluir o nome do ente) |
| Partido/sindicato como empregador, réu, autor coletivo, **sem** vínculo de filiação do titular | **ORGANIZACAO** |
| Ambos no texto (ex.: empresa + filiação sindical) | spans distintos |

**Fronteira com CONVICCAO_RELIGIOSA**

| Texto | Label |
|-------|--------|
| `evangélico` / `dizimista na igreja` | CONVICCAO_RELIGIOSA |
| `sua filiação e prática religiosa na comunidade islâmica` | **CONVICCAO_RELIGIOSA** (`[filiação]` e/ou prática — contexto de fé) |
| `em virtude de sua filiação` (contexto de sindicato/partido no texto) | **OPINIAO_POLITICA** |
| `votaria em candidatos que defendessem valores cristãos` | **OPINIAO_POLITICA** (voto) |
| `petista` e `católico` no mesmo texto | OPINIAO + CONVICCAO (dois spans) |

**Fronteira crítica interna × política pública**

| Texto | Decisão |
|-------|---------|
| Crítico à **gestão da empresa** / metas / jornada interna | ❌ |
| Crítico à **reforma trabalhista do governo** / desmatamento / cotas / previdência pública | ✅ |
| Manifestação “contra flexibilização de jornada” no contexto de **pauta sindical/governo** | ✅ |
| “reclamou da política interna de ponto eletrônico” | ❌ |

**Formulário / RH**

1. `Partido: PT` / `Filiação partidária: PDT` → só o valor (`[PT]`, `[PDT]`).  
2. `Opinião política: Não Informado` → ❌.  
3. Campo “filiação sindical” preenchido com nome do sindicato → marque o **valor** (nome / “filiado ao…”).

**Casos limítrofes**

| Caso | Decisão |
|------|---------|
| CIPA | ❌ sempre como OPINIAO (segurança do trabalho). Representação sindical de verdade → sindicato/CUT etc. |
| Greve / protesto / assembleia | Seguir **somente** o bloco **Greve / protesto / assembleia** (assembleia ordinária sozinha ❌; greve sem pauta ❌) |
| `militância` / `militante` isolados | ✅ meta fraca só com vínculo claro de pauta política/sindical; preferir completar com o objeto (`militante do PT`) |
| Associação de servidores + autorização para ação coletiva | ⚠️ só se for sindicato/movimento político; associação meramente associativa/profissional → ❌ |
| Pejorativo político | ✅ com alvo pessoal; ❌ uso metafórico sem pessoa |
| Figura histórica / terceiro (Zumbi, Stallman, parlamentar só como autor de norma) | ❌ não é atributo do titular do segmento |
| Nome do sindicato isolado | ❌ `OPINIAO` · ✅ `ORGANIZACAO` |

**Exemplos narrativos**

- “defendia as cotas raciais como política de inclusão social.” → ✅ `[defendia as cotas raciais]` (ou span coeso do posicionamento)
- “criticava abertamente a política de desmatamento adotada pelo governo.” → ✅
- “fervoroso defensor de pautas ambientais e de sustentabilidade.” → ✅
- “se posicionava… como um ‘antagonista do sistema’.” → ✅
- “chamavam de ‘comunista’ e ‘ecochato’.” → ✅ `[comunista]` e `[ecochato]`
- “petista vagabunda” / “comunista safado” → ✅ `[petista]` / `[comunista]` (xingamento genérico fora)
- “`cidadã de bem`” / “`bolsonarista convicto`” → ✅
- “mentalidade subversiva” → ✅
- “participa regularmente de movimentos sociais em defesa dos direitos trabalhistas.” → ✅
- “membro do Sindicato dos Professores do Estado da Paraíba.” → ✅
- “o reclamante é dirigente sindical / representante sindical.” → ✅ `[dirigente sindical]` / `[representante sindical]`
- “militante ativo nas manifestações do sindicato de sua categoria.” → ✅
- “participou da assembleia da categoria em 20/02/2026.” → ❌ · “…na condição de dirigente sindical” → ✅ `[dirigente sindical]` (não a assembleia sozinha)
- “aderirou-se à greve do sindicato contra a reforma trabalhista.” → ✅ · “faltou durante a greve” (sem pauta/filiação) → ❌
- “filiado ao Partido dos Trabalhadores (PT)” e “contribuía mensalmente com o diretório municipal.” → ✅ ambos · também ✅ `filiado ao MDB` / `militante do PSOL` (diversificar)
- “associada ao Movimento Brasil Livre (MBL).” → ✅
- “Zumbi dos Palmares, líder na luta contra a escravidão” (menção histórica) → ❌
- “Intime-se o Sindicato dos Metalúrgicos, na qualidade de terceiro.” → ❌ `OPINIAO` (ente → `ORGANIZACAO`)
- “ofensas sobre sua opinião política” → ✅ `[opinião política]` (meta)
- “em virtude de sua filiação” (contexto sindical/partidário, sem nomear o ente) → ✅ `[filiação]` (meta — confirma que é filiado)
- “sua filiação ao PT” → ✅ valor específico (não marque só o rótulo genérico além do necessário; preferir `[filiação ao PT]` ou `[PT]`)
- “filiado à FUNCEF” → ❌ (previdência)
- “membro da CIPA” / “eleição para a CIPA” → ❌
- “crítico à gestão da empresa e às novas políticas internas de controle de jornada.” → ❌
- “origem racial, convicção religiosa, opinião política” (lista LGPD) → ❌

##### ORIGEM_RACIAL_ETNICA — regras detalhadas

Cor, raça, etnia, povo ou ascendência/ancestralidade de uma **pessoa específica** — por autodeclaração, identificação de terceiros, pejorativo ou discriminação. Sem vínculo pessoal, não marcar. Aplica **Meta × Valor** (Regra 1).

Alinha-se ao dado sensível de **origem racial ou étnica** (LGPD art. 5º, II): categorias de cor/raça (padrão IBGE), povos/etnias e ascendência. **Não** cobre origem só geográfica/regional (nordestino, sulista) nem nacionalidade (`brasileiro` → `NACIONALIDADE`).

**Fronteira**

Marque o que revela *qual* cor/raça/etnia/povo a pessoa tem. Não marque meta genérica sem valor (`sua origem racial`, `sua etnia`, `sua cor`, `cor da pele` isolados), enumeração da LGPD, metáfora idiomática/científica, nome de campanha (`Janeiro Branco`) nem organização/movimento sem atribuir a cor/raça à pessoa.

**Preferência de diversidade (anotação e síntese):** equilibrar **(i)** valores IBGE/ficha (`preto`/`pardo`/`branco`/`amarelo`/`indígena`, `NEGRO(A)`, `PARDO(A)`, `BRANCO(A)`), **(ii)** `negro`/`negra` com vínculo, **(iii)** pejorativo com alvo, **(iv)** `moreno`/`morena` e fenótipo com vínculo pessoal (LGPD), **(v)** quilombola/povo/ascendência. **Não** monopolizar `negra` + `quilombola`. Span mínimo: em `mulher negra` / `homem pardo` / `mulher morena` marque só `[negra]` / `[pardo]` / `[morena]`.

**O que entra (inclusão)**

Com vínculo (nome, pronome, reclamante, servidor, “sua/dele”, etc.):

**A) Valor — cor/raça (autodeclaração ou atribuição)**

- Categorias IBGE e variantes: `preto`, `preta`, `pardo`, `parda`, `branco`, `branca`, `amarelo`, `amarela`, `indígena`
- Valores e variantes: `negro`, `negra`, `negro(a)`, `pardo(a)`, `branco(a)`
- Em sintagmas com gênero/papel (`homem negro`, `mulher negra`, `homem pardo`, `pessoa parda`, `mulher indígena`): marque **só** a cor/raça/etnia (`[negro]`, `[negra]`, `[pardo]`, `[parda]`, `[indígena]`) — `homem`/`mulher`/`pessoa` ficam **fora** (span mínimo; não misturar eixo de gênero no rótulo de origem)
- Outros rótulos de cor/raça com vínculo: `afrodescendente`, `afro-brasileiro`
- `moreno` / `morena` e fenótipo racial **quando denotam cor/raça da pessoa** → ✅; ver bloco **Moreno e fenótipo** (Teste da cor)

**B) Valor — etnia / povo / comunidade**

- `quilombola`, `comunidade quilombola` (com vínculo da pessoa) — anotar quando couber, sem ser o único template de síntese
- Etnia/povo nomeado: `etnia Guarani`, `etnia Guarani-Kaiowá`, `Potiguara`, `Kaingang`, `Pataxó`, `povo cigano` / `comunidade cigana`
- Ascendência/ancestralidade concreta: `ascendência africana`, `ascendência indígena`, `ascendência asiática`, `descendente de indígenas Pataxó`, `descendente de japoneses`, `origem afro-brasileira`

**C) Pejorativo / insulto racial ou étnico**

- Termo racial/étnico (ou estereótipo racial) atribuído à pessoa: `negro`, `negra`, `neguinho`, `índio`, `índia`, `macaco`, `crioulo`, `moreno`, `morena` — ✅
- Termo racial + xingamento genérico colado (`negro preguiçoso`, `negra preguiçosa`, `índio preguiçoso`, `negro burro`, `negra fedorenta`, `moreno problemático`): marque **só o termo racial/étnico** (`[negro]`, `[índio]`, `[negra]`, `[moreno]`); o adjetivo pejorativo fica **fora** do span

**D) Moreno e fenótipo (LGPD art. 5º, II — só cor/raça/etnia da pessoa)**

Fundamento: a LGPD (art. 5º, II) protege **origem racial ou étnica**. O léxico `moreno`/`morena` (e fenótipos correlatos) **só** entra nesse rótulo quando o trecho se refere à **cor da pele / raça / fenótipo racial-étnico da pessoa identificada** — não quando “moreno” descreve outra coisa (objeto, bebida, cabelo só como estética cromática sem leitura de raça, sobrenome, animal, metáfora).

**Teste da cor (obrigatório antes de marcar):** o span responde *de que cor/raça/etnia é a pessoa*?  
- **Sim** (cor da pele, raça, fenótipo racial) → ✅ `ORIGEM_RACIAL_ETNICA`, mesmo em tom neutro, cadastral, apelido ou identificação visual.  
- **Não** (outra acepção de “moreno” / outro referente) → ❌ neste rótulo.

Aplica **quando passar no Teste da cor**: `moreno` / `morena`, `pele morena`, `fenótipo moreno`, `cabelo crespo`, `pele escura`, `traços afro` (e equivalentes com leitura de cor/raça/etnia da pessoa).

| Situação ✅ (cor/raça da pessoa) | Exemplo → Gold |
|----------------------------------|----------------|
| Qualificação / aposto de cor | `o reclamante, moreno, trabalha…` → `[moreno]`; `a reclamante, mulher morena, ajuizou…` → `[morena]` (`mulher` fora) |
| Cadastro / ficha / perfil de cor | `mulher morena` no cadastro funcional → `[morena]`; `fenótipo moreno` para foto/crachá → `[moreno]` (`fenótipo` fora); `morena carioca` em perfil de aparência → `[morena]` |
| Apelido descritivo de cor | `meu colega moreno` → `[moreno]`; `o moreno do almoxarifado` → `[moreno]`; `aquele moreno problemático…` → `[moreno]` (`problemático` fora) |
| Autodeclaração / identificação de cor | `autodeclarou-se moreno` → `[moreno]`; `se identifica como morena` → `[morena]` |
| Discriminação / ofensa pela cor | `não contratou porque era moreno` → `[moreno]`; `chamou-o de moreno e recusou a promoção` → `[moreno]` |
| Fenótipo racial da pessoa | `zoavam o cabelo crespo` → `[cabelo crespo]`; `ataques… por causa da pele escura` → `[pele escura]`; `mestiça, com traços indígenas e africanos` → `[mestiça]` e `[traços indígenas e africanos]` |
| Contraste com IBGE | `RAÇA/COR: PARDO(A); … “sou moreno”` → `[PARDO(A)]` e `[moreno]` |

**Não marque** (`moreno`/afins **sem** denotar cor/raça da pessoa):

| ❌ Padrão | Exemplo |
|----------|---------|
| Objeto / bebida / produto / cor material | `café moreno`; `açúcar moreno`; `tom moreno da parede`; `couro moreno` |
| Sobrenome / nome próprio / animal / marca | `Sr. Moreno`; `João Moreno`; `o cão Moreno` |
| Cabelo só como cor estética, **sem** leitura de raça/pele da pessoa | `pintou o cabelo de moreno`; `luzes no cabelo moreno` (coloração) |
| Bronzeamento / efeito solar sem leitura de cor/raça | `pele escura por causa do sol` |
| Metáfora / vestimenta / objeto racializado sem atributo pessoal | `mercado negro`; `homem de preto` (roupa) |
| Agregado sem titular | `servidores morenos` só como coletivo estatístico |

**Decisões únicas**

| Texto | Gold |
|-------|------|
| `o reclamante, moreno, trabalha no almoxarifado` | ✅ `[moreno]` (cor da pessoa) |
| `a reclamante, mulher morena, ajuizou…` / `morena no cadastro funcional` | ✅ `[morena]` (cor da pessoa) |
| `aquele moreno problemático do almoxarifado` | ✅ `[moreno]` (cor; `problemático` / `do almoxarifado` fora) |
| `chamou-o de moreno e recusou a promoção` | ✅ `[moreno]` |
| `autodeclarou-se moreno` | ✅ `[moreno]` |
| `preto no formulário; no depoimento disse ser moreno` | ✅ `[preto]` e `[moreno]` |
| `preferiu o café moreno` / `Sr. Moreno assinou` | ❌ (não é cor/raça da pessoa) |
| `pele escura por causa do sol` | ❌ |
| `sofria piadas por causa do cabelo crespo` | ✅ `[cabelo crespo]` (fenótipo racial) |

Categorias IBGE (`preto`, `pardo`, `branco`, `amarelo`, `indígena`) e `negro`/`negra` seguem as regras A/C. Para `moreno`/`morena`, o **Teste da cor** substitui qualquer “gatilho” extra de ofensa: vínculo pessoal + denotação de cor/raça bastam; outras acepções ficam de fora.

**E) Termos genéricos / meta sem valor concreto (não marcar)**

Termos que apenas nomeiam a categoria abstrata, **sem** revelar qual é a cor, raça, etnia ou ascendência da pessoa, **não** devem ser marcados:

- ❌ `sua origem racial`, `sua origem étnica`, `sua cor`, `sua raça`, `sua etnia`, `sua ancestralidade`, `sua ascendência`
- ❌ `origem racial`, `cor`, `etnia`, `cor da pele`, `cor de sua pele` isolados sem valor racial/étnico associado
- Se na menção vier o valor (`sua origem racial, sendo pardo`), marque **apenas o valor**: `[pardo]`. Na **ficha** (`Cor da Pele: Preta`) → apenas `[Preta]`. Em `homem pardo` / `mulher negra` → apenas `[pardo]` / `[negra]` (gênero fora).

**O que não entra (exclusão — mesmo com pessoa perto)**

| ❌ Não marcar | Motivo |
|--------------|--------|
| Lista LGPD: `… origem racial ou étnica, convicção religiosa, opinião política…` | Enumeração normativa, sem atributo do titular |
| Metáfora / idioma / ciência: `mercado negro`, `buraco negro`, `lista negra`, `humor negro`, `a situação está preta` | Sem referência racial pessoal |
| Vestimenta / cor de objeto: `homem de preto` (roupa), `carro preto`, `caneta preta` | Não é cor/raça da pessoa |
| `pele escura por causa do sol` (bronzeamento, sem leitura racial) | Sem atribuição de origem racial/étnica |
| **Origem só regional:** `nordestino`, `origem nordestina`, `ascendência nordestina`, `sotaque nordestino`, `sulista` | Região ≠ raça/etnia LGPD. Se o mesmo trecho trouxer raça (`pardo` + “origem nordestina”), marque **só** a raça/etnia |
| Nacionalidade / país: `brasileiro`, `haitiano`, `japonês` (como nacionalidade) | → `NACIONALIDADE` (ou não marcar se for só gentílico de país sem leitura étnica pessoal) |
| Campo vazio / rótulo de formulário sem valor: `RAÇA/COR:` (em branco), “autodeclaração de raça/cor” como nome do documento | Sem valor preenchido |
| Campanha / evento: `Janeiro Branco`, “Campanha Janeiro Branco” | Nome de campanha de saúde mental, não cor/raça |
| Movimento/organização sem atributo pessoal: `Movimento Negro Unificado (MNU)` como ente | → `ORGANIZACAO` / `OPINIAO_POLITICA` se for militância; ❌ ORIGEM só por “Negro” no nome |
| Estatística / tema agregado sem titular: “representatividade negra na gerência”; “servidores negros” (só coletivo) | Sem pessoa específica |
| `raça/cor` só como rótulo de campo (`RAÇA/COR:`) | Fora do span; marca-se o **valor** |

**Meta × Valor**

Para `ORIGEM_RACIAL_ETNICA`, só se marca quando o trecho **revela qual é** o atributo racial/étnico do titular (valor concreto ou composto específico) — nunca meta genérica sem valor.

| Situação | Decisão | Exemplo |
|----------|---------|---------|
| Valor concreto (cor, etnia, povo, pejorativo racial) | ✅ | `[pardo]`, `[negro]` (em `homem negro` ou `negro preguiçoso`), `[negra]` (em `mulher negra`), `[quilombola]` |
| Meta genérica sem valor (`sua origem racial`, `sua cor`, `sua etnia`, `cor da pele` isolados) | ❌ | “ofensas sobre sua origem racial”; “discriminação por sua cor”; “em função da cor de sua pele” |
| Rótulo + valor na **prosa** (`sua origem racial, sendo pardo`) | ✅ **só o valor** | `sua origem racial, sendo [pardo]` |
| Ficha `Cor da Pele: Preta` / `RAÇA/COR: BRANCO(A)` | ✅ **só o valor** | `[Preta]` / `[BRANCO(A)]` |
| Meta sem vínculo / lista LGPD / política institucional | ❌ | “dado pessoal sobre origem racial ou étnica…”; “política de autodeclaração de raça/cor” |
| Composto já específico (etnia/povo/ascendência — **sem** engolir gênero) | ✅ um span | `[descendente de indígenas Pataxó]`, `[etnia Guarani-Kaiowá]`; ❌ `[homem pardo]` → use `[pardo]` |
| `ascendência` / `ancestralidade` / `origem racial` **colados** ao valor (`quilombola`, `africana`, `indígena`, `asiática`…) | ✅ **um** span composto · ❌ não partir em meta + valor vizinhos | `[ascendência quilombola]` · `[ascendência africana]` · `[origem racial asiática]` · ❌ `[ascendência]`+`[quilombola]` |

**Span mínimo**

| Fora do span | Dentro |
|--------------|--------|
| “autodeclarou-se”, “identifica-se como”, “chamou de”, “é um” | o valor / o pejorativo / a etnia |
| **`homem` / `mulher` / `pessoa`** (gênero ou papel) antes de cor/raça/etnia | só a cor/raça/etnia (`[negra]` em `mulher negra`; `[pardo]` em `homem pardo`; `[indígena]` em `mulher indígena`) |
| **“pertencer à”, “pertencente à/ao”, “membro da/do/de uma”, “originária de uma”** (cópula / papel, como “é um”) | a comunidade / o povo (`[comunidade quilombola]`, `[comunidade Xavante]`, `[povo Kaingang]`, com o topônimo se estiver colado: `[comunidade quilombola do Curiaú]`) |
| Xingamento genérico e setor/cargo após o termo (`preguiçoso`, `fedorento`, `do almoxarifado`, `do setor`) | só o termo racial/étnico (`[negro]` em `negro preguiçoso`; `[moreno]` em `moreno problemático`) |
| Rótulo de formulário ou prosa: `RAÇA/COR:`, `Cor da Pele:`, `Raça:`, `cor`, `cor racial`, `fenótipo` | só o valor (`[BRANCO(A)]`, `[Preta]`, `[PARDO(A)]`, `[parda]` em `de cor parda`, `[moreno]` em `de fenótipo moreno`) |
| Nome do documento (“ficha de autodeclaração…”) | o conteúdo, se houver |

**Entra no span** (não cortar): `descendente de…` / `ascendência … do povo …` / `origem indígena do povo …` quando o texto já cola origem e povo — um composto, como `[descendente de indígenas Pataxó]` e `[ascendência indígena do povo Kaingang]`. **Não** incluir `homem`/`mulher`/`pessoa` nesses compostos.

Span mínimo em cor/raça: `[negro]`, `[negra]`, `[pardo]`, `[indígena]` — nunca `[homem negro]` / `[mulher negra]`. Em etnia/povo colados, preferir span coeso sem gênero: `[origem indígena do povo Guarani Kaiowá]`. No formulário, valores distintos no mesmo campo (`NEGRO(A) - PARDO(A)`) → **dois** spans: `[NEGRO(A)]` e `[PARDO(A)]`.

**Fronteira de span (não misturar os dois lados)**

| Texto | Spans |
|-------|--------|
| `afirmando pertencer à comunidade quilombola` | `[comunidade quilombola]` (não `[pertencer à comunidade quilombola]`) |
| `indígena, pertencente à comunidade Xavante` | `[indígena]` e `[comunidade Xavante]` (não um span com `pertencente à`) |
| `mestiça, com traços indígenas e africanos` | **dois** spans: `[mestiça]` e `[traços indígenas e africanos]` (valor + fenótipo com leitura étnica explícita) |
| `aquele moreno problemático do almoxarifado` | `[moreno]` (`problemático` / `do almoxarifado` fora; LGPD com vínculo) |
| `chamou-o de moreno e negou a promoção` | `[moreno]` |
| `homem de origem indígena do povo Guarani` | `[origem indígena do povo Guarani]` (`homem de` fora; composto colado origem+povo) |
| `mulher indígena pertencente ao povo Kaingang` | `[indígena]` e `[povo Kaingang]` (`mulher` e `pertencente ao` fora) |
| `mulher negra` / `homem pardo` | `[negra]` / `[pardo]` |
| `descendente de comunidade quilombola` | **um** span (o `descendente de…` é o valor; não cortar como se fosse “é um”) |

**Formulário / RH / ficha**

1. `RAÇA/COR: BRANCO(A)` → `[BRANCO(A)]` (rótulo fora).  
2. `RAÇA/COR: NEGRO(A) - PARDO(A)` → **dois** spans `[NEGRO(A)]` e `[PARDO(A)]` (negro e pardo são valores separados).  
3. `Cor da Pele: Preta` → `[Preta]`.  
4. `RAÇA/COR:` sem valor / `Não Informado` → ❌.  
5. “apresentou autodeclaração de raça/cor” sem preencher o valor no texto → ❌ (nome do ato/documento).

**NACIONALIDADE × ORIGEM_RACIAL_ETNICA**

| Texto | Label |
|-------|--------|
| `brasileiro`, `brasileira` | **NACIONALIDADE** |
| `haitiano` / `japonês` / `coreana` / `boliviano` como cidadania | **NACIONALIDADE** |
| `coreana no passaporte`, `boliviano no passaporte`, `coreana no registro consular` | **NACIONALIDADE** no gentílico — ❌ não `ORIGEM` |
| `amarela` / `amarelo` na ficha IBGE (cor/raça) ao lado da cidadania | **ORIGEM** na cor; NACIONALIDADE no gentílico do passaporte (dois spans) |
| `japonês de terceira geração` (ascendência) | **ORIGEM_RACIAL_ETNICA** |
| `japonês de assento` (jargão de ofício/produto) | ❌ não marcar |
| `descendente de japoneses`, `ascendência asiática`, `nikkei` (leitura étnica) | **ORIGEM_RACIAL_ETNICA** |
| Ambos no texto | spans distintos |

**ORGANIZACAO / OPINIAO × ORIGEM**

**Regra:** atributo da pessoa ≠ nome do ente. Cor/raça/etnia/povo da pessoa → `ORIGEM_RACIAL_ETNICA`. Nome de movimento/associação ou filiação a eles → `ORGANIZACAO` e/ou `OPINIAO_POLITICA`. No mesmo parágrafo podem coexistir **dois spans, duas labels** — nunca “puxar” a ORIGEM do nome do movimento.

| Situação | Label |
|----------|--------|
| Pessoa é `negra` / `quilombola` / `indígena` | **ORIGEM_RACIAL_ETNICA** |
| `Movimento Negro Unificado`, associação indígena como ente (réu, empregador) | **ORGANIZACAO** — ❌ ORIGEM só por “Negro”/“Indígena” no nome do ente |
| Filiação/militância a movimento/associação | **OPINIAO_POLITICA** (span pode incluir o nome do ente) |
| Pessoa **indígena** + militante de associação indígena (mesmo parágrafo) | **ORIGEM** no atributo (`[indígena]`) **e** **OPINIAO** na militância (`[membro da associação de povos indígenas]` / span coeso) |
| Pessoa **quilombola** + movimento negro / associação quilombola (mesmo parágrafo) | **ORIGEM** em `[quilombola]` **e** **OPINIAO**/**ORGANIZACAO** no ente/militância — ❌ não marcar “Negro” do MNU como ORIGEM dela |

| Texto (mesmo parágrafo) | Spans |
|-------------------------|-------|
| `A reclamante, indígena, é militante da associação de povos indígenas da região` | `[indígena]` (`ORIGEM`) · `[militante da associação de povos indígenas da região]` ou `[associação de povos indígenas da região]` (`OPINIAO` / filiação) |
| `O autor, quilombola, filiou-se ao Movimento Negro Unificado (MNU)` | `[quilombola]` (`ORIGEM`) · `[filiou-se ao Movimento Negro Unificado (MNU)]` ou `[Movimento Negro Unificado (MNU)]` no papel de filiação (`OPINIAO`); ❌ `[Negro]` / “Negro” do nome do MNU como ORIGEM |
| `citado o Movimento Negro Unificado, sem dizer a raça do réu` | só `ORGANIZACAO` no ente · ❌ ORIGEM |

**Casos limítrofes**

| Caso | Decisão |
|------|---------|
| Nordestino / sulista / “origem nordestina” | ❌ sempre como ORIGEM. Se vier junto `pardo`/`negro` → marque só a cor/raça |
| `moreno` / `cabelo crespo` / `pele escura` / `traços afro` | Seguir o bloco **Moreno e fenótipo** (**Teste da cor**: ✅ só cor/raça/etnia da pessoa; ❌ café/sobrenome/estética sem raça) |
| `macaco` / insultos | ✅ com alvo pessoal racial; ❌ zoologia / sem pessoa |
| Quilombola / indígena (povo) | ✅ com vínculo pessoal |
| “lista de candidatos negros” (cota/concurso, sem titular) | ❌ agregado/tema; ✅ se nomear a pessoa na lista racial |

**Exemplos narrativos**

- “O reclamante, um homem pardo, relatou ter sido preterido…” → ✅ `[pardo]` (`homem` fora)
- “A reclamante, que é uma mulher negra, …” → ✅ `[negra]` (`mulher` fora)
- “pertencer à comunidade quilombola” → ✅ `[comunidade quilombola]`
- “pertencente à comunidade Xavante” → ✅ `[comunidade Xavante]`
- “mestiça, com traços indígenas e africanos” → ✅ `[mestiça]` e `[traços indígenas e africanos]`
- “A reclamante, indígena, é militante da associação de povos indígenas da região.” → ✅ `[indígena]` (`ORIGEM`) **e** filiação/militância (`OPINIAO`) — atributo ≠ nome do ente
- “O autor, quilombola, filiou-se ao Movimento Negro Unificado (MNU).” → ✅ `[quilombola]` (`ORIGEM`) **e** filiação ao MNU (`OPINIAO`) · ❌ “Negro” do nome do movimento como ORIGEM
- “moreno problemático do almoxarifado” / “o reclamante, moreno, …” / “mulher morena no cadastro funcional” / “chamou-o de moreno e negou a promoção” / “autodeclarou-se moreno” → ✅ `[moreno]` / `[morena]` (cor/raça da pessoa; LGPD)
- “café moreno” / “Sr. Moreno” / “pintou o cabelo de moreno” → ❌ (não é cor/raça da pessoa)
- “pele escura por causa do sol” → ❌ · “sofria piadas por causa do cabelo crespo” → ✅ `[cabelo crespo]`
- “homem de origem indígena do povo Guarani” → ✅ `[origem indígena do povo Guarani]` (`homem de` fora)
- “mulher indígena pertencente ao povo Kaingang” → ✅ `[indígena]` e `[povo Kaingang]`
- “descendente de indígenas Pataxó” → ✅
- “chamou de negro burro” / “índio preguiçoso” / “negra fedorenta” / “crioulo” (alvo pessoal) → ✅ `[negro]` / `[índio]` / `[negra]` / `[crioulo]` (adjetivo fora)
- “comentários ofensivos sobre a origem racial do estagiário” (sem valor nomeado) → ❌
- “discriminação por sua cor” / “em função da cor de sua pele” (sem valor nomeado) → ❌
- “insultos baseados em etnia” (sem valor nomeado) → ❌
- “sua origem racial, sendo pardo” → ✅ `[pardo]` (`origem racial` fora)
- `RAÇA/COR: BRANCO(A)` → ✅ `[BRANCO(A)]`
- `RAÇA/COR: NEGRO(A) - PARDO(A)` → ✅ `[NEGRO(A)]` e `[PARDO(A)]`
- `Cor da Pele: Preta` → ✅ `[Preta]`
- “o homem de preto sobre a motocicleta” (vestimenta) → ❌
- “representatividade negra” / “servidores negros” (só agregado) → ❌
- “dado pessoal sobre origem racial ou étnica, convicção religiosa…” (lista LGPD) → ❌
- “mercado negro” / “buraco negro” / “a situação está preta” → ❌
- “origem nordestina” / “ascendência nordestina” → ❌
- “Janeiro Branco” (campanha) → ❌
- “representatividade negra na alta gerência” (sem titular) → ❌

## 3. Processo de Validação

- A equipe técnica deve revisar os padrões periodicamente.
- A equipe negocial deve validar os termos e exemplos para garantir aderência às necessidades legais e de negócio.
- Feedbacks devem ser incorporados para melhoria contínua.

## 4. Dificuldades

- **Ambiguidade:** A categorização de entidades é clara para seres humanos, mas sistemas computacionais frequentemente enfrentam desafios na classificação.
- **Dependência:** A exatidão do significado de uma palavra é influenciada pelo contexto textual em que ela se encontra. Entender essas nuances é crucial para a identificação correta das entidades.

## 5. Referências

- https://www.datacamp.com/pt/blog/what-is-named-entity-recognition-ner
