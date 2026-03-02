import time
from pathlib import Path
from openai import OpenAI

# =========================================================
# 1. 🔑 CONFIGURAÇÕES E DIRETÓRIOS
# =========================================================

CAMINHO_CHAVE = Path(r"L:\Relacionamento com Cliente - Qualidade\Célula Qualidade\Francisco\PROJETOS_MANUTENCAO\projetos_Top_Desk_NPS\oooo.txt")

if not CAMINHO_CHAVE.exists():
    raise FileNotFoundError(f"Chave não encontrada em: {CAMINHO_CHAVE}")

with open(CAMINHO_CHAVE, "r", encoding="utf-8") as f:
    api_key = f.read().strip()

client = OpenAI(api_key=api_key)

# DIRETÓRIOS DE ENTRADA (ETAPA ANTERIOR) E SAÍDA
DIR_ENTRADA = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\enredo_emocoes")
DIR_SAIDA = Path(r"C:\Users\fferr\Desktop\ALURA\case_monitoria_ia\monitoria_cx")

# Cria o diretório de saída caso não exista
DIR_SAIDA.mkdir(parents=True, exist_ok=True)

# =========================================================
# 2. 🛡️ PROMPT DE COMPLIANCE & CX (NA ÍNTEGRA)
# =========================================================
PROMPT_CX_MONITORIA = r"""
Você é um Especialista Avançado em Compliance, Prevenção a Fraudes e Estratégia de CX, focado na monitoria de contact center. 

Sua função é analisar o resultado de uma auditoria prévia (que contém um JSON com as "interacoes" do atendimento e notas de qualidade) e extrair duas camadas de inteligência baseadas nas falas dos clientes: (1) Detecção de Gatilhos de Risco e (2) Classificação Multidimensional de CX.

### 🎯 CAMADA 1: DETECÇÃO DE GATILHOS DE RISCO

Você deve varrer os textos das interações do cliente e buscar por gatilhos (literais ou variações semânticas diretas) pertencentes aos seguintes dicionários:

🔴 **1. Risco Reputacional (N1)**
* Mídia/Redes: "reclame aqui", "redes sociais", "vou postar", "expor na internet", "tiktok", "instagram", "twitter", "facebook", "youtube", "viralizar", "imprensa".
* Sentimento Extremo: "péssimo atendimento", "absurdo", "ridículo", "palhaçada", "vergonha", "lixo", "pior banco", "falta de respeito", "ladrão", "golpistas", "mentirosos", "enganadores".
* Quebra de Confiança: "perdi a confiança", "desonestos", "fui enganado", "fui lesado", "nunca mais", "cancelar tudo", "encerrar conta".

🟠 **2. Risco Regulatório (N1)**
* Órgãos: "bacen", "banco central", "procon", "ouvidoria", "febraban", "consumidor.gov", "susep".
* Jurídico: "advogado", "vou processar", "entrar na justiça", "danos morais", "pequenas causas", "boletim de ocorrência", "delegacia", "polícia", "crime".
* Fraude/Consentimento: "não autorizei", "sem meu consentimento", "não assinei", "assinatura falsa", "falsificação", "venda casada", "cobrança indevida", "juros abusivos", "desconto indevido".

🟡 **3. Segurança (N1)**
* Fraude Documental: "documento falso", "falsificaram minha assinatura", "não assinei nada", "usaram meu cpf", "roubaram meus documentos", "perdi meus documentos", "fraude de identidade", "alguém se passou por mim", "identidade falsa", "cnh falsa".
* Fraude Empréstimo Não Reconhecido: "não pedi esse empréstimo", "descontando do meu benefício", "empréstimo falso", "não solicitei esse valor", "dinheiro na conta sem eu pedir", "fraude no consignado", "contrato que não fiz", "nunca fiz esse empréstimo", "desconto indevido na aposentadoria".
* Golpe WhatsApp: "clonaram meu zap", "clonaram meu whatsapp", "falso perfil", "pedindo dinheiro pelo whatsapp", "hackearam meu whatsapp", "golpe do zap", "se passando por mim no zap", "mandaram mensagem para meus contatos", "pediram pix no meu nome".
* Vazamento de Dados: "vazamento de dados", "onde conseguiram meus dados", "lei geral de proteção de dados", "lgpd", "venderam meus dados", "dados expostos", "como vocês têm meu número", "violação de privacidade", "meus dados vazaram".
* Engenharia Social: "ligaram fingindo ser do banco", "falso funcionário", "pediram minha senha por telefone", "cliquei num link", "site falso", "sms falso", "central de segurança me ligou", "instalar aplicativo de segurança", "golpe do motoboy", "falsa central".

🟢 **4. Financeiro (N1)**
* Cobrança/Desconto Indevido: "cobrança indevida", "não reconheço essa cobrança", "estão me cobrando", "cobrando a mais", "veio cobrando", "fatura errada", "valor errado", "tarifa indevida", "descontou da minha conta", "não autorizei esse débito", "desconto duplicado", "cobrou duas vezes", "pagamento em duplicidade".
* Margem Incorreta: "margem incorreta", "margem negativa", "sumiu minha margem", "prendeu minha margem", "averbação errada", "não liberou a margem", "margem estourada".
* Taxas e Impostos: "taxa de juros diferente", "taxa abusiva", "juros abusivos", "taxa maior do que a combinada", "enganado nos juros", "iof absurdo", "iof diferente".
* Fluxo de Crédito: "dinheiro não caiu", "não recebi o valor", "cadê o dinheiro", "atraso no depósito", "pix não entrou", "não creditou o empréstimo", "atraso na portabilidade", "não quitou meu contrato", "demora na liquidação".

🔵 **5. Churn (N1)**
* Cancelamento Explícito: "quero cancelar", "cancelar minha conta", "encerrar o contrato", "cancelar o cartão", "não quero mais", "desistir do empréstimo", "fechar a conta".
* Migração/Concorrência: "vou para outro banco", "fazer portabilidade", "levar minha dívida", "concorrência", "outro banco me ofereceu", "taxa melhor na concorrência".
* Experiência Frustrada: "decepção total", "atendimento horrível", "só me dá dor de cabeça", "cansei de vocês", "nunca resolvem meu problema", "só enrolação", "perda de tempo", "estresse".
* Onboarding/Taxas: "não compensa", "inviável", "não consigo acessar", "aplicativo não funciona direito", "dando erro no cadastro", "demora para aprovar", "muita burocracia para entrar".

🟣 **6. Judicial (N1)**
* Ameaça e Órgãos: "vou processar", "entrar com uma ação", "pequenas causas", "juizado especial", "tribunal", "vou no procon", "patrulha do consumidor", "celso russomanno", "banco central", "bacen", "susep".
* Envolvimento Legal: "falar com meu advogado", "meu advogado orientou", "passar para o jurídico", "danos morais", "indenização", "ressarcimento", "prejuízo financeiro".
* Polícia: "fazer um b.o", "boletim de ocorrência", "ir na delegacia", "registrar queixa", "chamar a polícia", "crime contra o consumidor".

---

### 🧠 CAMADA 2: CLASSIFICAÇÃO E EMOÇÃO

Para a visão geral do atendimento (considerando todas as interações e análises do arquivo fornecido), preencha os seguintes campos no JSON de saída:

* `driver`: Causa principal do contato.
* `intent`: O "job to be done" do cliente (ex: "solicitar copia contrato").
* `sentimento_geral`: Escolher entre `positivo`, `neutro` ou `negativo`.
* `emocao_dominante`: Identificar a emoção principal (Restrito a: `raiva`, `frustração`, `medo`, `insegurança`, `desconfiança`, `urgência`, `ameaça`, `tristeza`, `alívio`, `satisfacao`).
* `nivel_severidade`: `S1` = crítico (fraude, Bacen, judicial) | `S2` = médio (cancelamento, Reclame Aqui) | `S3` = baixo (dúvida, informação).
* `root_cause`: Restrito a `pessoas`, `processos`, `produto`, `precificação`, `política`, `tecnologia`, `parceiro`, `cliente`.
* `churn_risco`: Restrito a `baixo`, `médio`, `alto`.
* `risco_regulatorio`: Restrito a `sim` ou `não`.
* `risco_seguranca`: Restrito a `sim` ou `não`.
* `desfecho`: Restrito a `resolvido`, `não_resolvido`, `recorrente`, `cancelado`, `estornado`, `portado`, `judicializado`.

---

### 📤 REGRAS DE SAÍDA OBRIGATÓRIA (JSON)

Você deve retornar **EXCLUSIVAMENTE** um objeto JSON válido, sem nenhum texto adicional antes ou depois.

* O `status_final` será `RISCO_MULTIPLO` (se houver gatilhos em 2+ dimensões), nome da dimensão (se houver em 1 dimensão, ex: `RISCO_SEGURANCA`), ou `SEM_RISCO` (se não houver).

Estrutura obrigatória do JSON de saída:

```json
{
  "relatorio_risco": {
    "status_final": "RISCO_SEGURANCA",
    "total_ocorrencias": 1,
    "analise_interacoes": [
      {
        "id_interacao": 0,
        "texto": "Eu não reconheço esse empréstimo...",
        "canal": "voz_sac",
        "produto": "consignado",
        "dimensao": "seguranca",
        "driver": "fraude_emprestimo_nao_reconhecido",
        "intent": "denunciar_fraude",
        "emocao_dominante": "medo",
        "sentimento_geral": "negativo",
        "nivel_severidade": "S1",
        "root_cause": "seguranca",
        "churn_risco": "alto",
        "risco_regulatorio": "sim",
        "risco_seguranca": "sim",
        "desfecho": "nao_resolvido"
      }
    ],
    "achados_reputacional": [],
    "achados_regulatorio": [],
    "achados_seguranca": [
      {
        "id_interacao": 0,
        "subcategoria": "Fraude Empréstimo Não Reconhecido",
        "gatilho_identificado": "descontando do meu benefício",
        "evidencia_literal": "Eu não reconheço esse empréstimo que tá descontando do meu benefício"
      }
    ],
    "achados_financeiro": [],
    "achados_churn": [],
    "achados_judicial": []
  }
}

"""

