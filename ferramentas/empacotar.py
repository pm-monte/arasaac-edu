# SPDX-License-Identifier: AGPL-3.0-or-later
"""Faz pacote/pictogramas.zip, que o jogo baixa: as tabelas e só as imagens que elas usam, em 300 pixels.

    python ferramentas/empacotar.py      # precisa de Pillow
"""
import datetime
import io
import json
import pathlib
import re
import zipfile

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent.parent
TABLES = ("palavras", "frases", "formas", "objetivos")
SIDE = 300
CREDIT = """Autor dos pictogramas: Sergio Palao. Origem: ARASAAC (http://www.arasaac.org). Licença: CC (BY-NC-SA).
Proprietário: Governo de Aragão (Espanha).
As imagens foram reduzidas para 300 pixels. As tabelas são de https://github.com/pm-monte/arasaac-edu, com a mesma licença.
"""


def empacotar(root: pathlib.Path) -> pathlib.Path:
    tables = {name: (root / "dados" / f"{name}.tsv").read_text(encoding="utf8") for name in TABLES}
    rows = [line.split("\t") for line in tables["palavras"].splitlines()[1:]]
    shown = {row[3] for row in rows if row[3] != "-"} | set(re.findall(r"=([1-9]\d*)", tables["frases"]))
    about = {"versao": datetime.datetime.now().isoformat(timespec="minutes"), "palavras": sum(row[3] != "-" for row in rows), "imagens": len(shown),
             "por_conferir": sum(row[3] != "-" and row[4] == "proposta" for row in rows) + len(tables["frases"].splitlines()) - 1}  # nenhuma frase foi conferida ainda
    out = root / "pacote" / "pictogramas.zip"
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as made:
        made.writestr("versao.json", json.dumps(about))
        made.writestr("CREDITO.txt", CREDIT)
        made.write(root / "LICENSE", "LICENSE")
        for name, text in tables.items():
            made.writestr(f"{name}.tsv", text)
        for number in sorted(shown, key=int):
            small = io.BytesIO()
            whole = Image.open(root / "pictogramas" / f"{number}.png").convert("RGBA").resize((SIDE, SIDE), Image.LANCZOS)
            whole.quantize(64, Image.Quantize.FASTOCTREE).save(small, "PNG", optimize=True)  # poucas cores: um quarto do tamanho
            made.writestr(f"img/{number}.png", small.getvalue())
    print(out, about, f"{out.stat().st_size / 1e6:.1f} MB")
    return out


if __name__ == "__main__":
    empacotar(HERE)
