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
BARE = {28215, 28216, 28411, 30074}  # corpos nus, que o ARASAAC não marca
CREDIT = """Autor dos pictogramas: Sergio Palao. Origem: ARASAAC (http://www.arasaac.org). Licença: CC (BY-NC-SA).
Proprietário: Governo de Aragão (Espanha).
As imagens foram reduzidas para 300 pixels. As tabelas são de https://github.com/pm-monte/arasaac-edu, com a mesma licença.
"""


def outros(catalogue: list):
    """Função (palavra, pictograma) -> os outros do mesmo sentido: o ARASAAC lhes dá o mesmo código (synsets), e têm com ele uma palavra em
    comum, que é a própria palavra se ele a tem. Os de mais palavras em comum vêm primeiro. Sem os marcados sex ou violence."""
    good = {p["_id"]: p for p in catalogue if not p.get("sex") and not p.get("violence") and p["_id"] not in BARE}
    words = {n: {k["keyword"].lower() for k in p["keywords"] if k.get("keyword")} for n, p in good.items()}
    same = {}
    for n, p in good.items():
        for sense in p.get("synsets") or []:
            same.setdefault(sense, []).append(n)

    def of(word: str, n: int) -> list:
        if n not in good:
            return []
        must = {word.lower()} & words[n] or words[n]
        near = {o for sense in good[n].get("synsets") or [] for o in same[sense] if o != n and words[o] & must}
        return sorted(near, key=lambda o: (-len(words[o] & words[n]), o))
    return of


def empacotar(root: pathlib.Path) -> pathlib.Path:
    tables = {name: (root / "dados" / f"{name}.tsv").read_text(encoding="utf8") for name in TABLES}
    rows = [line.split("\t") for line in tables["palavras"].splitlines()[1:]]
    near = outros(json.loads((root / "dados" / "br.json").read_text(encoding="utf8")))
    for row in rows:
        row.append(",".join(map(str, near(row[0], int(row[3])))) if row[3] != "-" else "")
    tables["palavras"] = "\n".join([tables["palavras"].splitlines()[0] + "\toutros", *("\t".join(row) for row in rows)]) + "\n"
    shown = {row[3] for row in rows if row[3] != "-"} | set(re.findall(r"=([1-9]\d*)", tables["frases"]))
    shown |= {o for row in rows for o in row[6].split(",") if o}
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
