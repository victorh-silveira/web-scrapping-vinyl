---
name: vinyl-analyze-debug
description: Depura parsing HTML da Amazon BR, classificacao de edicoes e calculo de Black Friday/custo-beneficio.
---

# Skill: Analyze & Debug — Amazon BR Vinyl Scraper

Habilidade especializada para diagnostico, reproducao deterministica offline e correcao de falhas na extracao de dados HTML da **Amazon BR (`amazon.com.br`)**, na filtragem e classificacao de edicoes de vinil, na persistencia historica em SQLite e nos calculos estatisticos de **Pre-Black Friday vs. Black Friday** e **score de custo-beneficio**. Opera sob disciplina estrita de TDD (**Red -> Green -> Refactor**), utilizando exclusivamente fixtures HTML estaticas em `tests/fixtures/` e o comando offline `vinyl-scraper analyze --input ...`, em conformidade com `AGENTS.md`, `docs/arquitetura.md`, `docs/structure.md`, `docs/engineering-standards.md` e `docs/agent-coverage.md`.

---

## 1. Quando Acionar Esta Habilidade

Acione `vinyl-analyze-debug` sempre que ocorrer qualquer um dos cenarios abaixo:

- **Falhas de Parsing HTML (`infrastructure/`):** Seletores quebrados na Amazon BR, preco ausente ou mal formatado (`R$ 1.299,90`), titulo/ASIN nao extraidos ou identificacao incorreta de paginas de bloqueio anti-bot (`ScraperBlockedError`).
- **Erro na Classificacao de Edicoes (`domain/`):** Falsos positivos (CDs, arquivos digitais, fitas cassete ou boxes sem vinil entrando na analise) ou falsos negativos (edicoes validas de LP, vinil duplo ou 180g descartadas indevidamente).
- **Divergencia nos Calculos Financeiros e Black Friday (`domain/`):** Erros de arredondamento, discrepancias em media ou mediana, classificacao incorreta de janelas temporais (**Pre-Black Friday vs. Black Friday**) ou distorcao no **score de custo-beneficio**.
- **Recalculo e Auditoria sobre Historico Local (`presentation/` + `application/`):** Necessidade de reprocessar estatisticas e exportar relatorios a partir de dados ja persistidos no SQLite local via `vinyl-scraper analyze --input ...`, sem realizar novas requisicoes HTTP.

---

## 2. Hard Gates Inviolaveis

| Gate | Regra Estrita | Mecanismo de Verificacao |
| :--- | :--- | :--- |
| **Reproducao 100% Offline (`tests/fixtures/`)** | Nunca realizar requisicoes HTTP reais a `amazon.com.br` durante depuracao ou testes; usar exclusivamente fixtures HTML em `tests/fixtures/`. | Execucao offline Pytest (`make app-test`) |
| **Fronteira Etica Anti-Bot (`ScraperBlockedError`)** | Ao reproduzir paginas de CAPTCHA ou bloqueio anti-bot, garantir que o parser lance `ScraperBlockedError` imediatamente e preserve os registros coletados anteriormente. | Testes de integracao/unidade (`make app-test`) |
| **Aritmetica Decimal Exata (`Money`)** | Todo valor monetario depurado ou recalculado utiliza `Money` com `Decimal` e `ROUND_HALF_UP` (proibido `float`). | Revisao estatica + `mypy --strict` |
| **Pureza Arquitetural DDD/Clean** | Correcoes de parsing ficam confinadas em `infrastructure/`; regras de filtragem e calculos estatisticos permanecem puros em `domain/`. | Analise AST (`make app-validate`) |
| **TDD e Cobertura Branch 100%** | Toda falha reproduzida vira teste regressivo em `tests/unit/` ou `tests/integration/` antes da correcao, mantendo **100% de cobertura branch**. | `clean_workspace.py --stage test --coverage-fail-under 100` |
| **Modularidade, Tipagem e Docstrings PT-BR** | Maximo **300 linhas** por `.py` em `src/vinyl_scraper/`, `mypy --strict`, docstrings em **PT-BR** (`interrogate >= 100%`) e **zero emojis**. | `make app-lint` + `make app-validate` |

---

## 3. Procedimento Operacional de Depuracao (Playbook)

### Etapa 1: Reproducao Offline via Fixtures HTML (`tests/fixtures/`)
1. Localize ou adicione a amostra HTML higienizada (sem cookies, tokens ou dados pessoais) em `tests/fixtures/` reproduzindo exatamente a estrutura DOM da pagina de busca, pagina de produto ou tela de bloqueio CAPTCHA da Amazon BR.
2. Escreva primeiro um teste falhando (**Fase Red**) reproduzindo o defeito:
   - Em `tests/integration/` quando a falha estiver na extracao HTML, normalizacao de texto bruto ou deteccao de `ScraperBlockedError`.
   - Em `tests/unit/` quando a falha estiver na filtragem de edicoes, nas metricas financeiras (`Money`) ou no calculo de Black Friday / score de custo-beneficio.
3. Confirme a falha deterministica rodando o `pytest` sobre o arquivo de teste alvo.

