import os
import google.generativeai as genai

# --- COLE SUA API KEY AQUI ---
# (Se não quiser colar aqui, garanta que a variável de ambiente esteja setada)
API_KEY = os.getenv("GOOGLE_API_KEY") 

if not API_KEY:
    print("❌ ERRO: Variável GOOGLE_API_KEY não encontrada.")
    # Se preferir, descomente a linha abaixo e coloque a chave direto para testar:
    # API_KEY = "SUA_CHAVE_AQUI"
else:
    print(f"🔑 Chave encontrada (inicia com): {API_KEY[:5]}...")
    
    try:
        genai.configure(api_key=API_KEY)
        
        print("\n🔎 Consultando modelos disponíveis para sua chave...")
        print("-" * 50)
        
        # Lista os modelos
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"✅ Nome: {m.name}")
                print(f"   Display: {m.display_name}")
                print("-" * 50)
                
    except Exception as e:
        print(f"\n❌ ERRO FATAL AO CONECTAR: {e}")
