# eklesia_miner.py
# -*- coding: utf-8 -*-
"""
Minerador de conteúdos bíblicos/open-source para enriquecer o EklesIA.

⚠️ Observação importante:
- Este script foi escrito para ser executado em um ambiente com acesso à Internet.
- Ele NÃO baixa nada aqui no sandbox, mas você pode copiá-lo para seu VPS Debian 12
  (onde já está rodando Docker e Caddy) e executar com Python 3.11+
- Sempre respeite as licenças de cada fonte. Este minerador registra metadados de
  origem e licença em um arquivo manifest.json para auditoria.

Fontes suportadas (inicial):
- Project Gutenberg (KJV, WEB, Douay-Rheims – domínio público)
- Open English Bible (OEB – CC0, via página oficial com links USFM)
- Open Scriptures Hebrew Bible (OSHB – CC BY 4.0; zip do GitHub)
- OpenBible.info Geocoding (CC BY 4.0; JSONL/KML do GitHub)
- eBible.org (WEB – domínio público; parser da página de detalhes)
- Unbound Bible (mirror BibleSuperSearch; filtra conjuntos públicos como ASV/KJV/WEB/YLT)

Estrutura de saída:
  ./data/<provider>/<translation>/<format>/<arquivo>
Metadados:
  ./data/manifest.json (um array de registros por artefato)

Uso:
  python eklesia_miner.py list --provider oeb
  python eklesia_miner.py download --provider gutenberg --id 10 --format txt
  python eklesia_miner.py download --provider oeb --format usfm
  python eklesia_miner.py download --provider oshb
  python eklesia_miner.py download --provider openbible-geo
  python eklesia_miner.py download --provider ebible --id engwebp
  python eklesia_miner.py download --provider unbound --name web.zip

Dicas:
- Para Bible Brain (DBT API) que você já usa, implemente em um módulo separado
  com sua API key (ler de variável de ambiente DBT_API_KEY). Por questões de licença,
  este script não baixa DBT automaticamente.

"""
import argparse
import json
import os
import re
import sys
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    import requests
except Exception:
    requests = None

# ---------- Utilidades ----------

def ensure_requests():
    if requests is None:
        raise RuntimeError("O módulo 'requests' não está disponível neste ambiente. Instale-o com: pip install requests")


