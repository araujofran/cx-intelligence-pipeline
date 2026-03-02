import time
import json
import pandas as pd
from pathlib import Path
from openai import OpenAI

# =========================================================
# 1. 🔑 CONFIGURAÇÕES E DIRETÓRIOS
# =========================================================

CAMINHO_CHAVE = Path(r"L:\Relacionamento com Cliente - Qualidade\Célula Qualidade\Francisco\PROJETOS_MANUTENCAO\projetos_Top_Desk_NPS\oooo.txt")

if not CAMINHO_CHAVE.exists():
    raise FileNotFoundError("❌ Chave OpenAI não encontrada.")

with open(CAMINHO_CHAVE, "r", encoding="utf-8") as f:
    api_key = f.read().strip()

client = OpenAI(api_key=api_key)

# DIRETÓRIOS ATUALIZADOS CONFORME SOLICITAÇÃO
DIR_ENTRADA = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\report_analises_resumo")
DIR_SAIDA_JSON = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\report_chaves_valor")
DIR_EXCEL = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\excel_consolidado")
CAMINHO_EXCEL = DIR_EXCEL / "Relatorio_Consolidado_CX_Churn.xlsx"

DIR_SAIDA_JSON.mkdir(parents=True, exist_ok=True)
DIR_EXCEL.mkdir(parents=True, exist_ok=True)

# =========================================================
# 2. 🧠 PROMPT EXTRATOR (PARSER DETERMINÍSTICO)
# =========================================================
PROMPT_EXTRATOR_EXCEL = r"""
---
## 📦 PROMPT — EXTRATOR ESTRUTURADO (VERSÃO 2 — 10 BLOCOS)
---
## 📦 PROMPT — EXTRATOR ESTRUTURADO DE RELATÓRIO IA MONITORIA CX (VERSÃO 2 — 10 BLOCOS)

**FUNÇÃO DO MODELO:**
Você é um parser determinístico de relatórios estruturados.
Sua função é ler o relatório IA (modelo 10 blocos) e extrair apenas as chaves solicitadas, retornando JSON válido.

Você não interpreta.
Você não resume.
Você não reescreve.
Você apenas extrai.

---

# ⚠️ REGRAS CRÍTICAS ABSOLUTAS

1. Não resumir texto.
2. Não interpretar.
3. Não deduzir.
4. Não corrigir gramática.
5. Não explicar.
6. Não comentar.
7. Não reorganizar conteúdo.
8. Não inventar dados.
9. Se não existir informação → texto = "".
10. Nunca usar null.
11. Nunca alterar nomes das chaves JSON.
12. Retornar APENAS JSON válido.
13. Nenhum texto fora do JSON.
14. Saída deve ser determinística.
15. Nunca repetir chave JSON.

---

# 🔒 PROTOCOLO UNIVERSAL DE SERIALIZAÇÃO

Todos os campos textuais devem ser convertidos para linha única:

- Quebra de linha → substituir por |
- Nunca usar ;
- Nunca usar vírgula para separar blocos
- Nunca manter quebra real
- Nunca usar listas JSON
- Nunca explicar conteúdo
- Nunca alterar pontuação original

---

# 📌 REGRAS ESPECÍFICAS POR BLOCO

## BLOCO 1 — IDENTIFICAÇÃO DA INTERAÇÃO

Extrair TUDO do bloco "1 - IDENTIFICAÇÃO DA INTERAÇÃO"
Manter formato original convertido para linha única.

---

## BLOCO 2 — RESUMO EXECUTIVO

Extrair texto completo do bloco "2- RESUMO EXECUTIVO"
Converter para linha única.

---

## BLOCO 3 — ANALISE DE SENTIMENTO

Extrair linha da tabela.
Formato final obrigatório:

Emocao (Intensidade) Risco Intencao

Exemplo:
frustração (baixo informacional) médio obter_informacao_especifica

---

## BLOCO 4 — AVALIAÇÃO DE QUALIDADE

Extrair APENAS as NOTAS numéricas.

Formato obrigatório:

Relacionamento=0.5 | Linguagem=0.5 | Conducao=0.5 | Procedimento=0.5 | Resolucao=0.0 | NotaGeral=3.0

---

## BLOCO 5 — VETO ABSOLUTO

Se houver veto:
Extrair Motivo e Regra aplicada.

Se não houver:
"NAO HOUVE VETO ABSOLUTO"

---

## BLOCO 6 — DIMENSÕES DE RISCO

Para cada dimensão encontrada, gerar:

Dimensao (Severidade) Risco

Se houver múltiplas, separar com |

Exemplo:
churn (S3) médio | regulatorio (S1) alto

---

## BLOCO 7 — OBSERVAÇÕES

Extrair conteúdo completo do bloco 7 convertido para linha única.

---

## BLOCO 8 — RELATÓRIO DE RASTREABILIDADE ANALÍTICA

Extrair integralmente.
Converter quebras em |.

---

## BLOCO 9 — AVALIAÇÃO CIEX-DIMENSÕES

Extrair integralmente.
Converter quebras em |.

---

## BLOCO 10 — CONCLUSÃO

Extrair integralmente.
Converter quebras em |.

---

# 📊 FORMATO DE SAÍDA OBRIGATÓRIO

```json
{
  "relatorio_detalhado": {
    "identificacao_atendimento": "",
    "resumo_executivo": "",
    "analise_sentimento": "",
    "avaliacao_qualidade_notas": "",
    "veto_absoluto": "",
    "dimensoes_risco": "",
    "observacoes": "",
    "rastreabilidade_analitica": "",
    "avaliacao_ciex_dimensoes": "",
    "conclusao": "",
    "churn_risco": "",
    "canal": ""
  }
}
"""

