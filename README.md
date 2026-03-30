# Market Intelligence CrewAI

Um MVP multiagente para geração de briefings de inteligência de mercado a partir de sinais estruturados de demanda, concorrência, tendências e risco. O projeto foi desenhado para demonstrar como uma arquitetura inspirada em `CrewAI` pode dividir responsabilidades analíticas entre agentes especializados e consolidar a saída final em um resumo executivo orientado à decisão.

## Visão Geral

O fluxo do projeto responde a uma pergunta simples: `vale a pena atacar este mercado agora?`

Para isso, o pipeline estrutura a análise em cinco papéis:

- `Research Agent`
- `Competitor Agent`
- `Trend Agent`
- `Risk Agent`
- `Executive Summary Agent`

Cada agente entrega uma fatia específica da análise, e a camada final consolida o briefing executivo com `opportunity score`, recomendação e próximos passos.

## Arquitetura

```mermaid
flowchart LR
    A["Market Signals Dataset"] --> B["Research Agent"]
    A --> C["Trend Agent"]
    D["Competitors Dataset"] --> E["Competitor Agent"]
    A --> F["Risk Agent"]
    B --> G["Executive Summary Agent"]
    C --> G
    E --> G
    F --> G
    G --> H["Market Briefing JSON"]
    G --> I["Streamlit Interface"]
```

## Estrutura do Projeto

- [main.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/market-intelligence-crewai/main.py)
  - executa o pipeline ponta a ponta e imprime o resumo principal.
- [app.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/market-intelligence-crewai/app.py)
  - interface técnica em Streamlit para explorar o briefing e as saídas dos agentes.
- [src/pipeline.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/market-intelligence-crewai/src/pipeline.py)
  - orquestra o fluxo multiagente, gera o `briefing` e persiste o artefato.
- [src/sample_data.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/market-intelligence-crewai/src/sample_data.py)
  - cria e carrega os datasets demo.
- [tests/test_pipeline.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/market-intelligence-crewai/tests/test_pipeline.py)
  - valida a integridade mínima do pipeline.

## Como o CrewAI entra na solução

O ambiente local deste projeto não possui `CrewAI` instalado por padrão, então o código foi desenhado com dois modos:

1. `crewai`
   - quando a biblioteca está disponível, o pipeline inicializa `Agent`, `Task`, `Crew` e `Process.sequential`.
2. `deterministic_fallback`
   - quando a biblioteca não está instalada, o projeto mantém a mesma arquitetura funcional e executa a análise com lógica determinística, preservando os papéis, a sequência e o contrato de saída.

Essa estratégia deixa o MVP reproduzível localmente sem esconder a modelagem multiagente que seria usada em produção com o framework.

## Modelo de Dados

O projeto usa duas bases demo:

### `market_signals.csv`

Campos:
- `sector`
- `segment`
- `signal_type`
- `signal_label`
- `intensity_score`
- `impact_score`
- `evidence`

### `competitors.csv`

Campos:
- `sector`
- `segment`
- `company`
- `positioning`
- `strength`
- `weakness`
- `pricing_tier`

## Lógica Analítica

### Research Agent
Consolida sinais de `demand` e `adoption`, produz headline e lista as principais evidências.

### Competitor Agent
Resume concorrentes, posicionamento, pricing tier e whitespace competitivo.

### Trend Agent
Sinaliza intensidade média do mercado e padrões emergentes.

### Risk Agent
Prioriza riscos de adoção, compliance, execução e orçamento.

### Executive Summary Agent
Consolida tudo em:
- `recommendation`
- `summary`
- `next_steps`
- `confidence`

## Opportunity Score

O `opportunity score` é um score heurístico entre `0` e `10`:

- reforça sinais de `demand`, `adoption` e `trend`
- penaliza sinais de `risk`
- produz uma leitura rápida da atratividade do mercado dentro do contexto demo

Ele não deve ser lido como modelo estatístico supervisionado; aqui ele funciona como uma camada executiva de priorização.

## Execução Local

### Pipeline

```bash
python3 main.py
```

### Testes

```bash
python3 -m unittest discover -s tests -v
```

### Streamlit

```bash
streamlit run app.py
```

## Resultado Atual da Demo

Ao rodar com a configuração padrão:

- `runtime_mode`: `deterministic_fallback`
- `sector`: `AI Operations`
- `segment`: `Mid-market SaaS`
- `signals_evaluated`: `3`
- `competitors_evaluated`: `3`
- `opportunity_score`: `6.38`

## Próximas Evoluções

- conectar uma LLM real aos agentes do `CrewAI`;
- adicionar ferramentas externas de pesquisa;
- criar scoring supervisionado de atratividade de mercado;
- enriquecer a base demo com séries temporais e pricing benchmarks;
- publicar o briefing em formato PDF e dashboard executivo.

---

# English Version

`Market Intelligence CrewAI` is a multi-agent MVP for generating market briefing reports from structured signals covering demand, competition, trends, and risk.

The solution is designed to demonstrate a `CrewAI`-style architecture with specialized agents:

- `Research Agent`
- `Competitor Agent`
- `Trend Agent`
- `Risk Agent`
- `Executive Summary Agent`

## Technical Notes

The project supports two execution modes:

1. `crewai`
   - if the framework is installed, the code initializes `Agent`, `Task`, `Crew`, and `Process.sequential`.
2. `deterministic_fallback`
   - if `CrewAI` is unavailable, the project preserves the same multi-agent structure through deterministic orchestration so the MVP remains runnable and testable.

## What the project demonstrates

- multi-agent architecture design;
- role-based analytical decomposition;
- structured market signal processing;
- executive summary generation;
- reproducible Streamlit demo and persisted JSON output.
