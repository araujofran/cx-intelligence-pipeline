# 🌌 Projeto: CX Intelligence Pipeline (Monitoria de Qualidade com IA)

> **"De áudios brutos a decisões executivas."** Um pipeline completo em Python que revoluciona a monitoria de contact center, utilizando as APIs da OpenAI (Whisper e GPT-4o) para transcrever, auditar e prever risco de Churn de forma 100% automatizada.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg?logo=python&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-Whisper%20%7C%20GPT--4o-412991.svg?logo=openai&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B.svg?logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Refinery-150458.svg?logo=pandas&logoColor=white)

---

## 🎯 O Problema (Por que este projeto existe?)

Em operações de Contact Center, a auditoria de qualidade (QA) tradicional sofre com três grandes gargalos:
1. **Amostragem Limitada:** Ouvintes humanos só conseguem auditar cerca de 1% a 2% das ligações.
2. **Subjetividade:** Diferentes auditores dão notas diferentes para o mesmo atendimento.
3. **Atraso na Ação (Gargalo Reativo):** Quando um cliente dá sinais de churn (cancelamento) ou fraude legal, a informação demora dias para chegar à liderança.

## 🚀 A Solução (O que este projeto entrega?)

Desenvolvemos uma arquitetura **ETL (Extract, Transform, Load) baseada em IA** uma stack moderna em `Python`.

Este pipeline é capaz de escutar (transcrever), avaliar emoções, dar notas de procedimento, detectar falhas de compliance, consolidar os dados em dashboards interativos e disparar alertas por e-mail automaticamente.

### ✨ Ganhos para o Negócio (ROI)
* **Aumento de Cobertura:** Escala a auditoria de 1% para 100% dos áudios processados.
* **Mitigação de Riscos:** Identificação imediata (D+0) de gatilhos legais (Bacen, Procon, Fraudes).
* **Padronização de QA:** Avaliação determinística baseada no Scorecard da empresa, sem viés emocional.
* **Redução de Esforço (RPA):** Automação do fluxo de trabalho do auditor, que agora foca em analisar os Dashboards ao invés de ouvir ligações de rotina.

---

## 🏗️ Arquitetura do Sistema (A Esteira de Processamento)

O projeto é dividido em 9 módulos independentes, garantindo manutenibilidade e escalabilidade:

```text
📁 case_monitoria_ia/
├── 1_transcriber_whisper.py       # Extrai o áudio e converte em texto (OpenAI Whisper).
├── 2_analyzer_sentiments.py       # Segmenta o diálogo e avalia a emoção do cliente (GPT-4o).
├── 3_compliance_analyzer.py       # Cruza falas com dicionários de risco legal/fraude (GPT-4o JSON Mode).
├── 4_data_merger.py               # Consolida os relatórios de Emoção e Compliance por ID.
├── 5_executive_reporter.py        # Gera um relatório descritivo narrativo do atendimento.
├── 6_final_summary_report.py      # Padroniza a saída textual forçando a IA a seguir um gabarito estruturado.
├── 7_final_data_refinery.py       # Extrai chaves e valores dos relatórios para um DataFrame consolidado (Pandas).
├── 8_app_dashboard.py             # Frontend (Streamlit) para visualização de KPIs, Gráficos e Nuvem de Palavras.
└── 9_automacao_alertas_churn.py   # RPA (PyWin32) que lê o Excel e dispara e-mails no Outlook separando os níveis de Churn.

```

---

## ⚙️ Funcionalidades Principais

### 1. Motor de Transcrição

Utiliza a API do `Whisper-1` para processar arquivos `.wav` locais, ignorando arquivos já processados para economizar requisições (Salvaguarda).

### 2. Auditoria e Compliance com Prompting Avançado

* **Engenharia de Prompt:** Uso rigoroso de regras no `GPT-4o` (temperature=0.0 e 0.1) para forçar saídas matemáticas e lógicas.
* **10 Blocos de Análise:** Avalia desde Cordialidade e FCR (First Contact Resolution) até Riscos Reputacionais e Direcionamento de Script.

### 3. Dashboard Interativo (Streamlit)

Painel *Dark Theme* contendo:

* KPIs de Monitoria (Volume, Notas Médias, Casos Críticos).
* Gráficos Plotly (Gauge, Radar, Barras, Donut Chart de Resolução).
* **Text Mining:** Wordcloud baseada na conclusão automatizada dos atendimentos.

### 4. RPA e Disparo de Alertas

Separação automática de clientes com Churn Baixo, Médio e Alto. Integração direta com o `Microsoft Outlook` local para envio de resumos HTML e relatórios `.txt` em anexo para os coordenadores da célula.

---

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3.11+ (Migração completa de `R` para Python).
* **Inteligência Artificial:** `openai` (Whisper e GPT-4o) via API oficial.
* **Manipulação de Dados:** `pandas`, `json`, `re` (Regex).
* **Frontend & Visualização:** `streamlit`, `plotly`, `matplotlib`, `wordcloud`.
* **Automação de Desktop:** `pywin32` (Acesso COM ao Microsoft Outlook).

---

## 🚀 Como Executar Localmente

### Pré-requisitos

1. Python instalado na máquina.
2. Arquivo com a chave de API da OpenAI (configurado no código em `CAMINHO_CHAVE`).

### Instalação

Clone o repositório e instale as dependências:

```bash
# Crie um ambiente virtual (Recomendado)
python -m venv venv
venv\Scripts\activate  # No Windows

# Instale os pacotes
pip install -r requirements.txt

```

### Execução

Os scripts de processamento (`1_` ao `7_`) devem ser rodados sequencialmente.

Para abrir o Painel de Indicadores (Dashboard):

```bash
streamlit run 8_app_dashboard.py

```

Para disparar os e-mails de alerta via Outlook:

```bash
streamlit run 9_automacao_alertas_churn.py

```

---

*Desenvolvido como demonstração técnica de proficiência em Engenharia de Dados, Integração de IA e Automação de Processos.*

