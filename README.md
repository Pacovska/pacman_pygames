# Pac-Man

## Como rodar
```
pip install -r requirements.txt
python src/main.py
```
(funciona de qualquer pasta)

## Controles
- Menu: setas ↑/↓ e ENTER
- Jogo: setas movem, P ou ESC pausam
- Ranking: ENTER ou ESC voltam ao menu

## Regras
- 6 fases (map/fases.json). Ao coletar todos os pellets (incluindo os verdes e o vermelho) avança de fase.
- Pontos e vidas são mantidos entre as fases; os fantasmas ficam mais rápidos a cada fase.
- Pellet verde: fantasmas ficam azuis por 6 s e podem ser comidos (+200).
- Ranking Top 10 salvo em map/ranking.json.

## Adicionar uma fase
Em `map/fases.json`, crie a chave seguinte ("7", "8"...) com `LABIRINTO`, `POSICAO_PACMAN`
e `POSICAO_FANTASMAS` (1 = parede, 0 = livre; o 1º fantasma é aleatório, o 2º perseguidor, e assim por diante).
