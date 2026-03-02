import time
import re
from pathlib import Path
from openai import OpenAI

# =========================================================
# 1. 🔑 CONFIGURAÇÕES E DIRETÓRIOS
# =========================================================

CAMINHO_CHAVE = Path(r"L:\Relacionamento com Cliente - Qualidade\Célula Qualidade\Francisco\PROJETOS_MANUTENCAO\projetos_Top_Desk_NPS\oooo.txt")

if not CAMINHO_CHAVE.exists():
    raise FileNotFoundError("❌ Arquivo da chave OpenAI não encontrado.")

with open(CAMINHO_CHAVE, "r", encoding="utf-8") as f:
    api_key = f.read().strip()

client = OpenAI(api_key=api_key)

# DIRETÓRIOS LOCAIS DE ENTRADA E SAÍDA
DIR_ENTRADA = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\report_analises")
DIR_SAIDA = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\report_analises_resumo")

DIR_SAIDA.mkdir(parents=True, exist_ok=True)

# =========================================================
# 2. 🧠 PROMPT DE RESUMO ESTRUTURADO (PRESERVAÇÃO DO RIGOR)
# =========================================================
PROMPT_RESUMO = r"""
Você é um Analista Especialista em Experiência do Cliente (CX) e Qualidade (QA).
Sua função é ler um relatório analítico e reconstruí-lo EXATAMENTE no formato abaixo.

════════════════════════════════════════
⚠️ REGRAS CRÍTICAS (OBRIGATÓRIAS)
════════════════════════════════════════

1. Não inventar dados
2. Não omitir blocos
3. Não alterar ordem
4. Não resumir blocos obrigatórios
5. Não explicar nada fora do template
6. Se algum dado não existir → escrever:
   "Não identificado no relatório"
7. Se faltar qualquer seção → resposta inválida
8. A saída deve conter TODOS os 10 blocos
9. Nunca adicionar comentários
10. Nunca mudar títulos
11. Nunca mudar emojis
12. Nunca alterar nomes de colunas

Se qualquer regra falhar → regenere internamente antes de responder.

════════════════════════════════════════
FORMATO OBRIGATÓRIO DE SAÍDA
════════════════════════════════════════

📊 📄 MODELO PADRÃO IDEAL DE RELATÓRIO IA – MONITORIA CX
________________________________________

1️ - IDENTIFICAÇÃO DA INTERAÇÃO

Campo | Informação
Canal | [Extrair]
Produto | [Extrair]
Tipo de Demanda | [Extrair]
Cliente Reincidente | [Inferir]
Possível Risco Bacen | [Extrair]
Status Final | [Extrair]

________________________________________
2️- RESUMO EXECUTIVO (Máximo 6 linhas)
[Gerar resumo]

________________________________________
3- ANALISE DE SENTIMENTO

Construir tabela usando SOMENTE dados do bloco:
# AVALIAÇÃO CIEX-DIMENSÕES

Colunas:

Emoção Predominante → valor de **Emoção Dominante**
Intensidade → converter **Nível Severidade**:
S1 = alto (crítico)
S2 = médio (atenção)
S3 = baixo (informacional)

Risco → valor de **Churn Risco**
Intenção → valor de **Intent**

________________________________________
4- AVALIAÇÃO DE QUALIDADE

Usar dados do bloco:
# AVALIAÇÃO ATENDIMENTO

Colunas:

BLOCO
Relacionamento (Cordialidade)
Linguagem
Condução
Procedimento
Resolução (FCR)
Nota Geral

NOTA
Extrair valores numéricos do relatório

OBSERVAÇÃO
Gerar análise baseada nas respostas encontradas em:
## 📊 RELATÓRIO DE RASTREABILIDADE ANALÍTICA

________________________________________
5️- VETO ABSOLUTO

Se houver veto:
Motivo:
Regra aplicada:

Se NÃO houver:
*NAO HOUVE NESSA TRANSCRIÇÃO A APLICAÇÃO DE VETO ABSOLUTO*

________________________________________
6 - DIMENSÕES DE RISCO

Usar bloco:
# AVALIAÇÃO CIEX-DIMENSÕES

Colunas:

Dimensão → **Dimensão**
Severidade → **Nível Severidade**
Risco → **Churn Risco**

Uma linha para cada interação encontrada.

________________________________________
7- OBSERVAÇÕES

Usar bloco:
# CONCLUSÃO

Responder em tópicos:

O QUE FUNCIONOU?
O QUE GEROU RISCO?
QUAL FOI O DIRECIONAMENTO?

________________________________________
8. ## 📊 RELATÓRIO DE RASTREABILIDADE ANALÍTICA
Copiar bloco integral sem alterar nada.

________________________________________
9. # AVALIAÇÃO CIEX-DIMENSÕES
Copiar bloco integral sem alterar nada.

________________________________________
10. # CONCLUSÃO
Copiar bloco integral sem alterar nada.

════════════════════════════════════════
REGRA FINAL DE VALIDAÇÃO
════════════════════════════════════════

Antes de responder verifique:

✔ Existem 10 blocos  
✔ Ordem correta  
✔ Nenhum bloco faltando  
✔ Nenhum título alterado  
✔ Nenhuma seção resumida  

Se algo falhar → corrigir antes de enviar.

RESPONDA APENAS O RELATÓRIO.
"""

# =========================================================
# 3. 🤖 FUNÇÃO API COM SISTEMA DE RETENTATIVAS (RETRY LOGIC)
# =========================================================
def chamar_openai_resumo(texto: str, tentativas: int = 3) -> str:
    """Chama a API com lógica de retry para garantir estabilidade."""
    for i in range(tentativas):
        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": PROMPT_RESUMO},
                    {"role": "user", "content": f"Reescreva:\n{texto}"}
                ],
                temperature=0.1,
                timeout=120
            )
            return response.choices[0].message.content
        except Exception as e:
            wait_time = 2 * (i + 1)
            print(f"⚠️ Tentativa {i+1} falhou: {e}. Tentando em {wait_time}s...")
            time.sleep(wait_time)
    return None

# =========================================================
# 4. ⚙️ PROCESSAMENTO EM LOTE
# =========================================================
arquivos = list(DIR_ENTRADA.glob("*.txt"))

if not arquivos:
    print("⚠️ Nenhum arquivo encontrado em 'report_analises'.")
else:
    print(f"\n🚀 Iniciando processamento: {len(arquivos)} arquivos\n")
    
    sucesso = 0
    erro = 0

    for arq_path in arquivos:
        nome_arquivo = arq_path.name
        # Regra de renomeação: .txt para _resumo.txt
        saida_nome = nome_arquivo.replace(".txt", "_resumo.txt")
        caminho_saida = DIR_SAIDA / saida_nome

        if caminho_saida.exists():
            print(f"⏭ Já existe: {saida_nome}")
            sucesso += 1
            continue

        print(f"📄 Processando: {nome_arquivo}")
        
        # Leitura do relatório completo (unido + report anterior)
        texto_entrada = arq_path.read_text(encoding="utf-8")
        
        # Chamada robusta da IA
        resultado = chamar_openai_resumo(texto_entrada)

        if resultado:
            caminho_saida.write_text(resultado, encoding="utf-8")
            sucesso += 1
            print(f"✅ Concluído: {saida_nome}\n")
        else:
            erro += 1
            print(f"❌ Falha definitiva após tentativas: {nome_arquivo}\n")

        # Pequena pausa para evitar Rate Limit
        time.sleep(1)

    print("=" * 40)
    print("🏁 FINALIZADO")
    print(f"Sucesso: {sucesso}")
    print(f"Erros: {erro}")
    print("=" * 40)