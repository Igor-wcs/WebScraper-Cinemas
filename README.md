# 🎬 Ingresso.com WebScraper

![Python Version](https://img.shields.io/badge/python-3.11%2B-blue)
![Code Style](https://img.shields.io/badge/code%20style-ruff-black)
![License](https://img.shields.io/badge/license-MIT-green)

Este projeto é um sistema automático de coleta de dados sobre cinemas em todo o Brasil. Ele captura informações de filmes, horários e preços (Inteira, Meia, etc.) e organiza tudo em um banco de dados relacional robusto, capaz de rastrear variações de preço ao longo da semana.

---

## 📁 Estrutura do Projeto

```text
WebScrape/
├── src/
│   ├── features/      # Lógica core (API Client, DB Manager)
│   ├── models/        # Schemas (Pydantic) e Tabelas (SQLAlchemy)
│   ├── reports/       # Geradores de relatórios de saúde
│   └── security/      # Guardrails, LGPD e Resiliência
├── notebooks/         # Análise estatística e visualização (EDA)
├── data/              # Armazenamento SQLite (ingresso.db)
└── tests/             # Suite de testes unitários e mocks
```

---

## 🏗️ Arquitetura do Sistema (Data Flow Diagram)

O sistema opera como um pipeline de dados estruturado, garantindo a integridade desde a captura externa até a análise final, agora com **consciência temporal**:

```mermaid
graph LR
    subgraph Ext [External API]
        API((Ingresso.com v0))
    end

    subgraph ETL [ETL Pipeline: Senior MLE Standards]
        direction TB
        P1[<b>Discovery & Fetch</b><br/>Dynamic City Mapping]
        P2[<b>Normalization</b><br/>Temporal Price Inference]
        P3[<b>Guardrails</b><br/>LGPD Masking & Circuit Breaker]
    end

    subgraph Storage [SQLite Relational Store]
        DB[(ingresso.db)]
        direction TB
        T1[Cities] --- T2[Theaters]
        T2 --- T3[Sessions]
        T3 --- T4[Tickets]
    end

    subgraph Delivery [Data Delivery]
        V1[[vw_consolidated_prices]]
        R1[Health Report]
        N1[Analysis Notebook]
    end

    %% Connection Flow
    API -- "Raw JSON" --> P1
    P1 -- "Python Objects" --> P2
    P2 -- "Pydantic Models" --> P3
    P3 -- "Cleaned Data (Upsert)" --> DB

    %% DB Structure
    DB --- T1
    T1 & T2 & T3 & T4 -.-> V1
    
    %% Insights
    V1 --> N1
    P1 -. "Metrics" .-> R1
    P3 -. "Quality" .-> R1

    %% Styling
    style API fill:#f9f,stroke:#333
    style DB fill:#1f4e79,color:#fff
    style V1 fill:#fff2cc,stroke:#d6b656
```

---

## 🧪 Qualidade e Governança

Para garantir o rigor de engenharia e a reprodutibilidade dos dados:

-   **Linting & Formatting:** Utilizamos o `ruff` para garantir que o código siga as melhores práticas de PEP8 e tipagem moderna.
-   **Testes Automatizados:** Suite de testes com `pytest` validando o parsing de estruturas complexas de JSON e inferência de preços.
-   **Tipagem Estática:** Uso extensivo de `Type Hints` e `Pydantic` para validação de dados em runtime.

---

## 📖 Manual do Usuário

Siga este guia passo a passo para rodar o sistema e visualizar os preços dos cinemas.

### 1. Preparação (Instalação Única)
Certifique-se de ter o **Python** instalado. No terminal, execute:
```bash
pip install -r requirements.txt
```

### 2. Execução do Scraper
Para iniciar a coleta em todo o Brasil:
```bash
python -m src.main
```
*   **Monitoramento:** Uma barra de progresso (`tqdm`) exibirá a cidade atual e o percentual de conclusão.
*   **Tempo Estimado:** ~20 minutos para processar ~194 cidades e 440+ cinemas.

### 3. Visualização de Resultados
Os dados são consolidados em `data/ingresso.db`.

**Método Recomendado (Interface Visual):**
1. Utilize o [DB Browser for SQLite](https://sqlitebrowser.org/dl/).
2. Abra o arquivo `data/ingresso.db`.
3. Navegue pela aba **"Navegar Dados"**.
4. Selecione a View `vw_consolidated_prices` para ver os dados limpos, unificados e com a **data/dia da semana**.

---

## 🛠️ Stack Técnica
-   **Engine:** `httpx` (Consumo assíncrono de API v0)
-   **Modelagem:** `Pydantic` (Schemas com validação temporal) & `SQLAlchemy` (ORM Relacional com Upsert)
-   **Banco de Dados:** `SQLite`
-   **Segurança:** `re` (RegEx para LGPD) & Circuit Breaker Pattern
-   **Análise:** `Pandas`, `Seaborn`, `Scipy` (Análise Estatística em Notebooks)

---

## 🚀 Funcionalidades de Engenharia

### 1. Rastreamento de Preços Dinâmicos (Temporal Precision)
O sistema identifica que os preços variam conforme o dia da semana (ex: promoções de segunda-feira vs. preços de final de semana). 
*   **ID Único (api_id):** Rastreia cada sessão individualmente para evitar duplicidade.
*   **Contexto de Calendário:** Armazena a data exata e o nome do dia da semana para cada valor coletado.

### 2. Discovery Total & Escala
Utiliza o endpoint `/v0/states` para descobrir dinamicamente todas as cidades atendidas, eliminando a manutenção de listas estáticas de IDs.

### 3. Granularidade Tecnológica
Identifica automaticamente 15+ categorias de tecnologia (IMAX, 4DX, VIP, etc.) cruzando metadados da API e nomes de salas.

### 4. Inferência e Defesa de Preços
Lógica avançada que prioriza arrays de preços detalhados da API, com fallback para cálculo automático de **Meia** (50% conforme Lei Federal 12.933/2013).

---

## 💾 Integridade de Dados

O sistema garante a precisão dos dados através de uma hierarquia rígida de chaves estrangeiras:

### Hierarquia de Extração
1.  **Cidade**: Entidade pai (ex: São Paulo) (ID Único).
2.  **Cinema**: Vinculado à Cidade `city_id`.
3.  **Sessão**: Vinculada ao Cinema `theater_id` e **identificada por Data/Hora** `date` `time`.
4.  **Tickets**: Vinculados à Sessão específica daquela data `session_id`.

### 1. O "Caminho" do Dado (Hierarquia)
Toda vez que o scraper roda, ele segue este fluxo:
1. Cidade: Ele entra em "São Paulo".
2. Cinema: Encontra o "Cinemark Eldorado".
3. Sessão: Localiza "O Mandaloriano - 17:20" para **Segunda-Feira (Promocional)** e para **Sábado (Inteira)** como registros distintos.
4. Tickets: Atribui os preços corretos a cada dia específico e se é valor Inteiro ou Meia.

### Métrica de Qualidade
*   🎬 **Total de Cinemas:** 441 (Alvos identificados). Este é o total absoluto de cinemas que o sistema descobriu ao visitar as 194 cidades. É a lista completa de "alvos" que o Ingresso.com informou existirem.

*   ✅ **Taxa de Sucesso:** ~95.92% (Cinemas com extração completa). Atualmente em **~95.92%**. Este é o indicador de performance. Ele diz que, dos 441 cinemas encontrados, o sistema conseguiu entrar e extrair dados de sessões com sucesso em ~423 deles. Cinemas sem sessões ou com erros de API (404) são reportados automaticamente mas não interrompem o fluxo global.

*   ⚠️ **Exceções:** Cinemas sem sessões ou com erros de API (404) são logados sem interromper o pipeline. São cinemas que o scraper tentou processar, mas que a API retornou erro ou que simplesmente não possuem sessões cadastradas para hoje no site.


### 2. A "Mágica" da Consulta (JOIN Temporal)
Quando você faz uma busca, o sistema reconstrói o cenário exato:
> "Pegue o preço R$ 38,76 → veja que é da sessão X → veja que a sessão X ocorreu na **Segunda-feira** no cinema Y."

---

### Exemplo de Saída Consolidada (`vw_consolidated_prices`)

| Cidade | Cinema | Data | Dia Semana | Filme | Tipo | Preço |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| São Paulo | Cinemark | 2026-05-24 | Domingo | O Mandaloriano | Inteira | R$ 54,72 |
| São Paulo | Cinemark | 2026-05-25 | Segunda-feira | O Mandaloriano | Inteira | R$ 38,76 |

---

## 🛡️ Guardrails e Resiliência
-   **Privacidade (LGPD):** `DataGuardrail` remove automaticamente e-mails e telefones.
-   **Circuit Breaker:** Interrupção automática se a taxa de falha global exceder 40%.
-   **Sincronização (Upsert):** Atualiza preços de sessões já existentes sem duplicar linhas.

---

## 📊 Relatórios e Análise
*   **Saúde dos Dados:** `python -m src.reports.health_report` para métricas de sucesso.
*   **Analytics:** `notebooks/price_analysis.ipynb` (Visualizações e insights estatísticos).

---

## ⚡ Performance e Ética
A extração massiva é realizada com **Rate Limiting** deliberado:
- **Delay entre Cinemas:** 0.3s
- **Delay entre Cidades:** 1.0s
Isso garante a resiliência do pipeline, evita bloqueios de IP e respeita os limites de taxa da API do fornecedor.

---

## 🚀 Roadmap de Evolução (ML & Ops)
- [ ] **Price Prediction Model:** LSTM para prever flutuações de preços em feriados.
- [ ] **Streamlit Dashboard:** Interface web para exploração dinâmica da View consolidada.
- [X] **Data Lake Integration:** Exportação de snapshots semanais para formato Parquet.
- [ ] **CI/CD Pipeline:** Execução automática de testes e relatórios de saúde via GitHub Actions.
- [ ] **Melhorias** Aperfeiçoar a detecção de preços de Meia Entrada e/ ou promoções.

---

## 📦 Docker
```bash
docker build -t ingresso-scraper .
docker run -v $(pwd)/data:/app/data ingresso-scraper
```
