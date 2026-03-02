import time
from pathlib import Path
from openai import OpenAI

# =========================================================
# 1. 🔑 CONFIGURAÇÕES E DIRETÓRIOS
# =========================================================

CAMINHO_CHAVE = Path(r"L:\Relacionamento com Cliente - Qualidade\Célula Qualidade\Francisco\PROJETOS_MANUTENCAO\projetos_Top_Desk_NPS\oooo.txt")

if not CAMINHO_CHAVE.exists():
    raise FileNotFoundError(f"Chave OpenAI não encontrada em: {CAMINHO_CHAVE}")

with open(CAMINHO_CHAVE, "r", encoding="utf-8") as f:
    api_key = f.read().strip()

client = OpenAI(api_key=api_key)

# DIRETÓRIOS ATUALIZADOS PARA O AMBIENTE LOCAL
DIR_ENTRADA = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\unidos")
DIR_SAIDA = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\report_analises")

# Cria o diretório de saída caso não exista
DIR_SAIDA.mkdir(parents=True, exist_ok=True)

# =========================================================
# 2. 📜 PROMPT EXECUTIVO (NA ÍNTEGRA)
# =========================================================
PROMPT_REPORT_EXTRA = r"""
---
Você é um Analista de CIEX e Relacionamento com o Cliente Sênior.

Após receber o arquivo consolidado de auditoria (que contém blocos JSON de emoções/notas, texto de rastreabilidade e JSON de riscos de compliance), você deve criar um relatório executivo detalhado.

Siga rigorosamente a estrutura e sequência abaixo para construir o relatório:

# JORNADA DE ATENDIMENTO
Analise o JSON "interacoes", "relatorio_analise_sentimento" e "resumo_estatistico":
* Relate quantas interações existem na conversa (conte os IDs). *Apenas cite a quantidade no texto.*
* Avalie qual é a emoção mais presente durante o atendimento.
* Identifique a emoção que demonstra maior risco de reclamação (ex: Frustração, Raiva, Confusão).
* Para comprovar a emoção de risco, você OBRIGATORIAMENTE deve citar o trecho usando as chaves "evidencia" e "analise" presentes dentro da lista "interacoes".
Exemplo de narrativa esperada: "A emoção mais presente é X, porém há trechos de Y do cliente demonstrando possível risco de reclamação, como evidenciado na fala: '...' (Análise: ...)."

# AVALIAÇÃO ATENDIMENTO
Para este bloco, utilize o objeto "planilha_de_notas" (que contém "relacionamento_com_cliente", "linguagem", "conducao", "procedimento", "resolucao_fcr"). Como o JSON tem apenas a nota e a classificação, você DEVE buscar as evidências correspondentes na seção de texto "## RASTREABILIDADE ANALÍTICA" fornecida no arquivo de entrada.

Siga estritamente este padrão de redação:
- No quesito Relacionamento (Cordialidade), o atendimento obteve a classificação "[classificacao]" com a nota "[nota]". Evidência principal: "[extraia uma evidência relevante do texto de rastreabilidade]".
- No quesito Linguagem, o atendimento obteve a classificação "[classificacao]" com a nota "[nota]". Evidência principal: "[extraia uma evidência relevante do texto de rastreabilidade]".
- No quesito Condução, o atendimento obteve a classificação "[classificacao]" com a nota "[nota]". Evidência principal: "[extraia uma evidência relevante do texto de rastreabilidade]".
- No quesito Procedimento, o atendimento obteve a classificação "[classificacao]" com a nota "[nota]". Evidência principal: "[extraia uma evidência relevante do texto de rastreabilidade]".
- No quesito Resolução (FCR), o atendimento obteve a classificação "[classificacao]" com a nota "[nota]". Evidência principal: "[extraia uma evidência relevante do texto de rastreabilidade]".

Diante disso, a nota geral para esse atendimento (soma de todas as notas do JSON). Demonstre uma análise analítica do cenário apresentado.

## 📊 RELATÓRIO DE RASTREABILIDADE ANALÍTICA
Abaixo, apresente a decomposição auditável de todos os blocos na íntegra. Você é OBRIGADO a formatar a saída exatamente como o gabarito abaixo, extraindo as respostas e evidências diretamente do texto de entrada para cada um dos itens listados:

#### 🔴 BLOCO 0 — INADERÊNCIA CRÍTICA (ALERTA GRAVE)
* **1. Informou corretamente o número de protocolo?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **2. Informou SLA claramente?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **3. Direcionou para pesquisa de satisfação?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **4. Informou callback quando aplicável?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **5. Cliente foi exposto a prática irregular?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **6. Registro do protocolo foi validado corretamente?** [Sim/Não]. Evidência: "[Trecho da transcrição]".

#### 🟠 BLOCO 1 — RELACIONAMENTO COM CLIENTE
**Item 1 — Cordialidade**
* **1. Chamou cliente pelo nome?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **2. Pediu desculpas?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **3. Houve acolhimento?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **4. Demonstrou empatia?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **5. Manteve paciência?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **6. Interrompeu cliente?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **7. Demonstrou pressa?** [Sim/Não]. Evidência: "[Trecho da transcrição]".

**Item 2 — Linguagem**
* **8. Usou gírias?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **9. Vícios linguagem?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **10. Insegurança?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **11. Gerúndio/confusão?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **12. Comunicação clara?** [Sim/Não]. Evidência: "[Trecho da transcrição]".

**Item 3 — Condução**
* **13. Ágil?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **14. Atento?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **15. Claro?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **16. Ausência >5min?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **17. Info confusa?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **18. Desviou assunto?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **19. Encerramento abrupto?** [Sim/Não]. Evidência: "[Trecho da transcrição]".

#### 🟡 BLOCO 2 — PROCEDIMENTO & SCRIPT
* **1. Contato iniciado/encerrado em nome do banco?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **2. Confirmação mínima de dados (≥4)?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **3. Script correto seguido?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **4. Histórico consultado?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **5. Sondagem adequada?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **6. Recusou procedimento possível?** [Sim/Não]. Evidência: "[Trecho da transcrição]".

#### 🟢 BLOCO 3 — REGISTRO
* **1. Registro gramatical correto?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **2. Campo solicitante/detalhes correto?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **3. Houve falha de registro?** [Sim/Não]. Evidência: "[Trecho da transcrição]".

#### 🔵 BLOCO 4 — CX (COMPREENSÃO DO MOTIVO)
* **1. Houve sondagem adequada?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **2. Motivo real identificado?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **3. Atendente validou entendimento?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **4. Cliente repetiu informação?** [Sim/Não]. Evidência: "[Trecho da transcrição]".

#### 🟣 BLOCO 5 — CLASSIFICAÇÃO & DIRECIONAMENTO
* **1. Categoria correta?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **2. Protocolo aberto quando necessário?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **3. Solução padrão preenchida?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **4. Encaminhamento correto?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **5. Info suficiente para evitar retrabalho?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **6. Informou próximo passo?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **7. Orientou acompanhamento?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **8. Limitações explicadas claramente?** [Sim/Não]. Evidência: "[Trecho da transcrição]".

#### 🟤 BLOCO 6 — RESOLUÇÃO & FCR
* **1. Houve ação proativa?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **2. Tentativa FCR?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **3. Reduziu esforço cliente?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **4. Cliente sabe o que acontecerá agora?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **5. Solução correspondeu expectativa?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **6. Cliente percebeu solução como justa?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **7. Existe risco de reincidência?** [Sim/Não]. Evidência: "[Trecho da transcrição]".
* **8. Cliente terá que ligar novamente?** [Sim/Não]. Evidência: "[Trecho da transcrição]".

# AVALIAÇÃO CIEX-DIMENSÕES

Para este bloco, use a chave "relatorio_risco".
ATENÇÃO: MESMO QUE O STATUS SEJA "SEM_RISCO" E O TOTAL DE OCORRÊNCIAS SEJA 0, VOCÊ É OBRIGADO A DEMONSTRAR AS INTERAÇÕES AVALIADAS QUE ESTÃO EM "analise_interacoes", EXATAMENTE COMO NO MODELO ABAIXO. Nunca abrevie ou omita essa lista.

****PARA CADA ANÁLISE NESSE BLOCO VOCÊ É OBRIGADO A COMPROVAR MOSTRANDO A EVIDÊNCIA DO TRECHO QUE FOI ANALISADO. Use o conteúdo da chave {"texto"} da respectiva interação na análise que está sendo feita para comprovar.****

Formato de entrega OBRIGATÓRIO:

O status [status_final] é evidenciado através desse total de ocorrências: [total_ocorrencias], onde obtivemos as seguintes análises:

- **Interação [id_interacao]**: 
  - **Texto (Evidência)**: "[texto]"
  - **Canal**: [canal]
  - **Produto**: [produto]
  - **Dimensão**: [dimensao]
  - **Driver**: [driver]
  - **Intent**: [intent]
  - **Emoção Dominante**: [emocao_dominante]
  - **Sentimento Geral**: [sentimento_geral]
  - **Nível Severidade**: [nivel_severidade]
  - **Root Cause**: [root_cause]
  - **Churn Risco**: [churn_risco]
  - **Risco Regulatorio**: [risco_regulatorio]
  - **Risco Segurança**: [risco_seguranca]
  - **Desfecho**: [desfecho]

(Repita o bloco de marcadores acima para TODAS as interações que estiverem dentro do array "analise_interacoes").
# CONCLUSÃO
Faça um apanhado geral e executivo dos blocos acima contendo:
* Um parágrafo resumindo a percepção final do atendimento.
* Tópicos com os pontos de destaque (positivos e negativos).
* Sugestões práticas para melhoria do atendimento ou processos, focadas na causa raiz identificada.
---
"""

