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

## Interface

![Interface do briefing de mercado](assets/market_crewai.jpg)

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

## Topologia de Execução

O pipeline foi estruturado para simular uma `crew` analítica com decomposição explícita de papéis, mesmo quando o runtime disponível é o `deterministic_fallback`.

### Fases do fluxo

1. `context selection`
   - filtra `market_signals` e `competitors` por `sector` e `segment`
   - aplica fallback progressivo quando a combinação não existe exatamente
2. `agent-level analysis`
   - cada papel produz uma saída parcial estruturada
3. `score synthesis`
   - agrega sinais positivos e negativos em um `opportunity_score`
4. `executive consolidation`
   - transforma os outputs em recomendação, resumo e próximos passos
5. `artifact persistence`
   - salva o briefing em [market_briefing.json](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/market-intelligence-crewai/data/processed/market_briefing.json)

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

### Mapeamento conceitual para CrewAI

- `Agent`
  - cada agente representa um papel analítico especializado
- `Task`
  - cada etapa corresponde a uma responsabilidade delimitada, com saída esperada
- `Crew`
  - a solução assume uma `crew` com cinco especialistas
- `Process.sequential`
  - o resumo executivo depende dos insumos produzidos pelos agentes anteriores

Na prática, o código atual mantém a mesma semântica mesmo sem invocar uma LLM real.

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

## Contrato do Artefato Final

O briefing persistido em `JSON` segue uma estrutura estável para facilitar integração posterior com API, banco ou camada de visualização:

```json
{
  "runtime_mode": "deterministic_fallback",
  "process": "sequential",
  "agent_count": 5,
  "sector": "AI Operations",
  "segment": "Mid-market SaaS",
  "business_goal": "Assess whether this market is attractive for a focused entry strategy.",
  "signals_evaluated": 3,
  "competitors_evaluated": 3,
  "opportunity_score": 6.38,
  "research_agent_output": {},
  "competitor_agent_output": {},
  "trend_agent_output": {},
  "risk_agent_output": {},
  "executive_summary_agent_output": {}
}
```

Campos críticos:

- `runtime_mode`
  - indica se o fluxo executou com `crewai` ou `deterministic_fallback`
- `process`
  - explicita o estilo de orquestração usado
- `opportunity_score`
  - score heurístico de atratividade
- `*_agent_output`
  - blocos analíticos independentes por papel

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

## Estratégia de Seleção de Contexto

O método `_select_context()` usa uma política simples de fallback:

1. tenta o par exato `sector + segment`
2. se vazio, usa apenas `sector`
3. se ainda vazio, usa a base inteira

Esse comportamento evita falha total em cenários de baixa cobertura e torna o MVP mais robusto para inputs fora do conjunto padrão.

## Opportunity Score

O `opportunity score` é um score heurístico entre `0` e `10`:

- reforça sinais de `demand`, `adoption` e `trend`
- penaliza sinais de `risk`
- produz uma leitura rápida da atratividade do mercado dentro do contexto demo

Ele não deve ser lido como modelo estatístico supervisionado; aqui ele funciona como uma camada executiva de priorização.

### Formulação usada

O score atual segue esta lógica conceitual:

```text
opportunity_score =
  clamp(
    (media_demand_and_trend * 0.75)
    + 2
    - (media_risk * 0.25),
    0,
    10
  )
```

Onde:

- `media_demand_and_trend`
  - média dos sinais classificados como `demand`, `adoption` e `trend`
- `media_risk`
  - média dos sinais classificados como `risk`

Isso não pretende ser um modelo econométrico. É uma camada de decisão rápida para priorização executiva em um MVP.

## Decisões de Implementação

- `pandas`
  - usado para filtragem, ordenação e serialização dos datasets demo
- `dataclass`
  - usada em `BriefingRequest` para explicitar o contrato de entrada do pipeline
- `json persistence`
  - torna a saída inspecionável, reproduzível e fácil de integrar
- `Streamlit`
  - funciona como interface técnica de auditoria do briefing
- `CrewAI optional runtime`
  - evita tornar o projeto inutilizável em ambientes sem o framework instalado

## Interface Streamlit

O app em [app.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/market-intelligence-crewai/app.py) foi desenhado mais como `inspection console` do que como front-end comercial.

Ele expõe:

- configuração do briefing por `sector`, `segment` e `business_goal`
- métricas de topo do runtime
- saída de cada agente em `tabs`
- visualização das bases usadas
- artefato `JSON` persistido integralmente

Esse desenho ajuda a equipe técnica a auditar o comportamento do pipeline sem depender apenas do código-fonte.

## Validação

O projeto já inclui uma suíte mínima em [tests/test_pipeline.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/market-intelligence-crewai/tests/test_pipeline.py), cobrindo:

- geração do briefing
- presença dos campos centrais
- integridade do score
- presença da recomendação executiva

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
- `recommendation`: `Validate demand further before scaling.`

## Limitações Conhecidas

- base pequena e sintética
- sem LLM real acoplada aos agentes
- score heurístico, não supervisionado
- ausência de séries temporais, pricing real e fontes externas
- briefing orientado a demonstração arquitetural, não a decisão de investimento real

## Próximas Evoluções

- conectar uma LLM real aos agentes do `CrewAI`;
- adicionar ferramentas externas de pesquisa;
- criar scoring supervisionado de atratividade de mercado;
- enriquecer a base demo com séries temporais e pricing benchmarks;
- publicar o briefing em formato PDF e dashboard executivo.

---

# English Version

`Market Intelligence CrewAI` is a multi-agent MVP for generating market briefing reports from structured signals covering demand, competition, trends, and risk.

## Interface

![Market intelligence interface](assets/market_crewai.jpg)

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

## Additional Technical Highlights

- stable JSON artifact contract for downstream integrations;
- explicit sequential orchestration semantics;
- scoped context selection with graceful fallback behavior;
- heuristic opportunity scoring layer for executive prioritization;
- inspectable outputs per agent role instead of a single opaque summary.
