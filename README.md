
### Executar via Claude Code (skills)

Com o Claude Code aberto na raiz do projeto, use as skills abaixo diretamente no chat.

#### `/integrar-bases` — pipeline completo entre dois CSVs

```
/integrar-bases data/raw/tabela_a.csv data/raw/tabela_b.csv
/integrar-bases data/raw/tabela_a.csv data/raw/tabela_b.csv --context output/contexts/context_dominio.json
```

Executa todas as 5 etapas e gera `output/reports/relatorio_{a}__{b}_{data}.html`.

---

#### `/mapear-integracoes` — descoberta automática em lote

```
/mapear-integracoes data/raw/mir-simple-db/
/mapear-integracoes data/raw/mir-simple-db/ --context output/contexts/context_orcamento_federal.json
```

Analisa todos os CSVs do diretório, calcula afinidade semântica entre todos os pares possíveis, filtra os que têm afinidade ≥ 0.45 e executa o pipeline completo só nos aprovados.

**Output:**
- `output/mapa_integracoes_{dir}_{data}.json`
- `output/reports/mapa_integracoes_{dir}_{data}.html`
- `output/reports/relatorio_{a}__{b}_{data}.html` (um por par aprovado)

---

#### `/definir-contexto` — gerador de Domain Context

```
/definir-contexto "bases de saúde pública do SUS: estabelecimentos, internações, procedimentos"
/definir-contexto "registros do MEC: escolas, matrículas, professores" data/raw/escolas.csv data/raw/matriculas.csv
```

Gera `output/contexts/context_{dominio}.json` reutilizável em todas as integrações do domínio. Fornecer CSVs de exemplo melhora a qualidade. Use antes de integrar bases de um domínio novo ou quando o pipeline reportar cobertura < 60%.

---

#### `/analisar-tabela` — perfilador de tabela

```
/analisar-tabela data/raw/tabela.csv
/analisar-tabela data/raw/tabela.csv --context output/contexts/context_dominio.json
```

Perfila uma tabela: dtype, cardinalidade, nulos, unicidade, top valores, grupo de domínio e padrão regex por coluna. Sugere candidatas a chave primária. Output: `output/analisar_tabela_{stem}.json`.

---

#### `/comparar-colunas` — Evidence Layer manual

```
/comparar-colunas data/raw/empenhos.csv:nr_empenho data/raw/nc.csv:nc
```

Compara dois campos específicos e retorna evidências de compatibilidade. Útil para validar uma hipótese antes de rodar o pipeline completo.

---

#### `/identificar-chave` — Decision Layer isolada

```
/identificar-chave data/raw/tabela_a.csv data/raw/tabela_b.csv
/identificar-chave data/raw/tabela_a.csv data/raw/tabela_b.csv --no-llm
```

Produz só o JSON com a Integration Key, sem relatório HTML. Output: `output/identificar_chave_{a}__{b}.json`.

---

#### `/gerar-relatorio` — relatório HTML a partir de JSON existente

```
/gerar-relatorio output/identificar_chave_empenhos__nc.json
/gerar-relatorio output/identificar_chave_empenhos__nc.json --context output/contexts/context_orcamento_federal.json
```

Gera `output/reports/relatorio_{a}__{b}_{data}.html` com gauge de confiança, tabela de candidatos, evidências e código Python/SQL prontos.

---

### Quando usar cada skill

| Situação | Skill |
|---|---|
| Integrar duas bases do início ao fim | `/integrar-bases a.csv b.csv` |
| Descobrir quais bases de um diretório se relacionam | `/mapear-integracoes diretorio/` |
| Explorar uma tabela antes de integrar | `/analisar-tabela tabela.csv` |
| Testar se dois campos específicos casam | `/comparar-colunas a.csv:campo b.csv:campo` |
| Só a chave, sem relatório | `/identificar-chave a.csv b.csv` |
| Regerar relatório de uma análise existente | `/gerar-relatorio output/identificar_chave_....json` |
| Primeiro uso em domínio novo (saúde, educação...) | `/definir-contexto "descrição"` antes |


---

### Fluxo de comunicação entre skills

As skills trocam dados via arquivo — o output de uma etapa é lido como input pela próxima.

```
/definir-contexto  ──→  output/contexts/context_{dominio}.json
                                  ↓
/mapear-integracoes ──→ filtra pares ≥ 0.45 → chama /integrar-bases para cada par aprovado
                                  ↓
/integrar-bases ─────────────────────────────────────────────────────────────────────┐
    ↓ Etapa 0: valida contexto                                                        │
    ↓ Etapa 1: /analisar-tabela A  → output/analisar_tabela_{a}.json                 │
    ↓          /analisar-tabela B  → output/analisar_tabela_{b}.json                 │
    ↓ Etapa 2: /comparar-colunas   → output/comparar_colunas_{a}__{b}.json           │
    ↓ Etapa 3: /identificar-chave  → output/identificar_chave_{a}__{b}.json          │
    ↓ Etapa 4: /gerar-relatorio    → output/reports/relatorio_{a}__{b}_{data}.html ←─┘
```

