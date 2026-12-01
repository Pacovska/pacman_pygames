import json

from constantes import ARQUIVO_FASES


def carregar_fases():
    with open(ARQUIVO_FASES, "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    fases = []
    for numero in sorted(dados, key=int):
        fase = dados[numero]
        fases.append({
            "labirinto": fase["LABIRINTO"],
            "posicao_pacman": tuple(fase.get("POSICAO_PACMAN", (1, 1))),
            "posicao_fantasmas": [tuple(p) for p in fase["POSICAO_FANTASMAS"]],
        })
    return fases
