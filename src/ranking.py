import json

from constantes import ARQUIVO_RANKING, TAMANHO_MAXIMO_RANKING


def carregar_ranking():
    try:
        with open(ARQUIVO_RANKING, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

    if not isinstance(dados, list):
        return []

    ranking = [
        e for r in dados
        if isinstance(e, dict) and "nome" in e and isinstance(e.get("pontos"), int)
    ]
    return sorted(ranking, key=lambda e: e["pontos"], reverse=True)[:TAMANHO_MAXIMO_RANKING]


def entra_no_ranking(pontos):
    if pontos <= 0:
        return False

    ranking = carregar_ranking()
    return len(ranking) < TAMANHO_MAXIMO_RANKING or pontos > ranking[-1]["pontos"]


def salvar_ranking(nome, pontos):
    ranking = carregar_ranking()
    ranking.append({"nome": nome, "pontos": pontos})
    ranking.sorted(ranking, key=lambda e: e["pontos"], reverse=True)[:TAMANHO_MAXIMO_RANKING]

    ARQUIVO_RANKING.parent.mkdir(parents=True, exist_ok=True)
    with open(ARQUIVO_RANKING, "w", encoding="utf-8") as arquivo:
        json.dump(ranking, arquivo, ensure_ascii=False, indent=2)
    return ranking


def melhor_pontuacao():
    ranking = carregar_ranking()
    return ranking[0]["pontos"] if ranking else 0
