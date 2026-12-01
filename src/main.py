import pygame

from constantes import (
    ALTURA_MENU, COR_AMARELO, COR_BRANCO, COR_CINZA, COR_PRETO, COR_VERMELHO, FRAMES_DO_JOGO,
    FRAMES_TRANSICAO, LARGURA_MENU, TAMANHO_MAXIMO_NOME,
)
from jogo import Jogo, SemVidasError
from ranking import carregar_ranking, entra_no_ranking, melhor_pontuacao, salvar_ranking

# Estados do jogo
MENU = "MENU"
JOGANDO = "JOGANDO"
PAUSA = "PAUSA"
TRANSICAO_FASE = "TRANSICAO_FASE"
FIM_DE_JOGO = "FIM_DE_JOGO"
DIGITAR_NOME = "DIGITAR_NOME"
RANKING = "RANKING"

OPCOES_MENU = ["Jogar", "Ranking", "Sair"]
TECLAS_DIRECAO = {
    pygame.K_LEFT: "esquerda",
    pygame.K_RIGHT: "direita",
    pygame.K_UP: "cima",
    pygame.K_DOWN: "baixo",
}


class Aplicacao:
    """Controla a janela e em qual tela (estado) o jogador está."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("PACMAN")
        self.tela = None
        self.tamanho_tela = None
        self.relogio = pygame.time.Clock()
        self.fonte = pygame.font.SysFont(None, 32)
        self.fonte_pequena = pygame.font.SysFont(None, 24)
        self.fonte_titulo = pygame.font.SysFont(None, 72)

        self.rodando = True
        self.estado = MENU
        self.opcao_menu = 0
        self.jogo = None
        self.venceu_tudo = False
        self.nome = ""
        self.frames_transicao = 0
        self.ranking = []
        self.definir_tela(LARGURA_MENU, ALTURA_MENU)

    def definir_tela(self, largura, altura):
        if self.tamanho_tela != (largura, altura):
            self.tela = pygame.display.set_mode((largura, altura))
            self.tamanho_tela = (largura, altura)

    # ------------------------------------------------------------ transições

    def ir_para_menu(self):
        self.estado = MENU
        self.definir_tela(LARGURA_MENU, ALTURA_MENU)

    def iniciar_partida(self):
        self.jogo = Jogo(1)
        self.venceu_tudo = False
        self.definir_tela(*self.jogo.tamanho_tela())
        self.estado = JOGANDO

    def ir_para_ranking(self):
        self.ranking = carregar_ranking()
        self.estado = RANKING
        self.definir_tela(LARGURA_MENU, ALTURA_MENU)

    def terminar_partida(self, venceu_tudo):
        self.venceu_tudo = venceu_tudo
        self.estado = FIM_DE_JOGO
        self.definir_tela(LARGURA_MENU, ALTURA_MENU)

    def continuar_apos_fim(self):
        if entra_no_ranking(self.jogo.pontuacao):
            self.nome = ""
            self.estado = DIGITAR_NOME
        else:
            self.ir_para_ranking()

    def avancar_fase(self):
        self.jogo.proxima_fase()
        self.definir_tela(*self.jogo.tamanho_tela())
        self.estado = JOGANDO

    # --------------------------------------------------------------- eventos

    def tratar_evento(self, evento):
        if evento.type == pygame.QUIT:
            self.rodando = False
        elif evento.type == pygame.KEYDOWN:
            if self.estado == MENU:
                self.evento_menu(evento)
            elif self.estado == JOGANDO:
                self.evento_jogando(evento)
            elif self.estado == PAUSA:
                if evento.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.estado = JOGANDO
            elif self.estado == TRANSICAO_FASE:
                if evento.key == pygame.K_RETURN:
                    self.avancar_fase()
            elif self.estado == FIM_DE_JOGO:
                if evento.key == pygame.K_RETURN:
                    self.continuar_apos_fim()
            elif self.estado == DIGITAR_NOME:
                self.evento_digitar_nome(evento)
            elif self.estado == RANKING:
                if evento.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                    self.ir_para_menu()

    def evento_menu(self, evento):
        if evento.key == pygame.K_UP:
            self.opcao_menu = (self.opcao_menu - 1) % len(OPCOES_MENU)
        elif evento.key == pygame.K_DOWN:
            self.opcao_menu = (self.opcao_menu + 1) % len(OPCOES_MENU)
        elif evento.key == pygame.K_RETURN:
            escolha = OPCOES_MENU[self.opcao_menu]
            if escolha == "Jogar":
                self.iniciar_partida()
            elif escolha == "Ranking":
                self.ir_para_ranking()
            else:
                self.rodando = False
        elif evento.key == pygame.K_ESCAPE:
            self.rodando = False

    def evento_jogando(self, evento):
        if evento.key in TECLAS_DIRECAO:
            self.jogo.pacman.mover(TECLAS_DIRECAO[evento.key], self.jogo.labirinto)
        elif evento.key in (pygame.K_p, pygame.K_ESCAPE):
            self.estado = PAUSA

    def evento_digitar_nome(self, evento):
        if evento.key == pygame.K_RETURN:
            nome = self.nome.strip() or "ANONIMO"
            salvar_ranking(nome, self.jogo.pontuacao)
            self.ir_para_ranking()
        elif evento.key == pygame.K_BACKSPACE:
            self.nome = self.nome[:-1]
        elif evento.unicode and evento.unicode.isprintable():
            if len(self.nome) < TAMANHO_MAXIMO_NOME:
                self.nome += evento.unicode

    # ------------------------------------------------------------ atualização

    def atualizar(self):
        if self.estado == TRANSICAO_FASE:
            self.frames_transicao -= 1
            if self.frames_transicao <= 0:
                self.avancar_fase()
        elif self.estado == JOGANDO:
            try:
                self.jogo.atualizar()
            except SemVidasError:
                self.terminar_partida(venceu_tudo=False)
                return
            if self.jogo.venceu():
                if self.jogo.tem_proxima_fase():
                    self.frames_transicao = FRAMES_TRANSICAO
                    self.estado = TRANSICAO_FASE
                    self.definir_tela(LARGURA_MENU, ALTURA_MENU)
                else:
                    self.terminar_partida(venceu_tudo=True)

    # ---------------------------------------------------------------- desenho

    def texto_centralizado(self, texto, y, fonte=None, cor=COR_BRANCO):
        superficie = (fonte or self.fonte).render(texto, True, cor)
        x = (self.tamanho_tela[0] - superficie.get_width()) // 2
        self.tela.blit(superficie, (x, y))

    def desenhar(self):
        self.tela.fill(COR_PRETO)
        if self.estado == MENU:
            self.desenhar_menu()
        elif self.estado in (JOGANDO, PAUSA):
            self.desenhar_partida()
            if self.estado == PAUSA:
                self.texto_centralizado("PAUSADO", self.tamanho_tela[1] // 2 - 20,
                                        self.fonte_titulo, COR_AMARELO)
        elif self.estado == TRANSICAO_FASE:
            self.desenhar_transicao()
        elif self.estado == FIM_DE_JOGO:
            self.desenhar_fim_de_jogo()
        elif self.estado == DIGITAR_NOME:
            self.desenhar_digitar_nome()
        elif self.estado == RANKING:
            self.desenhar_ranking()
        pygame.display.flip()

    def desenhar_menu(self):
        self.texto_centralizado("PACMAN", 80, self.fonte_titulo, COR_AMARELO)
        for indice, opcao in enumerate(OPCOES_MENU):
            selecionada = indice == self.opcao_menu
            texto = f"> {opcao} <" if selecionada else opcao
            cor = COR_AMARELO if selecionada else COR_BRANCO
            self.texto_centralizado(texto, 220 + indice * 50, self.fonte, cor)
        self.texto_centralizado("Use as setas e ENTER", ALTURA_MENU - 50,
                                self.fonte_pequena, COR_CINZA)

    def desenhar_partida(self):
        jogo = self.jogo
        jogo.desenhar_labirinto(self.tela)
        jogo.desenhar_pellets(self.tela)
        jogo.desenha_super_pellets(self.tela)
        jogo.desenha_pellets_vida(self.tela)
        jogo.pacman.desenhar(self.tela, jogo.tamanho_celula)
        for fantasma in jogo.fantasmas:
            fantasma.desenhar(self.tela, jogo.tamanho_celula, jogo.vulneravel)

        y = self.tamanho_tela[1] - 46
        recorde = max(melhor_pontuacao(), jogo.pontuacao)
        linha1 = f"Fase: {jogo.numero_fase}/{jogo.total_fases}   Vidas: {jogo.vidas}"
        linha2 = f"Pontos: {jogo.pontuacao:04d}   Recorde: {recorde}"
        self.tela.blit(self.fonte_pequena.render(linha1, True, COR_BRANCO), (10, y))
        self.tela.blit(self.fonte_pequena.render(linha2, True, COR_BRANCO), (10, y + 22))

    def desenhar_transicao(self):
        self.texto_centralizado(f"Fase {self.jogo.numero_fase} concluída!", 150,
                                self.fonte_titulo, COR_AMARELO)
        self.texto_centralizado(f"Pontos: {self.jogo.pontuacao}", 250)
        self.texto_centralizado(f"Próxima: fase {self.jogo.numero_fase + 1}", 300)
        self.texto_centralizado("ENTER para continuar", 400, self.fonte_pequena, COR_CINZA)

    def desenhar_fim_de_jogo(self):
        if self.venceu_tudo:
            self.texto_centralizado("VOCÊ VENCEU!", 120, self.fonte_titulo, COR_AMARELO)
        else:
            self.texto_centralizado("FIM DE JOGO", 120, self.fonte_titulo, COR_VERMELHO)
        self.texto_centralizado(f"Pontuação final: {self.jogo.pontuacao}", 250)
        self.texto_centralizado(f"Você chegou à fase {self.jogo.numero_fase}", 300)
        self.texto_centralizado("ENTER para continuar", 400, self.fonte_pequena, COR_CINZA)

    def desenhar_digitar_nome(self):
        self.texto_centralizado("NOVO RANKING!", 100, self.fonte_titulo, COR_AMARELO)
        self.texto_centralizado(f"Pontuação: {self.jogo.pontuacao}", 190)
        self.texto_centralizado("Digite seu nome:", 250)
        cursor = "_" if (pygame.time.get_ticks() // 500) % 2 == 0 else " "
        self.texto_centralizado(self.nome + cursor, 300, self.fonte, COR_AMARELO)
        self.texto_centralizado("ENTER para confirmar", 400, self.fonte_pequena, COR_CINZA)

    def desenhar_ranking(self):
        self.texto_centralizado("RANKING", 30, self.fonte_titulo, COR_AMARELO)
        if not self.ranking:
            self.texto_centralizado("Ainda não há pontuações", 200)
        for indice, entrada in enumerate(self.ranking):
            y = 110 + indice * 32
            self.tela.blit(self.fonte.render(f"{indice + 1:>2}.", True, COR_BRANCO), (130, y))
            self.tela.blit(self.fonte.render(entrada["nome"], True, COR_BRANCO), (190, y))
            pontos = self.fonte.render(str(entrada["pontos"]), True, COR_BRANCO)
            self.tela.blit(pontos, (470 - pontos.get_width(), y))
        self.texto_centralizado("ENTER ou ESC para voltar", ALTURA_MENU - 40,
                                self.fonte_pequena, COR_CINZA)

    # ------------------------------------------------------------------ laço

    def executar(self):
        while self.rodando:
            for evento in pygame.event.get():
                self.tratar_evento(evento)
            self.atualizar()
            self.desenhar()
            self.relogio.tick(FRAMES_DO_JOGO)
        pygame.quit()


def main():
    Aplicacao().executar()


if __name__ == "__main__":
    main()
