import streamlit as st
import pandas as pd
import re
import os
import pythoncom
import win32com.client as win32
from pathlib import Path

# ===================================================================
# 1. CONFIGURAÇÕES
# ===================================================================
CAMINHO_INPUT = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\excel_consolidado\Relatorio_Consolidado_CX_Churn.xlsx")
PASTA_SAIDA = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\email_enviado")
ARQUIVO_SAIDA_EXCEL = PASTA_SAIDA / "separadosChurns.xlsx"

EMAIL_DESTINATARIO = "francisco.ferreira@grupodaycoval.com.br;fferreira.araujo@hotmail.com"
ASSUNTO_EMAIL = "🚨 CHURNS ENCONTRADOS - Monitoria IA"

# ===================================================================
# 2. FUNÇÕES INTELIGENTES (LÓGICA DE NEGÓCIO)
# ===================================================================
def extrair_churn_texto(txt: str) -> str:
    """Extrai o nível de churn usando regex caso a coluna não exista."""
    if pd.isna(txt): return "nao_encontrado"
    match = re.search(r"churn\s*risco[^a-z0-9]{0,10}:\s*([a-záéíóú]+)", str(txt), re.IGNORECASE)
    if match:
        val = match.group(1).lower().replace("é", "e")
        return val
    return "nao_encontrado"

def extrair_canal(txt: str) -> str:
    """Extrai o canal de atendimento usando regex."""
    if pd.isna(txt): return "nao_identificado"
    match = re.search(r"canal[^a-z0-9]{0,10}:\s*([a-z_]+)", str(txt), re.IGNORECASE)
    return match.group(1) if match else "nao_identificado"

def resolver_churn(row, col_texto: str) -> str:
    """Decide de onde puxar a informação de churn."""
    if "churn_risco" in row.index and not pd.isna(row["churn_risco"]):
        return str(row["churn_risco"]).lower().strip()
    return extrair_churn_texto(row[col_texto])

# ===================================================================
# 3. UI - STREAMLIT
# ===================================================================
st.set_page_config(page_title="✉️ Alertas de Churn", page_icon="✉️")

st.title("✉️ Disparo Automático de Alertas de Churn")

# Layout de Colunas (Sidebar simulada)
col1, col2 = st.columns([1, 2])

with col1:
    st.markdown("### Controles")
    btn_executar = st.button("🚀 Executar Processo", type="primary", use_container_width=True)
    st.markdown("---")
    status_text = st.empty() # Placeholder para atualizar o texto dinamicamente
    barra_progresso = st.progress(0)

with col2:
    st.markdown("### Preview Email")
    preview_box = st.empty()

