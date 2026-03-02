import re
from pathlib import Path

# =========================================================
# 1. DIRETÓRIOS DE ENTRADA E SAÍDA
# =========================================================
# Mantendo o r"" para caminhos Windows (Best Practice!)
DIR_EMOCOES = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\enredo_emocoes")
DIR_CX_MONITORIA = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\monitoria_cx")
DIR_SAIDA = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\unidos")

# Criar a pasta de saída (equivalente ao dir.create recursive=TRUE)
DIR_SAIDA.mkdir(parents=True, exist_ok=True)

# =========================================================
# 2. LÓGICA DE RELACIONAMENTO E UNIFICAÇÃO
# =========================================================

# Listar todos os arquivos .txt na pasta de emoções
arquivos_emocoes = list(DIR_EMOCOES.glob("*.txt"))

if not arquivos_emocoes:
    print("⚠️ Nenhum arquivo encontrado na pasta 'enredo_emocoes'.")
else:
    print(f"🚀 Iniciando a unificação. Arquivos em 'emocões': {len(arquivos_emocoes)}")
    
    contador_sucesso = 0
    
    for caminho_emocao in arquivos_emocoes:
        # Extrair o ID numérico (equivalente ao str_extract ^[0-9]+)
        # O método .name pega apenas o nome do arquivo, ex: "12345_emocoes.txt"
        match = re.search(r"^\d+", caminho_emocao.name)
        
        if not match:
            continue
            
        id_chamado = match.group()
        
        # Construir o caminho do arquivo correspondente na pasta cx_monitoria
        nome_arquivo_cx = f"{id_chamado}_cx_monitoria.txt"
        caminho_cx = DIR_CX_MONITORIA / nome_arquivo_cx
        
        # Verificar se o par existe (equivalente ao file.exists)
        if caminho_cx.exists():
            # Ler conteúdo (Python simplifica o readLines + collapse)
            conteudo_emocao = caminho_emocao.read_text(encoding="utf-8")
            conteudo_cx = caminho_cx.read_text(encoding="utf-8")
            
            # Criar o template unificado
            texto_unificado = (
                "=========================================================\n"
                "🎯 PARTE 1: EMOÇÕES E SCORECARD (QA)\n"
                "=========================================================\n\n"
                f"{conteudo_emocao}\n\n\n"
                "=========================================================\n"
                "🧠 PARTE 2: CX MONITORIA E RISCOS (COMPLIANCE)\n"
                "=========================================================\n\n"
                f"{conteudo_cx}"
            )
            
            # Definir saída
            nome_saida = f"{id_chamado}_analises_integradas.txt"
            caminho_saida_final = DIR_SAIDA / nome_saida
            
            # Salvar (Equivalente ao writeLines)
            caminho_saida_final.write_text(texto_unificado, encoding="utf-8")
            
            print(f"✅ Sucesso: Arquivo unificado -> {nome_saida}")
            contador_sucesso += 1
        else:
            print(f"⚠️ Par não encontrado: Faltando monitoria para o ID {id_chamado}")

    print("-" * 50)
    print(f"🎉 Processo concluído! Total integrado: {contador_sucesso}")