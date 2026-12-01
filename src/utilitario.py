def eh_parede(labirinto, linha, coluna):
    if 0 <= linha < len(labirinto) and 0 <= coluna < len(labirinto[0]):
        return labirinto[linha][coluna] == 1
    return True
