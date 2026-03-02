import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import re
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from pathlib import Path
import io

# =====================================================================
# 1. CONFIGURAÇÕES DA PÁGINA E CSS (THEME)
# =====================================================================
st.set_page_config(page_title="🌌 CX Intelligence Dashboard", layout="wide", page_icon="🌌")

# Injetando o CSS customizado (Mantendo a sua estética cibernética)
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
        background-size: 400% 400%;
        animation: gradientBG 18s ease infinite;
        color: white;
    }
    @keyframes gradientBG {
        0% {background-position: 0% 50%;}
        50% {background-position: 100% 50%;}
        100% {background-position: 0% 50%;}
    }
    .metric-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 0 20px rgba(0,242,254,0.15);
    }
    .metric-value { font-size: 2rem; font-weight: bold; color: #00f2fe; }
    .metric-label { font-size: 1rem; color: #e0e0e0; }
</style>
""", unsafe_allow_html=True)

# =====================================================================
# 2. CARREGAMENTO E TRATAMENTO DE DADOS (CACHE)
# =====================================================================
# O @st.cache_data evita que o Python leia o Excel toda vez que você clica em um botão
@st.cache_data
def carregar_dados():
    caminho_excel = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\excel_consolidado\Relatorio_Consolidado_CX_Churn.xlsx")
    
    if not caminho_excel.exists():
        st.error(f"❌ Arquivo não encontrado: {caminho_excel}")
        return pd.DataFrame()

    df = pd.read_excel(caminho_excel)
    
    # Padroniza nomes das colunas
    df.columns = df.columns.str.lower().str.replace(" ", "_")
    if "nome_arquivo" in df.columns:
        df = df.rename(columns={"nome_arquivo": "arquivos"})

    # Função de Extração via Regex
    def extrair_nota(texto, chave):
        if pd.isna(texto): return None
        match = re.search(fr"{chave}=([0-9\.]+)", str(texto))
        return float(match.group(1)) if match else None

    # Aplica a extração se a coluna existir
    if "avaliacao_qualidade_notas" in df.columns:
        df["nota_cordialidade"] = df["avaliacao_qualidade_notas"].apply(lambda x: extrair_nota(x, "Relacionamento"))
        df["nota_linguagem"] = df["avaliacao_qualidade_notas"].apply(lambda x: extrair_nota(x, "Linguagem"))
        df["nota_conducao"] = df["avaliacao_qualidade_notas"].apply(lambda x: extrair_nota(x, "Conducao"))
        df["nota_procedimento"] = df["avaliacao_qualidade_notas"].apply(lambda x: extrair_nota(x, "Procedimento"))
        df["nota_resolucao_fcr"] = df["avaliacao_qualidade_notas"].apply(lambda x: extrair_nota(x, "Resolucao"))
        df["nota_geral"] = df["avaliacao_qualidade_notas"].apply(lambda x: extrair_nota(x, "NotaGeral"))

    df["id_seq"] = range(1, len(df) + 1)
    
    if "churn_risco" in df.columns:
        df["churn_limpo_app"] = df["churn_risco"].astype(str).str.lower().str.strip()
    else:
        df["churn_limpo_app"] = "analise nao encontrada"
        
    df["nome_curto"] = "Prot: " + df["arquivos"].astype(str)
    
    return df

df_bruto = carregar_dados()

if df_bruto.empty:
    st.stop()

# =====================================================================
# 3. SIDEBAR (FILTROS)
# =====================================================================
with st.sidebar:
    st.header("⚙️ Controles")
    if st.button("🔄 Atualizar Dados"):
        carregar_dados.clear() # Limpa o cache para ler o Excel novamente
        st.rerun()
    
    st.divider()
    
    opcoes_churn = ["Todos"] + sorted(list(df_bruto["churn_limpo_app"].unique()))
    filtro_churn = st.multiselect("Filtro Churn:", options=opcoes_churn, default=["Todos"])

# Lógica de Filtragem
if "Todos" in filtro_churn or not filtro_churn:
    df_filtrado = df_bruto
else:
    df_filtrado = df_bruto[df_bruto["churn_limpo_app"].isin(filtro_churn)]

# =====================================================================
# 4. ESTRUTURA DE ABAS (TABS)
# =====================================================================
st.title("🌌 CX Intelligence Dashboard")

tab1, tab2, tab3, tab4 = st.tabs(["📊 Visão Geral", "🔍 Deep Dive", "☁️ Text Mining", "🗃️ Tabela de Dados"])

# ---------------------------------------------------------------------
# ABA 1: VISÃO GERAL
# ---------------------------------------------------------------------
with tab1:
    # KPIs
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"<div class='metric-card'><div class='metric-label'>Protocolos</div><div class='metric-value'>{df_filtrado['arquivos'].nunique()}</div></div>", unsafe_allow_html=True)
    with col2:
        media_geral = df_filtrado["nota_geral"].mean() if "nota_geral" in df_filtrado else 0
        st.markdown(f"<div class='metric-card'><div class='metric-label'>Nota Média</div><div class='metric-value'>{media_geral:.2f}</div></div>", unsafe_allow_html=True)
    with col3:
        criticos = len(df_filtrado[df_filtrado["churn_limpo_app"].isin(["alto", "médio"])])
        st.markdown(f"<div class='metric-card'><div class='metric-label'>Casos Críticos</div><div class='metric-value' style='color:#ff4d6d;'>{criticos}</div></div>", unsafe_allow_html=True)
    
    st.write("---")
    
    # Gauge & Radar
    c1, c2 = st.columns(2)
    with c1:
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = media_geral,
            title = {'text': "Score Geral de Qualidade"},
            gauge = {'axis': {'range': [None, 10]}, 'bar': {'color': "#00f2fe"}}
        ))
        fig_gauge.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={'color': "white"})
        st.plotly_chart(fig_gauge, use_container_width=True)

    with c2:
        colunas_radar = ["nota_cordialidade", "nota_linguagem", "nota_conducao", "nota_procedimento", "nota_resolucao_fcr"]
        if all(col in df_filtrado.columns for col in colunas_radar):
            medias_radar = df_filtrado[colunas_radar].mean().tolist()
            fig_radar = go.Figure(data=go.Scatterpolar(
                r=medias_radar,
                theta=["Cordialidade", "Linguagem", "Condução", "Procedimento", "Resolução"],
                fill='toself', line=dict(color="#4facfe")
            ))
            fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 1])), paper_bgcolor="rgba(0,0,0,0)", font={'color': "white"})
            st.plotly_chart(fig_radar, use_container_width=True)

    # Barras e Histograma
    c3, c4 = st.columns(2)
    with c3:
        if "nota_geral" in df_filtrado.columns:
            fig_hist = px.histogram(df_filtrado, x="nota_geral", title="Distribuição de Notas", color_discrete_sequence=["#4facfe"])
            fig_hist.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font={'color': "white"})
            st.plotly_chart(fig_hist, use_container_width=True)
            
    with c4:
        if all(col in df_filtrado.columns for col in colunas_radar):
            fig_bar = px.bar(x=["Cordialidade", "Linguagem", "Condução", "Procedimento", "Resolução"], y=medias_radar, title="Média por Pilar", color_discrete_sequence=["#00f2fe"])
            fig_bar.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font={'color': "white"})
            st.plotly_chart(fig_bar, use_container_width=True)

# ---------------------------------------------------------------------
# ABA 2: DEEP DIVE
# ---------------------------------------------------------------------
with tab2:
    if "nota_geral" in df_filtrado.columns:
        c1, c2 = st.columns(2)
        with c1:
            top5 = df_filtrado.nlargest(5, "nota_geral")
            fig_top = px.bar(top5, x="nota_geral", y="nome_curto", orientation='h', title="Top 5 Atendimentos", color_discrete_sequence=["#2ec4b6"])
            fig_top.update_layout(yaxis={'categoryorder':'total ascending'}, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font={'color': "white"})
            st.plotly_chart(fig_top, use_container_width=True)
            
        with c2:
            bottom5 = df_filtrado.nsmallest(5, "nota_geral")
            fig_bottom = px.bar(bottom5, x="nota_geral", y="nome_curto", orientation='h', title="Bottom 5 Atendimentos", color_discrete_sequence=["#ff4d6d"])
            fig_bottom.update_layout(yaxis={'categoryorder':'total descending'}, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font={'color': "white"})
            st.plotly_chart(fig_bottom, use_container_width=True)

    if "nota_resolucao_fcr" in df_filtrado.columns:
        # Lógica de status
        def clas_resolucao(nota):
            if pd.isna(nota): return "Sem Dado"
            if nota >= 0.8: return "Resolvido"
            if nota == 0: return "Zero"
            return "Parcial"
            
        df_filtrado["status_resolucao"] = df_filtrado["nota_resolucao_fcr"].apply(clas_resolucao)
        fig_donut = px.pie(df_filtrado, names="status_resolucao", hole=0.6, title="Status de Resolução (FCR)", color_discrete_sequence=["#2ec4b6", "#ff4d6d", "#ffc857"])
        fig_donut.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={'color': "white"})
        st.plotly_chart(fig_donut, use_container_width=True)

# ---------------------------------------------------------------------
# ABA 3: TEXT MINING (WORDCLOUD)
# ---------------------------------------------------------------------
with tab3:
    st.subheader("Nuvem de Palavras - Conclusões")
    if "conclusao" in df_filtrado.columns:
        textos = " ".join(df_filtrado["conclusao"].dropna().astype(str).tolist())
        
        # Stopwords básicas em PT
        stopwords_pt = set(["o", "a", "os", "as", "um", "uma", "de", "do", "da", "em", "no", "na", "para", "com", "que", "é", "e", "não", "ao", "se", "por", "como", "mais", "mas", "foi", "sua", "seu"])
        
        if textos.strip():
            wc = WordCloud(width=800, height=400, background_color="rgba(255, 255, 255, 0)", mode="RGBA", stopwords=stopwords_pt, colormap="cyan_r").generate(textos)
            
            fig, ax = plt.subplots(figsize=(10, 5))
            ax.imshow(wc, interpolation='bilinear')
            ax.axis("off")
            fig.patch.set_alpha(0) # Fundo transparente
            st.pyplot(fig)
        else:
            st.info("Sem dados de texto suficientes para gerar a nuvem.")
    else:
        st.warning("Coluna 'conclusao' não encontrada no dataset.")

# ---------------------------------------------------------------------
# ABA 4: TABELA E EXPORTAÇÃO
# ---------------------------------------------------------------------
with tab4:
    st.subheader("Tabela de Dados Interativa")
    st.dataframe(df_filtrado, use_container_width=True)
    
    # Lógica de Download
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df_filtrado.to_excel(writer, index=False, sheet_name='Exportacao')
    
    st.download_button(
        label="📥 Baixar Excel Filtrado",
        data=buffer.getvalue(),
        file_name="Relatorio_Dashboard_Export.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )