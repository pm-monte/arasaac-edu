# SPDX-License-Identifier: AGPL-3.0-or-later
"""Junta as palavras de uma disciplina do Separoban, com frases reais e os pictogramas possíveis de cada uma.

    python -I ferramentas/palavras.py <pasta dos pacotes> <projeto de Godot com addons/glosa> <pasta de rascunho> <saída.json>
"""
import collections
import glob
import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
CLASSES = {"NOUN": "substantivo", "PROPN": "substantivo", "VERB": "verbo", "AUX": "verbo", "ADJ": "adjetivo", "ADV": "advérbio"}
# as classes do ARASAAC: 1 nomes próprios, 2 substantivos, 3 verbos, 4 adjetivos e advérbios, 5 sociais, 6 o resto
FITS = {"substantivo": {1, 2, 6}, "verbo": {3}, "adjetivo": {4}, "advérbio": {4, 6}}
SMALL = {"de", "do", "da", "dos", "das", "o", "a", "os", "as", "um", "uma", "em", "no", "na", "e", "para", "com", "por", "ao", "à", "que", "é", "se", "tem", "são"}


def catalogo(entries: list) -> dict:
    """A palavra, ou o seu plural -> [(pictograma, classe)], os de CAA primeiro; sem os marcados sex ou violence."""
    found = collections.defaultdict(list)
    for one in sorted(entries, key=lambda e: not e.get("aac")):
        if one.get("sex") or one.get("violence"):
            continue
        for key in one["keywords"]:
            for form in {(key.get(k) or "").strip().lower() for k in ("keyword", "plural")} - {""}:
                if (one["_id"], key.get("type")) not in found[form]:
                    found[form].append((one["_id"], key.get("type")))
    for form in [f for f in found if f.endswith("s") and " " not in f]:  # "plásticos" só está no plural
        found.setdefault(form[:-1], found[form])
    return dict(found)


def candidatos(basic: str, text: str, kind: str, cat: dict) -> list:
    """Os pictogramas de uma palavra nessa classe: pela forma básica ou, se não há, como está escrita."""
    forms = [basic.lower(), text.lower()]
    if kind == "adjetivo":
        forms += [f[:-1] + "o" for f in forms if f.endswith("a")]  # "limpa" está em "limpo"
    for form in forms:
        good = [i for i, t in cat.get(form, []) if t in FITS[kind]]
        if good:
            return list(dict.fromkeys(good))
    return []


def formas() -> dict:
    """dados/formas.tsv: (palavra escrita, classe lida) -> (palavra, classe); "-" é nunca ter imagem."""
    lines = (HERE / "dados" / "formas.tsv").read_text(encoding="utf8").splitlines()[1:]
    return {(a, b): (c, d) for a, b, c, d in (line.split("\t") for line in lines)}


def acertada(text: str, kind: str, basic: str, cat: dict, forms: dict) -> tuple:
    """(palavra, classe, pictogramas), com os enganos da análise acertados: as exceções de formas.tsv e, para uma palavra que o
    ARASAAC só conhece noutra classe, a dele ("tigre" lido como verbo é substantivo; "molhado", adjetivo)."""
    exact, text, basic = text, text.lower(), basic.lower()
    if (exact, kind) in forms:  # "Terra", o planeta, não é "terra"
        text = exact
    if (text, kind) in forms:
        word, kind = forms[text, kind]
        return (word, kind, candidatos(word, word, kind, cat) if word != "-" else [])
    found = candidatos(basic, text, kind, cat)
    if not found:
        for other in ("adjetivo", "substantivo", "verbo"):
            found = candidatos(text, basic, other, cat)
            if found:
                kind, basic = other, basic if candidatos(basic, basic, other, cat) else text
                break
    if kind == "adjetivo" and basic.endswith("a"):  # "aberta" e "aberto" são uma palavra só na lista
        both = candidatos(basic[:-1] + "o", "", kind, cat)
        if both:
            return basic[:-1] + "o", kind, list(dict.fromkeys(both + found))
    return basic, kind, found


