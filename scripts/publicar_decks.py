#!/usr/bin/env python3
"""Gera os decks do aluno (docs/aula-NN/) a partir dos decks do docente.

A fonte de cada aula é docente/aula-NN/index.html, com notas do instrutor,
comentários de bastidor e marcações de rastreio (R:xx). O deck publicado no
GitHub Pages sai sem tudo isso. Rode depois de qualquer edição num deck:

    python3 scripts/publicar_decks.py

Nunca edite docs/aula-NN/index.html à mão: ele é sobrescrito aqui.
"""
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FONTE = RAIZ / "docente"
DESTINO = RAIZ / "docs"

AVISO = (
    "<!-- Arquivo gerado por scripts/publicar_decks.py a partir de "
    "docente/{aula}/index.html. Não edite aqui. -->\n"
)

REMOCOES = [
    # notas do instrutor de cada slide
    re.compile(r"[ \t]*<aside class=\"notes\">.*?</aside>[ \t]*\n?", re.S),
    # painel de notas
    re.compile(r"[ \t]*<div id=\"notes\">.*?</div>\s*</div>[ \t]*\n?", re.S),
    # atalho das notas na ajuda
    re.compile(
        r"[ \t]*<div>\s*<span>Notas do instrutor</span><span><kbd>P</kbd></span>\s*</div>[ \t]*\n?",
        re.S,
    ),
    # comentários HTML (marcações R:xx, LACUNA, slides desativados)
    re.compile(r"[ \t]*<!--.*?-->[ \t]*\n?", re.S),
]


def gerar(origem: pathlib.Path) -> pathlib.Path:
    aula = origem.parent.name
    html = origem.read_text(encoding="utf-8")
    for padrao in REMOCOES:
        html = padrao.sub("", html)
    html = html.replace("../../docs/assets/", "../assets/")
    html = re.sub(r"\n{3,}", "\n\n", html)
    html = html.replace("<html", AVISO.format(aula=aula) + "<html", 1)

    for proibido in ('class="notes"', 'id="notes"', "<!--" + " ", "(R:"):
        resto = html.split(AVISO.format(aula=aula), 1)[1]
        if proibido in resto:
            sys.exit(f"{aula}: sobrou '{proibido}' no deck do aluno")

    destino = DESTINO / aula / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(html, encoding="utf-8")
    return destino


def main() -> None:
    fontes = sorted(FONTE.glob("aula-*/index.html"))
    if not fontes:
        sys.exit("Nenhum deck encontrado em docente/aula-NN/index.html")
    for origem in fontes:
        print("gerado:", gerar(origem).relative_to(RAIZ))


if __name__ == "__main__":
    main()