def extrair_json_ia(texto_entrada: str) -> str:
    """Chama a IA para converter o relatório textual em JSON puro."""
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": PROMPT_EXTRATOR_EXCEL},
                {"role": "user", "content": f"Extraia os dados:\n\n{texto_entrada}"}
            ],
            temperature=0.0,
            response_format={"type": "json_object"}
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"❌ Erro na API: {e}")
        return None

# =========================================================
# 3. ⚙️ PROCESSAMENTO EM LOTE (GERAÇÃO DOS JSONs)
# =========================================================
arquivos_txt = list(DIR_ENTRADA.glob("*.txt"))

if not arquivos_txt:
    print("⚠️ Nenhum arquivo encontrado para extração.")
else:
    print(f"🔄 Iniciando extração via IA para {len(arquivos_txt)} arquivos...")
    
    for arq_path in arquivos_txt:
        nome_novo = arq_path.name.replace(".txt", "_chaves_valor.txt")
        caminho_saida = DIR_SAIDA_JSON / nome_novo

        if caminho_saida.exists():
            continue

        print(f"💎 [EXTRAINDO] {arq_path.name}...")
        conteudo = arq_path.read_text(encoding="utf-8")
        
        resultado_json = extrair_json_ia(conteudo)
        
        if resultado_json:
            caminho_saida.write_text(resultado_json, encoding="utf-8")
        
        time.sleep(1)

# =========================================================
# 4. 🧩 CONSOLIDAÇÃO (PANDAS POWER)
# =========================================================
print("\n📊 Consolidando arquivos para Excel...")

lista_dados = []
arquivos_json = list(DIR_SAIDA_JSON.glob("*.txt"))

for arq_json in arquivos_json:
    try:
        dados_brutos = json.loads(arq_json.read_text(encoding="utf-8"))
        # Acessa a chave principal definida no prompt
        info = dados_brutos.get("relatorio_detalhado", {})
        info["Nome_Arquivo"] = arq_json.name
        lista_dados.append(info)
    except Exception as e:
        print(f"❌ Erro ao ler {arq_json.name}: {e}")

# Criação do DataFrame (Tabela)
df = pd.DataFrame(lista_dados)

if df.empty:
    print("🛑 FALHA: Nenhum dado extraído.")
else:
    # Blindagem e Reorganização
    for col in ["canal", "churn_risco"]:
        if col not in df.columns:
            df[col] = "Não Extraído"
    
    # Preenche vazios e remove quebras de linha reais que sobraram
    df = df.fillna("").replace(r'\n', '|', regex=True)

    # Reordenar colunas (Nome_Arquivo, canal e churn_risco primeiro)
    cols = ["Nome_Arquivo", "canal", "churn_risco"] + [c for c in df.columns if c not in ["Nome_Arquivo", "canal", "churn_risco"]]
    df = df[cols]

    # =========================================================
    # 5. 💾 SALVANDO EXCEL ESTILIZADO
    # =========================================================
    with pd.ExcelWriter(CAMINHO_EXCEL, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Analises_QA')
        
        # Ajustes de Estilo (Largura e Quebra de Texto)
        worksheet = writer.sheets['Analises_QA']
        for col_cells in worksheet.columns:
            column_letter = col_cells[0].column_letter
            worksheet.column_dimensions[column_letter].width = 45
            for cell in col_cells:
                cell.alignment = pd.io.formats.excel.ExcelFormatter.st_align_v_center_top
                from openpyxl.styles import Alignment
                cell.alignment = Alignment(wrapText=True, vertical='top')

    print(f"\n✅ SUCESSO ABSOLUTO!")
    print(f"📂 Excel salvo em: {CAMINHO_EXCEL}")