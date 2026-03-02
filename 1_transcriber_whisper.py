from pathlib import Path
from openai import OpenAI

# =========================================================
# 1. 🔑 CONFIGURAÇÕES E DIRETÓRIOS
# =========================================================

# Usamos Path() para garantir compatibilidade de SO e facilitar manipulação
CAMINHO_CHAVE = Path(r"L:\Relacionamento com Cliente - Qualidade\Célula Qualidade\Francisco\PROJETOS_MANUTENCAO\projetos_Top_Desk_NPS\oooo.txt")

if not CAMINHO_CHAVE.exists():
    raise FileNotFoundError(f"❌ Erro: Arquivo da chave OpenAI não encontrado em: {CAMINHO_CHAVE}")

# Leitura segura da API KEY
with open(CAMINHO_CHAVE, "r", encoding="utf-8") as f:
    api_key = f.read().strip()

if not api_key:
    raise ValueError("❌ Erro: A chave da OpenAI está vazia.")

# Inicialização do cliente
client = OpenAI(api_key=api_key)

# NOVOS DIRETÓRIOS SOLICITADOS
DIR_ENTRADA = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\audios")
DIR_SAIDA = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\transcricoes")

# Garante que a pasta de transcrições exista (equivalente ao mkdir -p)
DIR_SAIDA.mkdir(parents=True, exist_ok=True)

# =========================================================
# 2. 🔍 MAPEAMENTO DE ÁUDIOS
# =========================================================
# Busca recursiva por .wav (ignora maiúsculas/minúsculas no padrão)
arquivos_wav = list(DIR_ENTRADA.rglob("*.[wW][aA][vV]"))

print("-" * 50)
print(f"🚀 ÁUDIOS ENCONTRADOS NO REPOSITÓRIO: {len(arquivos_wav)}")
print("-" * 50 + "\n")

# =========================================================
# 3. 🎙️ FUNÇÃO DE TRANSCRIÇÃO (Whisper-1)
# =========================================================
def transcrever_audio(caminho_audio: Path) -> str:
    """Realiza a chamada para a API da OpenAI para transcrição."""
    try:
        with open(caminho_audio, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                model="whisper-1", 
                file=audio_file,
                language="pt"
            )
            return transcription.text
    except Exception as e:
        print(f"⚠️ Erro ao processar {caminho_audio.name}: {e}")
        return None

# =========================================================
# 4. 🚀 LOOP DE PROCESSAMENTO COM LOGS
# =========================================================
audios_sucesso = 0

for arquivo in arquivos_wav:
    # O atributo .stem retorna o nome do arquivo sem a extensão .wav
    caminho_txt = DIR_SAIDA / f"{arquivo.stem}.txt"
    
    # Verificação de persistência (não gasta API se o arquivo já existir)
    if caminho_txt.exists():
        print(f"✔️  [SKIP] Já processado: {arquivo.name}")
        audios_sucesso += 1
        continue
    
    print(f"🎙️  [PROCESSANDO] {arquivo.name}...")
    texto = transcrever_audio(arquivo)
    
    if texto:
        # Escrita atômica do texto em UTF-8
        caminho_txt.write_text(texto, encoding="utf-8")
        audios_sucesso += 1

print("\n" + "=" * 50)
print(f"✅ RELATÓRIO FINAL: {audios_sucesso}/{len(arquivos_wav)} transcritos.")
print("=" * 50)