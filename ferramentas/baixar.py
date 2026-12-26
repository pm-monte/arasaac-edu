# SPDX-License-Identifier: AGPL-3.0-or-later
"""Baixa do ARASAAC o catálogo em português do Brasil e os pictogramas que faltam aqui, devagar, um de cada vez.

    python -I ferramentas/baixar.py            # continua de onde parou
"""
import http.client
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent.parent
PAUSE = 0.1  # segundos entre dois pedidos, para não pesar no site deles
AGENT = {"User-Agent": "arasaac-edu/1.0"}


def is_png(data: bytes) -> bool:
    return data.startswith(b"\x89PNG\r\n\x1a\n") and data.endswith(b"IEND\xaeB`\x82")


def get(host: str, paths):
    """Os corpos de vários endereços de um servidor, por uma só ligação; None para o que não existe."""
    link = http.client.HTTPSConnection(host, timeout=120)
    for path in paths:
        for tries in range(6):
            try:
                link.request("GET", path, headers=AGENT)
                answer = link.getresponse()
                body = answer.read()
                if answer.status in (200, 404):
                    yield path, body if answer.status == 200 else None
                    break
                print(path, answer.status, flush=True)
            except (OSError, http.client.HTTPException) as error:
                print(path, error, flush=True)
            link.close()
            time.sleep(2 ** tries)
        else:
            sys.exit(f"parou em {path}: o site não responde; rode de novo mais tarde")
        time.sleep(PAUSE)


def main() -> None:
    assert is_png(b"\x89PNG\r\n\x1a\n" + b"IEND\xaeB`\x82") and not is_png(b"\x89PNG\r\n\x1a\nmetade")
    catalogue = HERE / "dados" / "br.json"
    if not catalogue.exists():
        _, body = next(get("api.arasaac.org", ["/v1/pictograms/all/br"]))
        json.loads(body)
        catalogue.write_bytes(body)
    ids = [one["_id"] for one in json.loads(catalogue.read_bytes())]
    folder = HERE / "pictogramas"
    folder.mkdir(exist_ok=True)
    have = {int(p.stem) for p in folder.glob("*.png")}
    wanted = [f"/pictograms/{i}/{i}_500.png" for i in ids if i not in have]
    print(len(ids), "no catálogo;", len(wanted), "por baixar", flush=True)
    missing = []
    for n, (path, body) in enumerate(get("static.arasaac.org", wanted), 1):
        name = path.split("/")[2]
        if body is None or not is_png(body):
            missing.append(name)
        else:
            (folder / f"{name}.png").write_bytes(body)
        if n % 500 == 0:
            print(n, "de", len(wanted), flush=True)
    print("pronto;", len(missing), "sem imagem:", " ".join(missing), flush=True)


if __name__ == "__main__":
    main()
