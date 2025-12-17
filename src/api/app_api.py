import sys
import os
from fastapi import FastAPI
from pydantic import BaseModel

sys.path.append('/app')
app = FastAPI(title="EklesIA Brain")

# Modelo de Dados
class PedidoConteudo(BaseModel):
    query: str  # Frontend manda o pedido completo aqui (Tema + Formato + Vertente)
    focus: str = "neutro"

# Carga da IA
chat_engine = None
try:
    from src.core.chat_service import EklesiaChat
    chat_engine = EklesiaChat()
    print("✅ Cérebro IA Carregado!")
except:
    print("⚠️ Modo Segurança Ativado")

@app.post("/chat")
def chat_endpoint(req: PedidoConteudo):
    print(f"📩 Processando: {req.query}")

    if chat_engine:
        try:
            # Detecta se é pedido de sermão para forçar o esboço
            instrucao_extra = ""
            if "Sermão" in req.query:
                instrucao_extra = " IMPORTANTE: Ao final, inclua um ESBOÇO ESTRUTURADO para uso no púlpito."

            prompt_final = req.query + instrucao_extra

            if hasattr(chat_engine, 'gerar_conteudo_complexo'):
                res = chat_engine.gerar_conteudo_complexo(tema=prompt_final, personalidade=req.focus)
                return {"response": res.get("texto", str(res)) if isinstance(res, dict) else str(res)}
            else:
                # Fallback para métodos padrão
                metodo = getattr(chat_engine, 'ask', getattr(chat_engine, 'run', chat_engine))
                return {"response": str(metodo(prompt_final))}

        except Exception as e:
            return {"response": f"Erro teológico interno: {str(e)}"}

    return {
        "response": f"🧠 **Modo Segurança:** Recebi seu pedido: '{req.query}'. A IA está reiniciando, mas o sistema web está online."
    }
