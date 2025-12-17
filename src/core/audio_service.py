import edge_tts
import os
import asyncio
import uuid
from typing import Optional

# --- CONFIGURAÇÃO DE DIRETÓRIO ROBUSTA ---
# Pega o diretório atual de trabalho (root do projeto) e adiciona data/audio
OUTPUT_DIR = os.path.join(os.getcwd(), "data", "audio")

# Cria a pasta se não existir (essencial para Docker/Linux)
try:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"📂 Diretório de áudio confirmado: {OUTPUT_DIR}")
except Exception as e:
    print(f"❌ Erro ao criar diretório de áudio: {e}")

# Mapeamento de Vozes (Mantido o seu, que está ótimo)
VOICES_MAP = {
    "masculina_padrao": "pt-BR-AntonioNeural", 
    "feminina_padrao": "pt-BR-FranciscaNeural",  
    "infantil_curiosa": "pt-BR-BrendaNeural", 
    "masculina_locutor": "pt-BR-JulioNeural" 
}

class AudioService:
    def __init__(self):
        self.default_voice = VOICES_MAP["masculina_padrao"]

    async def gerar_audio(self, texto: str, nome_arquivo: str = "", voz: Optional[str] = None) -> str:
        """
        Gera o arquivo de áudio a partir do texto.
        Retorna o caminho completo do arquivo gerado ou string vazia se falhar.
        """
        try:
            # 1. Validação
            if not texto or len(texto.strip()) == 0:
                print("⚠️ Aviso: Texto vazio recebido para áudio.")
                return ""

            # 2. Definição do Nome do Arquivo
            # Se não vier nome, gera um aleatório para não travar
            if not nome_arquivo:
                nome_arquivo = f"{uuid.uuid4()}.mp3"
            
            # Garante extensão .mp3
            if not nome_arquivo.endswith(".mp3"):
                nome_arquivo += ".mp3"

            caminho_final = os.path.join(OUTPUT_DIR, nome_arquivo)

            # 3. Seleção da Voz
            # Tenta pegar a voz pelo nome amigável, se não achar, usa a padrão
            voz_selecionada = VOICES_MAP.get(voz, self.default_voice)
            
            print(f"🎙️ Gerando áudio... Voz: {voz_selecionada} | Arquivo: {nome_arquivo}")

            # 4. Limpeza do Texto (Remove formatação Markdown que o robô leria errado)
            texto_limpo = texto.replace("*", "").replace("#", "").replace("`", "").replace(">", "")
            
            # 5. Geração (Edge TTS)
            communicate = edge_tts.Communicate(texto_limpo, voz_selecionada)
            await communicate.save(caminho_final)

            # 6. Verificação Final
            if os.path.exists(caminho_final):
                print(f"✅ Áudio salvo com sucesso em: {caminho_final}")
                return caminho_final
            else:
                print("❌ Erro: O arquivo não apareceu na pasta após a geração.")
                return ""

        except Exception as e:
            print(f"❌ Erro Crítico ao gerar áudio: {str(e)}")
            return ""