Cada arquivo intermediário fica em `output/` e pode ser inspecionado manualmente. Se uma etapa falhar, o pipeline pode ser retomado a partir do ponto de falha.

---

### Estrutura de arquivos gerados

```
output/
├── contexts/
│   └── context_{dominio}.json          ← /definir-contexto
├── analisar_tabela_{stem}.json          ← /analisar-tabela
├── comparar_colunas_{a}__{b}.json       ← /comparar-colunas (automático)
├── comparar_colunas_{a}_{col}__{b}_{col}.json  ← /comparar-colunas (manual)
├── identificar_chave_{a}__{b}.json      ← /identificar-chave
└── reports/
    ├── relatorio_{a}__{b}_{data}.html   ← /gerar-relatorio
    └── mapa_integracoes_{dir}_{data}.html  ← /mapear-integracoes
```

---

### Domain Context

O Domain Context descreve o vocabulário semântico de um domínio: quais nomes de coluna significam a mesma coisa (ex: `nr_empenho`, `num_empenho`, `nota_empenho` → grupo `empenho`) e quais são os padrões de identificadores (ex: `^\d{4}NE\d{6}$`).

**Sem contexto declarado** o pipeline usa os defaults do domínio orçamentário federal brasileiro (SIAFI, Transfere, Portal da Transparência).

**Com contexto declarado** via `--context`, o pipeline reconhece os grupos do domínio informado e produz resultados mais precisos. O pipeline avisa quando a cobertura está abaixo de 60% — sinal de que o contexto precisa ser atualizado.

---

## Estrutura do repositório

```
gov-hub/
├── ingestion/              # Camada 1 — Airflow, MinIO, DuckDB
│   ├── configs/            # YAMLs de fontes de dados
│   ├── dags/               # DAGs Airflow
│   ├── extractors/         # Extratores (API, CSV, SQL dump, PDF)
│   ├── parsers/            # Parsers estrutural e semântico de PDF
│   ├── storage/            # Abstrações Bronze e Silver
│   ├── bridge/             # Bridge DuckDB → IntegrationAgent
│   ├── docker-compose.yml
│   ├── Makefile
│   └── requirements.txt
│
├── transformation/         # Camada 2 — dbt + PostgreSQL
│   ├── models/
│   │   ├── bronze/         # Modelos incrementais (raw)
│   │   ├── silver/         # Tabelas limpas e enriquecidas
│   │   └── gold/           # Modelos analíticos finais
│   ├── macros/
│   ├── tests/
│   ├── seeds/
│   ├── dbt_project.yml
│   └── profiles.yml
│
├── integration/            # Camada 3 — Agente semântico Python
│   ├── src/
│   │   ├── agent/          # Orchestrator, candidate generator, LLM reasoner
│   │   ├── analyzers/      # Structural, semantic, statistical, content analyzers
│   │   ├── transformers/   # Pattern detector, normalizer
│   │   ├── loaders/        # CSV loader
│   │   └── config/         # Domain config, settings, context loader
│   ├── data/               # Dados de entrada (CSVs)
│   ├── output/             # JSONs e HTMLs gerados
│   ├── tests/
│   ├── main.py
│   └── pyproject.toml
│
├── docs/                   # Documentação de arquitetura
├── analises/               # Saídas de análises do TCC
├── CONTEXT.md              # Glossário e vocabulário do domínio
└── README.md               # Este arquivo
```

---

## Fluxos de uso comuns

### Integrar um diretório inteiro

```
/mapear-integracoes data/raw/mir-simple-db/
```

### Integração completa entre dois CSVs

```
/integrar-bases tabela_a.csv tabela_b.csv
```

### Primeiro uso em domínio novo

```
/definir-contexto "descrição do seu domínio" exemplo_a.csv exemplo_b.csv
/integrar-bases tabela_a.csv tabela_b.csv --context output/contexts/context_{dominio}.json
```

### Exploração antes de integrar

```
/analisar-tabela tabela_a.csv
/analisar-tabela tabela_b.csv
/comparar-colunas tabela_a.csv:campo_suspeito tabela_b.csv:outro_campo
```

### Pipeline via terminal (Linux/macOS)

```bash
cd integration
python main.py --table-a data/raw/tabela_a.csv --table-b data/raw/tabela_b.csv
```

### Pipeline via terminal (Windows)

```powershell
cd integration
python main.py --table-a data\raw\tabela_a.csv --table-b data\raw\tabela_b.csv
```
