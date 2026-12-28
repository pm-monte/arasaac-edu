# SPDX-License-Identifier: AGPL-3.0-or-later
"""python ferramentas/testes.py (precisa de Pillow)"""
import importlib.util
import json
import pathlib
import tempfile
import zipfile

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent


def module(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    return made


def entry(number, kind, word, plural="", **more):
    return {"_id": number, "keywords": [{"keyword": word, "plural": plural, "type": kind}], **more}


def test_palavras():
    p = module("palavras")
    cat = p.catalogo([entry(1, 4, "leve"), entry(2, 3, "levar"), entry(3, 2, "pão", "pães"), entry(4, 3, "secar"), entry(5, 4, "seco"),
                      entry(6, 2, "arma", violence=True), entry(7, 3, "levar", aac=True), entry(8, 2, "sala de aula")])
    assert p.candidatos("levar", "Leve", "verbo", cat) == [7, 2], "o verbo, e o de CAA primeiro"
    assert p.candidatos("leve", "leve", "adjetivo", cat) == [1]
    assert "arma" not in cat
    assert p.candidatos("pães", "pães", "substantivo", cat) == [3], "o plural acha o singular"
    cat2 = p.catalogo([entry(1, 2, "plásticos"), entry(2, 4, "limpo")])
    assert p.candidatos("plástico", "plástico", "substantivo", cat2) == [1] and p.candidatos("limpa", "limpa", "adjetivo", cat2) == [2]
    cat3 = p.catalogo([entry(1, 2, "tigre"), entry(2, 4, "molhado"), entry(3, 2, "molhado"), entry(4, 3, "tomar"), entry(5, 2, "tomada")])
    assert p.acertada("tigre", "verbo", "tigre", cat3, {}) == ("tigre", "substantivo", [1])
    assert p.acertada("tigre", "adjetivo", "tigrar", cat3, {}) == ("tigre", "substantivo", [1]), "vale a palavra escrita"
    assert p.acertada("molhado", "verbo", "molhado", cat3, {}) == ("molhado", "adjetivo", [2])
    assert p.acertada("molhada", "verbo", "molhada", cat3, {}) == ("molhado", "adjetivo", [2])
    assert p.acertada("tomada", "verbo", "tomar", cat3, {}) == ("tomar", "verbo", [4])
    earth = p.catalogo([entry(1, 2, "terra"), entry(2, 2, "Terra")])
    assert p.acertada("Terra", "substantivo", "Terra", earth, p.formas())[0] == "Terra" and p.acertada("terra", "substantivo", "terra", earth, p.formas())[0] == "terra"
    assert p.acertada("tomada", "verbo", "tomar", cat3, p.formas()) == ("tomada", "substantivo", [5])
    words = [["A", "DET", "a", False], ["roupa", "NOUN", "roupa", False], ["seca", "VERB", "secar", False], ["na", "ADP", "na", False],
             ["sala", "NOUN", "sala", False], ["de", "ADP", "de", False], ["aula", "NOUN", "aula", False], ["seca", "ADJ", "seco", False]]
    assert list(p.do_texto(words, cat, {("roupa", "substantivo"): ("-", "-")})) == [("sala de aula", "expressão", [8]), ("-", "-", []), ("secar", "verbo", [4]),
                                            ("seco", "adjetivo", [5])]


def test_juntar():
    j = module("juntar")
    line = "palavra\t%s\t%s\t%s\tJosé\t2026-12-%s\n"
    good = j.HEAD + "\n" + line % ("seca", "verbo", "4", "26") + line % ("seca", "adjetivo", "5", "26") + line % ("água", "substantivo", "5", "26")
    good += line % ("água", "substantivo", "-", "27") + line % ("água", "substantivo", "4", "25") + "objetivo\tEF01\t\tlivre\tJosé\t2026-12-26\n"
    words, goals = j.ler(good, {"4", "5"})
    assert len(words) == 3 and words["água", "substantivo"][0] == "-", "a resposta mais nova vale"
    assert goals == {("EF01", ""): ("livre", "José", "2026-12-26")}
    for bad, number in ((line % ("sol", "substantivo", "9", "26"), "linha 8"), ("palavra\tsol\tsubs", "linha 8")):
        try:
            j.ler(good + bad, {"4", "5"})
        except ValueError as error:
            assert number in str(error), error
        else:
            raise AssertionError("aceitou um arquivo ruim")
    with tempfile.TemporaryDirectory() as folder:
        table = pathlib.Path(folder, "t.tsv")
        j.guardar(table, "h", {"a\tx": "a\tx\t1", "b\tx": "b\tx\t1"})
        j.guardar(table, "h", {"b\tx": "b\tx\t2", "c\ty": "c\ty\t3"})
        assert table.read_text(encoding="utf8") == "h\na\tx\t1\nb\tx\t2\nc\ty\t3\n"


def test_propostas():
    j = module("juntar")
    data = {"palavras": [{"palavra": "sol", "classe": "substantivo", "proposta": 4, "porque": ""},
                         {"palavra": "luz", "classe": "substantivo", "proposta": 5, "porque": "Dúvida: mostra lâmpada"},
                         {"palavra": "ter", "classe": "verbo", "proposta": 0, "porque": "Não ajuda"}],
            "objetivos": [{"objetivo": "EF01", "suspeitas": ["som", "luz"]}, {"objetivo": "EF02", "suspeitas": []}]}
    words, goals = j.propostas(data, "2026-12-26")
    assert words == {("sol", "substantivo"): ("4", "proposta", "2026-12-26"), ("luz", "substantivo"): ("5", "proposta", "2026-12-26"),
                     ("ter", "verbo"): ("-", "proposta", "2026-12-26")}, "sem imagem boa: só escrita, e o jogo não procura noutra classe"
    assert goals == {("EF01", ""): ("som,luz", "proposta", "2026-12-26"), ("EF02", ""): ("livre", "proposta", "2026-12-26")}
    with tempfile.TemporaryDirectory() as folder:
        table = pathlib.Path(folder, "t.tsv")
        j.guardar(table, "h", {"sol\tx": "sol\tx\t-\tAna\t2026-12-20"})
        j.guardar(table, "h", {"sol\tx": "sol\tx\t4\tproposta\t2026-12-26", "mar\tx": "mar\tx\t5\tproposta\t2026-12-26"})
        assert "sol\tx\t-\tAna" in table.read_text(encoding="utf8"), "a proposta não passa por cima de quem conferiu"
        j.guardar(table, "h", {"mar\tx": "mar\tx\t-\tAna\t2026-12-27"})
        assert "proposta" not in table.read_text(encoding="utf8"), "quem conferiu vale mais que a proposta"


def test_conferencias():
    """Cada palavra tem uma proposta possível ou o motivo de não ter, e a página leva os mesmos dados."""
    for path in (HERE.parent / "conferencia").glob("*.json"):
        data = json.loads(path.read_text(encoding="utf8"))
        for word in data["palavras"]:
            assert word["proposta"] in word["candidatos"] if word["proposta"] else word["porque"], (path.name, word["palavra"])
        page = path.with_suffix(".html").read_text(encoding="utf8")
        assert json.dumps(data, ensure_ascii=False).replace("</", "<\\/") in page, f"{path.name}: a página é antiga"


def test_frases():
    """Cada frase é a soma dos seus trechos, e cada imagem existe e serve para crianças."""
    root = HERE.parent
    marked = {p["_id"] for p in json.loads((root / "dados/br.json").read_text(encoding="utf8")) if p["sex"] or p["violence"]}
    rows = [line.split("\t") for line in (root / "dados/frases.tsv").read_text(encoding="utf8").splitlines()[1:]]
    assert len({text for text, _ in rows}) == len(rows)
    for text, pieces in rows:
        cut = [piece.rsplit("=", 1) for piece in pieces.split("|")]
        assert " ".join(word for word, _ in cut) == text, text
        for _, number in cut:
            assert number == "0" or (root / f"pictogramas/{number}.png").exists() and int(number) not in marked, (text, number)


def test_empacotar():
    e = module("empacotar")
    with tempfile.TemporaryDirectory() as folder:
        root = pathlib.Path(folder)
        for name in ("dados", "pictogramas"):
            (root / name).mkdir()
        (root / "dados/palavras.tsv").write_text("palavra\tclasse\tdisciplina\tpictograma\tquem\tdata\nsol\tsubstantivo\t\t4\tproposta\tx\n"
                                                 "mar\tsubstantivo\t\t5\tAna\tx\nter\tverbo\t\t-\tproposta\tx\n", encoding="utf8")
        (root / "dados/frases.tsv").write_text("texto\ttrechos\nO sol.\tO=0|sol.=7\n", encoding="utf8")
        for name in ("formas", "objetivos"):
            (root / f"dados/{name}.tsv").write_text("cabeça\n", encoding="utf8")
        (root / "LICENSE").write_text("licença", encoding="utf8")
        (root / "dados/br.json").write_text(json.dumps([
            entry(4, 2, "sol", synsets=["sol-n"]), entry(8, 2, "sol", synsets=["sol-n"]), entry(9, 2, "Sol", synsets=["nota-n"]),
            entry(10, 2, "estrela", synsets=["sol-n"]), entry(11, 2, "sol", synsets=["sol-n"], violence=True), entry(5, 2, "mar")]), encoding="utf8")
        for number in range(4, 12):
            Image.new("RGBA", (500, 500), "red").save(root / f"pictogramas/{number}.png")
        out = e.empacotar(root)
        with zipfile.ZipFile(out) as made:
            names = set(made.namelist())
            assert {n for n in names if n.startswith("img/")} == {"img/4.png", "img/5.png", "img/7.png", "img/8.png"}, "8 é o outro sol; 9 tem outro sentido"
            assert {"versao.json", "palavras.tsv", "frases.tsv", "formas.tsv", "objetivos.tsv", "LICENSE", "CREDITO.txt"} <= names
            assert Image.open(made.open("img/4.png")).size == (300, 300)
            said = json.loads(made.read("versao.json"))
            assert (said["palavras"], said["imagens"], said["por_conferir"]) == (2, 4, 2), said  # sol e a frase
            words = [line.split("\t") for line in made.read("palavras.tsv").decode("utf8").splitlines()]
            assert [row[6] for row in words] == ["outros", "8", "", ""], words


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