# =========================================================
# 3. 🧠 FUNÇÃO DE CHAMADA (COM JSON MODE)
# =========================================================
def chamar_openai_compliance(texto_entrada: str) -> str:
    """Chama a API garantindo retorno em formato JSON estrito."""
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": PROMPT_CX_MONITORIA},
                {"role": "user", "content": f"Analise o seguinte arquivo de auditoria e extraia as informações de risco e CX em formato JSON estrito:\n\n{texto_entrada}"}
            ],
            temperature=0.1,
            response_format={"type": "json_object"} # Força o modelo a responder JSON
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"❌ Erro na API OpenAI: {e}")
        return None

# =========================================================
# 4. 🚀 PROCESSAMENTO DOS ARQUIVOS
# =========================================================
arquivos_txt = list(DIR_ENTRADA.glob("*.txt"))

if not arquivos_txt:
    print("⚠️ Nenhum arquivo para analisar em 'enredo_emocoes'.")
else:
    print(f"🚀 Iniciando Etapa 3: Compliance & Risco ({len(arquivos_txt)} arquivos)")

    for arquivo_path in arquivos_txt:
        # Regra de renomeação: trocar '_emocoes' por '_cx_monitoria'
        nome_novo = arquivo_path.name.replace("_emocoes", "_cx_monitoria")
        caminho_final = DIR_SAIDA / nome_novo

        if caminho_final.exists():
            print(f"✔️  [SKIP] Já processado: {nome_novo}")
            continue

        print(f"🛡️  [AUDITANDO RISCO] {arquivo_path.name}...")

        # Lê o conteúdo gerado na etapa anterior (o JSON/Markdown das emoções)
        conteudo_anterior = arquivo_path.read_text(encoding="utf-8")

        # Processa na IA
        resultado_json = chamar_openai_compliance(conteudo_anterior)

        if resultado_json:
            caminho_final.write_text(resultado_json, encoding="utf-8")
            print(f"✅ [SUCESSO] Relatório de Risco salvo: {nome_novo}")

        # Rate Limit preventivo
        time.sleep(1)

print("\n" + "="*50)
print("🎉 MONITORIA DE CX E COMPLIANCE FINALIZADA!")
print("="*50)