# Arquivo: src/api/backend_extras.py

from fastapi import HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

# Assumindo que AudioService foi importado
# from src.core.audio_service import AudioService
# audio_system = AudioService() 

class PedidoAudio(BaseModel):
    texto: str
    id_referencia: str

# Rota /narrar original
def narrar_audio(app_instance, audio_system):
    @app_instance.post("/narrar")
    async def narrar(req: PedidoAudio):
        if not audio_system:
            raise HTTPException(500, "Sistema de áudio indisponível")
        
        # Esta parte precisa ser async/await ou usar run_in_executor
        # path = await audio_system.gerar_audio(req.texto, f"audio_{req.id_referencia}.mp3")
        # return FileResponse(path)
        
        # Retorno de exemplo enquanto o serviço está desativado
        raise HTTPException(501, "Função /narrar está em manutenção.")