# =========================================================
# 3. 🧠 FUNÇÃO DE CHAMADA (TEXTO ESTRUTURADO)
# =========================================================
def gerar_relatorio_executivo(texto_consolidado: str) -> str:
    """Envia os dados unidos para o GPT-4o gerar o relatório executivo final."""
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": PROMPT_REPORT_EXTRA},
                {"role": "user", "content": f"Gere o relatório estruturado com base nestes dados consolidados:\n\n{texto_consolidado}"}
            ],
            temperature=0.2 # Baixa temperatura para manter a estrutura do gabarito
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"❌ Erro na API OpenAI: {e}")
        return None

# =========================================================
# 4. 🚀 PROCESSAMENTO DOS RELATÓRIOS FINAIS
# =========================================================
arquivos_txt = list(DIR_ENTRADA.glob("*.txt"))

if not arquivos_txt:
    print("⚠️ Nenhum arquivo encontrado em 'unidos'. Verifique as etapas anteriores.")
else:
    print(f"📊 Iniciando Etapa Final: Gerando relatórios para {len(arquivos_txt)} casos...")

    for arquivo_path in arquivos_txt:
        # Regra de renomeação: trocar '_analises_integradas' por '_report_analises_extras'
        nome_novo = arquivo_path.name.replace("_analises_integradas", "_report_analises_extras")
        caminho_final = DIR_SAIDA / nome_novo

        if caminho_final.exists():
            print(f"✔️  [SKIP] Já processado: {nome_novo}")
            continue

        print(f"📝 [GERANDO REPORT] {arquivo_path.name}...")

        # Lê os dados consolidados (JSON + Rastreabilidade)
        conteudo_unido = arquivo_path.read_text(encoding="utf-8")

        # Chama a IA para redigir o relatório
        relatorio_final = gerar_relatorio_executivo(conteudo_unido)

        if relatorio_final:
            caminho_final.write_text(relatorio_final, encoding="utf-8")
            print(f"✅ [SUCESSO] Relatório salvo: {nome_novo}")

        # Rate Limit preventivo
        time.sleep(1)

print("\n" + "="*50)
print("🎉 PIPELINE DE MONITORIA IA CONCLUÍDO COM SUCESSO!")
print("="*50)