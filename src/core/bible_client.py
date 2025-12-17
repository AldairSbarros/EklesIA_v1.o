import json
import os
import requests
import re

class BibleClient:
    def __init__(self, config_path="src/data/bible_versions.json"):
        self.config = self._load_config(config_path)
        self.base_url = self.config.get("api_url", "https://api.scripture.api.bible/v1")
        self.api_key = self.config.get("api_key", "")
        self.headers = {"api-key": self.api_key}
        self.versions = self.config.get("versions", {})

    def _load_config(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            print("⚠️ Aviso: JSON de Bíblias não encontrado. Usando defaults.")
            return {}

    def get_verse(self, reference, lang="pt-BR"):
        """
        Busca um versículo ou capítulo na API.
        Ex: reference="JHN.3.16" (Formato API) ou tenta converter
        """
        bible_id = self.versions.get(lang)
        if not bible_id:
            return f"[Erro: Versão {lang} não configurada]"

        # Limpeza simples para tentar ajustar formato (ex: João 3:16 -> JHN.3.16)
        # Nota: Em produção, usaríamos uma lib como python-scriptures para converter nomes
        clean_ref = self._convert_to_api_id(reference)
        
        url = f"{self.base_url}/bibles/{bible_id}/passages/{clean_ref}?content-type=text"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=5)
            if response.status_code == 200:
                data = response.json()
                texto = data['data']['content'].strip()
                ref_formatada = data['data']['reference']
                return f'"{texto}" ({ref_formatada})'
            else:
                return f"[Texto Bíblico não encontrado na API para {reference}]"
        except Exception as e:
            return f"[Erro de conexão com API Bíblia: {str(e)}]"

    def _convert_to_api_id(self, text_ref):
        """
        Tenta converter 'João 3:16' para 'JHN.3.16'.
        Isso requer um mapa de livros. Aqui um exemplo simplificado.
        """
        # Mapeamento básico (Expanda conforme seu JSON)
        books = {
            "Gênesis": "GEN", "Êxodo": "EXO", "Salmos": "PSA", "Mateus": "MAT", 
            "Marcos": "MRK", "Lucas": "LUK", "João": "JHN", "Romanos": "ROM", "Apocalipse": "REV"
        }
        
        parts = text_ref.replace(":", ".").split(" ")
        if len(parts) >= 2:
            book_name = parts[0]
            chapter_verse = parts[1]
            book_id = books.get(book_name, "GEN") # Fallback
            return f"{book_id}.{chapter_verse}"
        return text_ref

# Teste Rápido
if __name__ == "__main__":
    client = BibleClient()
    print(client.get_verse("JHN.3.16", "pt-BR"))