def sanitize_filename(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", name)


def write_manifest_record(base_dir: Path, record: Dict):
    manifest = base_dir / "manifest.json"
    base_dir.mkdir(parents=True, exist_ok=True)
    if manifest.exists():
        data = json.loads(manifest.read_text(encoding="utf-8"))
        if isinstance(data, list):
            data.append(record)
        else:
            data = [data, record]
    else:
        data = [record]
    manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def download_file(url: str, dest_path: Path, headers: Optional[Dict] = None, max_retries: int = 3, sleep_sec: int = 2) -> Tuple[bool, Optional[str]]:
    ensure_requests()
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    last_err = None
    for attempt in range(1, max_retries + 1):
        try:
            with requests.get(url, headers=headers, timeout=60, stream=True) as r:
                r.raise_for_status()
                with open(dest_path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=1024 * 64):
                        if chunk:
                            f.write(chunk)
            return True, None
        except Exception as e:
            last_err = str(e)
            time.sleep(sleep_sec)
    return False, last_err


@dataclass
class Artifact:
    provider: str
    translation: str
    license: str
    source_url: str
    format: str
    target_path: str
    notes: Optional[str] = None


# ---------- Providers ----------

class BaseProvider:
    name = "base"
    base_dir = Path("data")

    def list(self) -> List[Dict]:
        raise NotImplementedError

    def download(self, **kwargs) -> List[Artifact]:
        raise NotImplementedError


class GutenbergProvider(BaseProvider):
    """Project Gutenberg – IDs famosos: 10 (KJV), 8294 (WEB), 1581 (Douay-Rheims)."""
    name = "gutenberg"

    MAP = {
        "10": {
            "translation": "KJV",
            "license": "Public Domain (USA)",
            "files": {
                "txt": "https://www.gutenberg.org/ebooks/10.txt.utf-8",
                "html_zip": "https://www.gutenberg.org/cache/epub/10/pg10-h.zip",
            },
            "page": "https://www.gutenberg.org/ebooks/10",
        },
        "8294": {
            "translation": "WEB",
            "license": "Public Domain",
            "files": {
                "txt": "https://www.gutenberg.org/ebooks/8294.txt.utf-8",
                "html_zip": "https://www.gutenberg.org/cache/epub/8294/pg8294-h.zip",
            },
            "page": "https://www.gutenberg.org/ebooks/8294",
        },
        "1581": {
            "translation": "Douay-Rheims",
            "license": "Public Domain (USA)",
            "files": {
                "html_zip": "https://www.gutenberg.org/files/1581/1581-h.zip",
                "html": "https://www.gutenberg.org/files/1581/1581-h/1581-h.htm",
            },
            "page": "https://www.gutenberg.org/ebooks/1581",
        },
    }

    def list(self) -> List[Dict]:
        return [{"id": k, **v} for k, v in self.MAP.items()]

    def download(self, id: str, format: str = "txt") -> List[Artifact]:
        ensure_requests()
        info = self.MAP.get(str(id))
        if not info:
            raise ValueError(f"ID {id} não suportado. Use um dos: {list(self.MAP.keys())}")
        url = info["files"].get(format)
        if not url:
            raise ValueError(f"Formato {format} não disponível para {id}. Opções: {list(info['files'].keys())}")
        translation = info["translation"]
        dest = self.base_dir / self.name / translation / format / sanitize_filename(os.path.basename(url))
        ok, err = download_file(url, dest)
        if not ok:
            raise RuntimeError(f"Falha ao baixar {url}: {err}")
        art = Artifact(
            provider=self.name,
            translation=translation,
            license=info["license"],
            source_url=url,
            format=format,
            target_path=str(dest),
            notes=f"Página: {info['page']}"
        )
        write_manifest_record(self.base_dir, asdict(art))
        return [art]


class OEBProvider(BaseProvider):
    """Open English Bible (OEB) – CC0 (público) com USFM zip.
    Faz parse da página para encontrar links para USFM.
    """
    name = "oeb"
    PAGE = "https://openenglishbible.org/"

    def list(self) -> List[Dict]:
        return [{"note": "Baixa a release atual (NT + Salmos + alguns livros do AT), fonte USFM (zip)."}]

    def download(self, format: str = "usfm") -> List[Artifact]:
        ensure_requests()
        r = requests.get(self.PAGE, timeout=60)
        r.raise_for_status()
        html = r.text
        # Procurar por links para "Source: USFM (zip)"
        # Pegamos o primeiro link para USFM (Commonwealth ou US spelling)
        urls = re.findall(r"href=\"(https?://[^\"]+\.zip)\"[^>]*>\s*USFM\s*\(zip\)", html, flags=re.I)
        if not urls:
            raise RuntimeError("Não foi possível localizar link USFM (zip) na página do OEB.")
        artifacts: List[Artifact] = []
        for url in urls[:2]:  # baixar até 2 variantes (US e Commonwealth)
            dest = self.base_dir / self.name / "OEB" / "usfm_zip" / sanitize_filename(os.path.basename(url))
            ok, err = download_file(url, dest)
            if not ok:
                raise RuntimeError(f"Falha ao baixar {url}: {err}")
            art = Artifact(
                provider=self.name,
                translation="OEB",
                license="CC0 (Public Domain)",
                source_url=url,
                format="usfm_zip",
                target_path=str(dest),
                notes=self.PAGE,
            )
            write_manifest_record(self.base_dir, asdict(art))
            artifacts.append(art)
        return artifacts


class OSHBProvider(BaseProvider):
    """Open Scriptures Hebrew Bible – CC BY 4.0 – baixa o zip do GitHub."""
    name = "oshb"
    ZIP_URL = "https://github.com/openscriptures/morphhb/archive/refs/heads/master.zip"

    def list(self) -> List[Dict]:
        return [{"zip": self.ZIP_URL, "license": "CC BY 4.0 (lemma & morphology); WLC texto PD"}]

    def download(self) -> List[Artifact]:
        dest = self.base_dir / self.name / "OSHB" / "zip" / "morphhb-master.zip"
        ok, err = download_file(self.ZIP_URL, dest)
        if not ok:
            raise RuntimeError(f"Falha ao baixar {self.ZIP_URL}: {err}")
        art = Artifact(
            provider=self.name,
            translation="OSHB",
            license="CC BY 4.0 (lemma/morph); Texto WLC PD",
            source_url=self.ZIP_URL,
            format="zip",
            target_path=str(dest),
            notes="Repo GitHub openscriptures/morphhb"
        )
        write_manifest_record(self.base_dir, asdict(art))
        return [art]


class OpenBibleGeoProvider(BaseProvider):
    """OpenBible.info Geocoding – CC BY 4.0 – baixa JSONL/KML do GitHub."""
    name = "openbible-geo"
    BASE = "https://raw.githubusercontent.com/openbibleinfo/Bible-Geocoding-Data/main"
    FILES = [
        ("data/ancient.jsonl", "ancient.jsonl"),
        ("data/modern.jsonl", "modern.jsonl"),
        ("data/geometry.jsonl", "geometry.jsonl"),
        ("data/image.jsonl", "image.jsonl"),
        ("data/source.jsonl", "source.jsonl"),
        ("all.kml", "all.kml"),
    ]

    def list(self) -> List[Dict]:
        return [{"file": f"{self.BASE}/{src}"} for src, _ in self.FILES]

    def download(self) -> List[Artifact]:
        artifacts: List[Artifact] = []
        for src, fn in self.FILES:
            url = f"{self.BASE}/{src}"
            dest = self.base_dir / self.name / "datasets" / fn
            ok, err = download_file(url, dest)
            if not ok:
                raise RuntimeError(f"Falha ao baixar {url}: {err}")
            art = Artifact(
                provider=self.name,
                translation="N/A",
                license="CC BY 4.0",
                source_url=url,
                format=os.path.splitext(fn)[1].lstrip('.'),
                target_path=str(dest),
                notes="Bible Geocoding dataset (OpenBible.info)",
            )
            write_manifest_record(self.base_dir, asdict(art))
            artifacts.append(art)
        return artifacts


class EBibleProvider(BaseProvider):
    """eBible.org – WEB pública (engwebp). Parser da página de detalhes para capturar links."""
    name = "ebible"
    DETAILS_TMPL = "https://ebible.org/find/details.php?id={id}"

    def list(self) -> List[Dict]:
        return [{"id": "engwebp", "note": "World English Bible – Public Domain"}]

    def download(self, id: str = "engwebp") -> List[Artifact]:
        ensure_requests()
        url = self.DETAILS_TMPL.format(id=id)
        r = requests.get(url, timeout=60)
        r.raise_for_status()
        html = r.text
        # Procurar links que parecem downloads (zip/epub/pdf)
        links = re.findall(r"href=\"(https?://[^\"]+(?:zip|epub|pdf))\"", html, flags=re.I)
        if not links:
            # Alguns links no site podem ser relativos; capturar nomes conhecidos e construir URL base
            # Tentar localizar nomes de arquivos como 'engwebp_usfm.zip'
            names = re.findall(r"(engwebp_[a-z]+\.zip)", html, flags=re.I)
            base_guess = "https://ebible.org/Scripture"  # palpite comum
            links = [f"{base_guess}/{n}" for n in names]
        if not links:
            raise RuntimeError("Não foi possível localizar links de download para o ID fornecido.")
        artifacts: List[Artifact] = []
        for dl in links:
            dest = self.base_dir / self.name / id / "files" / sanitize_filename(os.path.basename(dl))
            ok, err = download_file(dl, dest)
            if not ok:
                # não aborta o conjunto todo; apenas registra
                print(f"[WARN] Falha em {dl}: {err}")
                continue
            art = Artifact(
                provider=self.name,
                translation=id,
                license="Public Domain (WEB) ou licença variável por idioma",
                source_url=dl,
                format=os.path.splitext(dl)[1].lstrip('.'),
                target_path=str(dest),
                notes=url,
            )
            write_manifest_record(self.base_dir, asdict(art))
            artifacts.append(art)
        if not artifacts:
            raise RuntimeError("Nenhum arquivo foi baixado do eBible.")
        return artifacts


class UnboundProvider(BaseProvider):
    """Unbound Bible (mirror BibleSuperSearch) – baixa alguns zips públicos.
    A licença dos textos varia; aqui filtramos conjuntos clássicos em domínio público.
    """
    name = "unbound"
    PAGE = "https://www.biblesupersearch.com/unbound-downloads/"
    ALLOW = {"asv.zip", "kjv_apocrypha.zip", "web.zip", "ylt.zip", "darby.zip", "douay_rheims.zip"}

    def list(self) -> List[Dict]:
        return [{"note": "Baixa ASV/KJV/WEB/YLT/Darby/Douay a partir do mirror em BibleSuperSearch"}]

    def download(self, name: Optional[str] = None) -> List[Artifact]:
        ensure_requests()
        r = requests.get(self.PAGE, timeout=60)
        r.raise_for_status()
        html = r.text
        links = re.findall(r"href=\"(https?://[^\"]+/unbound/[^\"]+\.zip)\"", html)
        artifacts: List[Artifact] = []
        for dl in links:
            fname = os.path.basename(dl)
            if name and fname != name:
                continue
            if fname not in self.ALLOW:
                continue
            dest = self.base_dir / self.name / "public" / "zip" / fname
            ok, err = download_file(dl, dest)
            if not ok:
                print(f"[WARN] Falha em {dl}: {err}")
                continue
            translation = fname.split(".")[0].upper()
            art = Artifact(
                provider=self.name,
                translation=translation,
                license="Provavelmente PD/compartilhado (verificar arquivo README/licença)",
                source_url=dl,
                format="zip",
                target_path=str(dest),
                notes=self.PAGE,
            )
            write_manifest_record(self.base_dir, asdict(art))
            artifacts.append(art)
        if name and not artifacts:
            raise RuntimeError(f"Arquivo solicitado não encontrado: {name}")
        return artifacts


PROVIDERS = {
    GutenbergProvider.name: GutenbergProvider(),
    OEBProvider.name: OEBProvider(),
    OSHBProvider.name: OSHBProvider(),
    OpenBibleGeoProvider.name: OpenBibleGeoProvider(),
    EBibleProvider.name: EBibleProvider(),
    UnboundProvider.name: UnboundProvider(),
}


def main():
    parser = argparse.ArgumentParser(description="Minerador EklesIA – fontes bíblicas open-source")
    sub = parser.add_subparsers(dest="cmd")

    p_list = sub.add_parser("list", help="Listar conteúdo disponível/ajuda do provider")
    p_list.add_argument("--provider", required=True, choices=PROVIDERS.keys())

    p_dl = sub.add_parser("download", help="Baixar conteúdo do provider")
    p_dl.add_argument("--provider", required=True, choices=PROVIDERS.keys())
    # Gutenberg
    p_dl.add_argument("--id", help="ID do item (ex.: Gutenberg: 10|8294|1581; eBible: engwebp)")
    p_dl.add_argument("--format", help="Formato preferido (ex.: txt, html_zip, usfm)")
    # Unbound
    p_dl.add_argument("--name", help="Nome do arquivo (ex.: web.zip)")

    args = parser.parse_args()
    if not args.cmd:
        parser.print_help()
        sys.exit(1)

    prov = PROVIDERS[args.provider]
    try:
        if args.cmd == "list":
            items = prov.list()
            print(json.dumps(items, ensure_ascii=False, indent=2))
        elif args.cmd == "download":
            arts: List[Artifact] = []
            if isinstance(prov, GutenbergProvider):
                if not args.id:
                    raise ValueError("--id é obrigatório para Gutenberg")
                arts = prov.download(id=args.id, format=args.format or "txt")
            elif isinstance(prov, OEBProvider):
                arts = prov.download(format=args.format or "usfm")
            elif isinstance(prov, OSHBProvider):
                arts = prov.download()
            elif isinstance(prov, OpenBibleGeoProvider):
                arts = prov.download()
            elif isinstance(prov, EBibleProvider):
                arts = prov.download(id=args.id or "engwebp")
            elif isinstance(prov, UnboundProvider):
                arts = prov.download(name=args.name)
            else:
                raise RuntimeError("Provider desconhecido")
            print(json.dumps([asdict(a) for a in arts], ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"[ERRO] {e}")
        sys.exit(2)


if __name__ == "__main__":
    main()