def expressoes(words: list, cat: dict) -> list:
    """[(de, até)] das expressões do catálogo, de 4 a 2 palavras, que começam e acabam em palavra cheia."""
    low, out, i = [w[0].lower() for w in words], [], 0
    while i < len(low):
        for n in (4, 3, 2):
            part = low[i:i + n]
            if len(part) == n and part[0] not in SMALL and part[-1] not in SMALL and " ".join(part) in cat:
                out.append((i, i + n))
                i += n
                break
        else:
            i += 1
    return out


def do_texto(words: list, cat: dict, forms: dict):
    """(palavra, classe, pictogramas) de cada palavra cheia de um texto já separado."""
    held = set()
    for a, b in expressoes(words, cat):
        name = " ".join(w[0].lower() for w in words[a:b])
        held |= set(range(a, b))
        yield name, "expressão", list(dict.fromkeys(i for i, _ in cat[name]))
    for i, (text, tag, basic, _) in enumerate(words):
        if i not in held and tag in CLASSES and re.search(r"[a-zà-ú]{2}", text.lower()):
            yield acertada(text, CLASSES[tag], "energizar" if text.lower() == "energize" else basic, cat, forms)


def main() -> None:
    packs_folder, project, draft, out = sys.argv[1:5]
    cat = catalogo(json.loads((HERE / "dados" / "br.json").read_bytes()))
    packs, forms = {}, formas()
    for path in sorted(glob.glob(packs_folder + "/*.json")):
        pack = json.loads(pathlib.Path(path).read_bytes())
        if "areas" in pack:
            packs[pathlib.Path(path).stem] = pack
    said = []  # (grupo, texto)
    for pack in packs.values():
        said += [(1, pack["instruction"]), (1, pack["title"])]
        said += [(1, area[k]) for area in pack["areas"] for k in ("name", "rule")]
        said += [(2, card[k]) for card in pack["cards"] for k in ("name", "text") if card.get(k)]
        said += [(3, card["why"]) for card in pack["cards"]]
    texts, apart = pathlib.Path(draft, "textos.json"), pathlib.Path(draft, "separados.json")
    texts.write_text(json.dumps(sorted({t for _, t in said}), ensure_ascii=False), encoding="utf8")
    subprocess.run(["godot", "--headless", "--path", project, "--script", str(HERE / "ferramentas" / "separar_palavras.gd"),
                    "--", texts.as_posix(), apart.as_posix()], check=True, capture_output=True)
    words = json.loads(apart.read_text(encoding="utf8"))

    found, lacking = {}, collections.Counter()
    for group, text in said:
        for word, kind, pictures in do_texto(words[text], cat, forms):
            if not pictures:
                lacking[f"{word} ({kind})"] += word != "-"
                continue
            entry = found.setdefault((word, kind), {"palavra": word, "classe": kind, "grupo": group, "usos": 0, "frases": [],
                                                    "candidatos": pictures, "proposta": 0, "porque": ""})
            entry["usos"] += 1
            entry["candidatos"] = list(dict.fromkeys(entry["candidatos"] + pictures))
            if len(entry["frases"]) < 3 and text not in entry["frases"]:
                entry["frases"].append(text)
    goals = []
    for code, pack in packs.items():
        rules = {a["id"]: {w for k in ("name", "rule") for w, _, p in do_texto(words[a[k]], cat, forms) if p} for a in pack["areas"]}
        suspects = collections.Counter(w for card in pack["cards"] for k in ("name", "text") if card.get(k)
                                       for w, c, p in do_texto(words[card[k]], cat, forms)
                                       if p and c in ("substantivo", "adjetivo") and w in rules[card["area"]])
        goals.append({"objetivo": code, "titulo": pack["title"], "instrucao": pack["instruction"],
                      "areas": [a["name"] for a in pack["areas"]], "suspeitas": [w for w, _ in suspects.most_common()]})
    order = sorted(found.values(), key=lambda e: (e["grupo"], -e["usos"], e["palavra"]))
    pathlib.Path(out).parent.mkdir(exist_ok=True)
    pathlib.Path(out).write_text(json.dumps({"palavras": order, "objetivos": goals}, ensure_ascii=False, indent=1), encoding="utf8")
    print(len(order), "palavras", dict(collections.Counter(e["grupo"] for e in order)), len(goals), "objetivos")
    print("sem pictograma:", len(lacking), lacking.most_common(40))


if __name__ == "__main__":
    main()