# ===================================================================
# 4. SERVER - LÓGICA DE EXECUÇÃO
# ===================================================================
if btn_executar:
    try:
        # =====================================================
        # LEITURA
        # =====================================================
        status_text.info("Lendo Excel...")
        barra_progresso.progress(10)
        
        if not CAMINHO_INPUT.exists():
            st.error("❌ Arquivo consolidado não encontrado.")
            st.stop()
            
        df = pd.read_excel(CAMINHO_INPUT)
        df.columns = df.columns.str.lower().str.replace(" ", "_")
        if "nome_arquivo" in df.columns:
            df = df.rename(columns={"nome_arquivo": "arquivos"})
            
        if "arquivos" not in df.columns:
            st.error("❌ Coluna 'arquivos' não encontrada.")
            st.stop()
            
        # Localiza a coluna de texto para extração
        colunas_texto = [c for c in df.columns if re.search(r"avaliacao_ciex_dimensoes|ciex_dimensoes", c, re.IGNORECASE)]
        if not colunas_texto:
            st.error("❌ Coluna de avaliação (texto) não encontrada.")
            st.stop()
        col_texto = colunas_texto[0]

        # =====================================================
        # EXTRAÇÃO E TRANSFORMAÇÃO (PANDAS)
        # =====================================================
        status_text.info("Extraindo informações vitais...")
        barra_progresso.progress(30)
        
        df["Texto_Avaliacao_Raw"] = df[col_texto].astype(str)
        df["Churn_Extraido"] = df.apply(lambda row: resolver_churn(row, col_texto), axis=1)
        df["Canal_Extraido"] = df["Texto_Avaliacao_Raw"].apply(extrair_canal)
        df["Nome_Curto"] = df["arquivos"].astype(str).str.replace(r"_report_chaves_valor|_analises_integradas|\.txt", "", regex=True)

        # =====================================================
        # CRIAÇÃO DA PASTA
        # =====================================================
        PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

        # =====================================================
        # GERAR EXCEL SEGREGADO
        # =====================================================
        status_text.info("Gerando Excel segregado...")
        barra_progresso.progress(50)
        
        categorias = df["Churn_Extraido"].unique()
        with pd.ExcelWriter(ARQUIVO_SAIDA_EXCEL, engine='openpyxl') as writer:
            for cat in categorias:
                dados = df[df["Churn_Extraido"] == cat]
                if dados.empty: continue
                # Nome da sheet limpo e limitado a 31 caracteres
                nome_sheet = str(cat).capitalize()[:31]
                dados.to_excel(writer, index=False, sheet_name=nome_sheet)

        # =====================================================
        # GERAR RELATÓRIOS TXT
        # =====================================================
        status_text.info("Criando relatórios TXT para anexo...")
        barra_progresso.progress(60)
        
        def gerar_txt(nivel: str, icone: str):
            dados = df[df["Churn_Extraido"] == nivel]
            if dados.empty: return None
            
            linhas_cabecalho = [f" - {row['Nome_Curto']} | Canal:{row['Canal_Extraido']}" for _, row in dados.iterrows()]
            detalhes = [str(t) for t in dados["Texto_Avaliacao_Raw"]]
            
            corpo = f"{icone}\n\n" + "\n".join(linhas_cabecalho) + "\n\nDETALHES\n\n" + "\n\n---\n\n".join(detalhes)
            
            caminho = PASTA_SAIDA / f"report_{nivel}.txt"
            caminho.write_text(corpo, encoding="utf-8")
            return str(caminho.resolve())

        anexos = [
            gerar_txt("alto", "🔴 CHURN ALTO"),
            gerar_txt("medio", "🟡 CHURN MÉDIO"),
            gerar_txt("baixo", "🟢 CHURN BAIXO")
        ]
        anexos = [a for a in anexos if a is not None]

        # =====================================================
        # MONTAR E-MAIL HTML
        # =====================================================
        status_text.info("Montando layout do e-mail...")
        barra_progresso.progress(80)
        
        def bloco_html(nivel):
            dados = df[df["Churn_Extraido"] == nivel]
            if dados.empty: return "<i>Nenhum caso identificado.</i>"
            lista = [f"<li>{row['Nome_Curto']} | {row['Canal_Extraido']}</li>" for _, row in dados.iterrows()]
            return f"<ul>{''.join(lista)}</ul>"

        html_body = f"""
        <h3>🔴 Alto Risco de Churn</h3>{bloco_html('alto')}
        <h3>🟡 Médio Risco de Churn</h3>{bloco_html('medio')}
        <h3>🟢 Baixo Risco de Churn</h3>{bloco_html('baixo')}
        """
        
        preview_box.markdown(html_body, unsafe_allow_html=True)

        # =====================================================
        # DISPARO OUTLOOK (COM INTERFACE)
        # =====================================================
        status_text.info("Comunicando com o Microsoft Outlook...")
        barra_progresso.progress(90)
        
        # OBRIGATÓRIO em threads do Streamlit
        pythoncom.CoInitialize() 
        
        outlook = win32.Dispatch('outlook.application')
        mail = outlook.CreateItem(0)
        mail.To = EMAIL_DESTINATARIO
        mail.Subject = ASSUNTO_EMAIL
        mail.HTMLBody = html_body
        
        # Adicionar Excel
        mail.Attachments.Add(str(ARQUIVO_SAIDA_EXCEL.resolve()))
        
        # Adicionar TXTs
        for anexo in anexos:
            if os.path.exists(anexo):
                mail.Attachments.Add(anexo)
                
        mail.Send()
        
        status_text.success("✅ Processo finalizado! E-mail disparado com sucesso.")
        barra_progresso.progress(100)
        
    except Exception as e:
        st.error(f"❌ Erro durante a execução: {e}")
        status_text.error("Falha no processo.")