### Etapa 2: Auditoria de Parsing HTML e Deteccao de Bloqueio (`infrastructure/`)
1. Verifique a extracao de campos essenciais: identificador ASIN, titulo da edicao, formato anunciado (ex.: `Disco de Vinil`, `LP`, `Audio CD`), disponibilidade e string de preco em BRL.
2. Confirme que valores monetarios extraidos do HTML sao normalizados de forma segura para `Decimal` (removendo simbolo `R$`, espacos nao separaveis e separadores de milhar antes de converter a virgula decimal) e encapsulados em `Money`.
3. Se a fixture representar desafio anti-bot ou CAPTCHA (`/errors/validateCaptcha`), valide que o adaptador interrompe a operacao e dispara `ScraperBlockedError` sem tentar qualquer contorno.

### Etapa 3: Auditoria de Classificacao, Black Friday e Custo-Beneficio (`domain/`)
1. **Filtragem de Nao-Vinis:** Inspecione os criterios de inclusao/exclusao no dominio para garantir que apenas edicoes fisicas de vinil avancem para o calculo estatistico.
2. **Metricas Estatisticas (`statistics` + `Decimal`):** Audite o calculo de media, mediana, minimo e maximo sobre instancias de `Money`, garantindo quantizacao via `ROUND_HALF_UP` sem conversao intermediaria para `float`.
3. **Comparativo Pre-Black Friday vs. Black Friday:** Verifique a delimitacao das datas de referencia (`datetime`) e o tratamento de casos de borda (ausencia de historico em uma das janelas ou variacao percentual zero).
4. **Score de Custo-Beneficio:** Valide os pesos e criterios aplicados a edicoes (preco relativo a mediana historica, edicao dupla/importada vs. simples) garantindo determinismo.

### Etapa 4: Recalculo Offline via CLI (`vinyl-scraper analyze --input ...`)
1. Com a correcao implementada (**Fase Green**) e refatorada dentro do limite de **300 linhas** (**Fase Refactor**), execute o recalculo estatistico diretamente sobre o banco SQLite local e o manifesto JSON de albuns sem trafego de rede:
   ```bash
   vinyl-scraper analyze --input <caminho_lista_albuns.json>
   ```
2. Inspecione a tabela exibida no terminal via **Rich** e o relatorio **JSON** gerado para confirmar consistencia dos valores, ausencia de formatos nao-vinis e integridade dos indicadores de Black Friday e custo-beneficio.
3. Caso tenha executado o comando em diretorio de trabalho, remova quaisquer arquivos temporarios gerados antes de commitar (`output/` e bancos `*.db` de teste nao devem ser versionados).

### Etapa 5: Validacao Integral dos Portoes de Qualidade
1. Execute todos os estagios obrigatorios no terminal WSL:
   ```bash
   make app-lint
   make app-validate
   make app-security
   make app-test
   make app-build
   make app-clean
   ```
2. Confirme **100% de cobertura branch**, aprovacao no `interrogate` (>= 100%), tipagem estrita (`mypy --strict`) e ausencia de regressao.

---

## 4. Matriz de Diagnostico Rapido

| Sintoma Observado | Camada Provavel | Artefato de Verificacao | Acao Corretiva |
| :--- | :--- | :--- | :--- |
| Preco retornado como `None` ou erro de conversao monetaria | `infrastructure/` (Parser HTML) | Fixture HTML em `tests/fixtures/` + `tests/integration/` | Ajustar seletor/normalizacao para `Decimal` + `Money` (`ROUND_HALF_UP`). |
| CD, MP3 ou box sem vinil aparecendo no ranking | `domain/` (Filtro de edicoes) | `tests/unit/` (dominio) | Refinar regra pura de classificacao de formato de vinil no dominio. |
| Diferenca de centavos em media, mediana ou Black Friday | `domain/` (Calculo financeiro) | `tests/unit/` (dominio) | Eliminar qualquer operacao em `float`, mantendo `Money` (`Decimal` + `ROUND_HALF_UP`). |
| Coleta aborta com erro generico HTTP/HTML em tela de CAPTCHA | `infrastructure/` + `application/` | Fixture CAPTCHA em `tests/fixtures/` | Mapear marcadores de bloqueio para `ScraperBlockedError` preservando dados ja salvos. |
| Divergencia entre banco SQLite salvo e tabela CLI Rich | `application/` + `presentation/` | `vinyl-scraper analyze --input ...` | Depurar agregacao do caso de uso e formatacao de saida CLI/JSON. |

---

## 5. Fontes Canonicas e Protocolo de Fechamento

Antes de depurar ou alterar regras de parsing, classificacao ou estatisticas, consulte `AGENTS.md`, `docs/arquitetura.md`, `docs/structure.md`, `docs/engineering-standards.md` e `docs/agent-coverage.md`. Ao concluir:

1. Garanta que a fixture HTML utilizada em `tests/fixtures/` esta anonimizada e coberta por testes automatizados.
2. Execute `make app-lint`, `make app-validate`, `make app-security`, `make app-test`, `make app-build` e `make app-clean`.
3. Atualize a documentacao tecnica pertinente caso alguma regra de classificacao ou calculo tenha mudado (`vinyl-surface-sync`).
4. Registre o commit em **PT-BR** utilizando escopos validos em `linters/commitlint.config.mjs` (como `fix(parser): ...`, `fix(scraper): ...` ou `fix(domain): ...`).