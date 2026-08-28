import json
import os
import random
import pygame

# --- CONSTANTES GERAIS ---
LARGURA = 1280
ALTURA = 720
FPS = 60

# Matriz do Tabuleiro
GRID_COLUNAS = 10
GRID_LINHAS = 20
TAMANHO_BLOCO = 30

BOARD_LARGURA = GRID_COLUNAS * TAMANHO_BLOCO  # 300 px
BOARD_ALTURA = GRID_LINHAS * TAMANHO_BLOCO    # 600 px
BOARD_X = (LARGURA - BOARD_LARGURA) // 2      # 490 px
BOARD_Y = (ALTURA - BOARD_ALTURA) // 2        # 60 px

# --- PALETA DE CORES ---
COR_FUNDO = (12, 14, 24)
COR_TABULEIRO_FUNDO = (8, 9, 16)
COR_GRELHA = (24, 28, 44)
COR_PAINEL_FUNDO = (18, 21, 36)
COR_PAINEL_BORDA = (45, 55, 90)
COR_PAINEL_BORDA_GLOW = (80, 110, 200)

COR_TEXTO_PRINCIPAL = (245, 245, 255)
COR_TEXTO_SECUNDARIO = (130, 145, 175)
COR_TEXTO_DESTAQUE = (0, 235, 235)
COR_TEXTO_OURO = (255, 215, 0)

# 7 Peças Oficiais do Tetris (SRS Colors)
PECAS = {
    "I": {
        "forma": [
            [0, 0, 0, 0],
            [1, 1, 1, 1],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ],
        "cor": (0, 230, 230),      # Ciano
    },
    "J": {
        "forma": [
            [1, 0, 0],
            [1, 1, 1],
            [0, 0, 0],
        ],
        "cor": (35, 100, 245),     # Azul
    },
    "L": {
        "forma": [
            [0, 0, 1],
            [1, 1, 1],
            [0, 0, 0],
        ],
        "cor": (255, 140, 0),      # Laranja
    },
    "O": {
        "forma": [
            [1, 1],
            [1, 1],
        ],
        "cor": (255, 215, 0),      # Amarelo
    },
    "S": {
        "forma": [
            [0, 1, 1],
            [1, 1, 0],
            [0, 0, 0],
        ],
        "cor": (40, 210, 100),     # Verde
    },
    "T": {
        "forma": [
            [0, 1, 0],
            [1, 1, 1],
            [0, 0, 0],
        ],
        "cor": (160, 75, 230),     # Roxo
    },
    "Z": {
        "forma": [
            [1, 1, 0],
            [0, 1, 1],
            [0, 0, 0],
        ],
        "cor": (240, 55, 55),      # Vermelho
    },
}

HIGHSCORE_FILE = os.path.join(os.path.dirname(__file__), "highscore.json")


def clarear_cor(cor, fator=1.35):
    """Devolve uma versão mais clara da cor para efeitos de relevo 3D."""
    return (
        min(255, int(cor[0] * fator)),
        min(255, int(cor[1] * fator)),
        min(255, int(cor[2] * fator)),
    )


def escurecer_cor(cor, fator=0.65):
    """Devolve uma versão mais escura da cor para sombras de relevo 3D."""
    return (
        max(0, int(cor[0] * fator)),
        max(0, int(cor[1] * fator)),
        max(0, int(cor[2] * fator)),
    )


def desenhar_bloco(surface, x, y, tamanho, cor, ghost=False, flash=False):
    """Desenha um bloco estilizado de Tetris com relevo 3D ou modo fantasma."""
    rect = pygame.Rect(x, y, tamanho, tamanho)
    if flash:
        pygame.draw.rect(surface, (255, 255, 255), rect)
        pygame.draw.rect(surface, (200, 240, 255), rect, width=2)
        return

    if ghost:
        # Ghost piece: interior semitransparente com borda brilhante
        ghost_surf = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
        cor_rgba = (*cor, 50)
        cor_borda_rgba = (*cor, 180)
        pygame.draw.rect(ghost_surf, cor_rgba, (0, 0, tamanho, tamanho))
        pygame.draw.rect(ghost_surf, cor_borda_rgba, (0, 0, tamanho, tamanho), width=2)
        surface.blit(ghost_surf, (x, y))
    else:
        # Bloco sólido com relevo 3D polido
        cor_clara = clarear_cor(cor, 1.4)
        cor_escura = escurecer_cor(cor, 0.6)

        # Fundo do bloco
        pygame.draw.rect(surface, cor, rect)

        # Relevo superior e esquerdo (Luz)
        borda = max(2, tamanho // 8)
        pygame.draw.polygon(surface, cor_clara, [
            (x, y), (x + tamanho, y),
            (x + tamanho - borda, y + borda),
            (x + borda, y + borda),
            (x + borda, y + tamanho - borda),
            (x, y + tamanho)
        ])

        # Relevo inferior e direito (Sombra)
        pygame.draw.polygon(surface, cor_escura, [
            (x + tamanho, y),
            (x + tamanho, y + tamanho),
            (x, y + tamanho),
            (x + borda, y + tamanho - borda),
            (x + tamanho - borda, y + tamanho - borda),
            (x + tamanho - borda, y + borda)
        ])

        # Centro do bloco
        centro_rect = pygame.Rect(x + borda, y + borda, tamanho - 2 * borda, tamanho - 2 * borda)
        pygame.draw.rect(surface, cor, centro_rect)

        # Contorno externo fino
        pygame.draw.rect(surface, escurecer_cor(cor, 0.4), rect, width=1)


class Peca:
    def __init__(self, tipo, x=None, y=None):
        self.tipo = tipo
        self.forma = [linha[:] for linha in PECAS[tipo]["forma"]]
        self.cor = PECAS[tipo]["cor"]
        self.rotacao = 0

        # Posição de spawn inicial centrada no topo
        if x is None:
            self.x = (GRID_COLUNAS - len(self.forma[0])) // 2
        else:
            self.x = x

        if y is None:
            self.y = 0 if self.tipo != "I" else -1
        else:
            self.y = y

    def mover(self, dx, dy):
        """Move a peça na grelha."""
        self.x += dx
        self.y += dy

    def girar(self, sentido=1):
        """Gira a matriz da peça 90 graus (sentido=1 horário, sentido=-1 anti-horário)."""
        if sentido == 1:
            # Horário: Transposta invertida por linhas
            return [list(linha) for linha in zip(*self.forma[::-1])]
        else:
            # Anti-horário
            return [list(reversed(linha)) for linha in zip(*self.forma)]

    def obter_blocos(self, offset_x=0, offset_y=0, forma_override=None):
        """Devolve a lista de coordenadas (coluna, linha) ocupadas pelos blocos da peça."""
        forma = forma_override if forma_override is not None else self.forma
        blocos = []
        for r_idx, linha in enumerate(forma):
            for c_idx, val in enumerate(linha):
                if val:
                    blocos.append((self.x + offset_x + c_idx, self.y + offset_y + r_idx))
        return blocos

    def desenhar(self, surface, offset_x=BOARD_X, offset_y=BOARD_Y, tamanho=TAMANHO_BLOCO, ghost=False, alpha=255):
        """Desenha a peça no ecrã."""
        for col, lin in self.obter_blocos():
            if lin >= 0:  # Não desenha acima do topo do tabuleiro
                px = offset_x + col * tamanho
                py = offset_y + lin * tamanho
                desenhar_bloco(surface, px, py, tamanho, self.cor, ghost=ghost)


def gerar_peca():
    """Função legada de conveniência que devolve uma nova peça aleatória."""
    tipo = random.choice(list(PECAS.keys()))
    return Peca(tipo)


class Particula:
    """Partícula brilhante gerada na eliminação de linhas ou quedas fortes."""
    def __init__(self, x, y, cor):
        self.x = x
        self.y = y
        self.vx = random.uniform(-4.0, 4.0)
        self.vy = random.uniform(-6.0, 1.0)
        self.cor = cor
        self.vida = 1.0
        self.decadencia = random.uniform(0.02, 0.04)
        self.tamanho = random.randint(3, 6)

    def atualizar(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2  # Gravidade
        self.vida -= self.decadencia
        return self.vida > 0

    def desenhar(self, surface):
        if self.vida > 0:
            alfa_cor = clarear_cor(self.cor, 1.2)
            raio = max(1, int(self.tamanho * self.vida))
            pygame.draw.circle(surface, alfa_cor, (int(self.x), int(self.y)), raio)


class TextoFlutuante:
    """Texto animado que sobe e desaparece para pontuações e combos."""
    def __init__(self, texto, x, y, cor=COR_TEXTO_OURO, duracao=1.0):
        self.texto = texto
        self.x = x
        self.y = y
        self.cor = cor
        self.vida = duracao
        self.max_vida = duracao

    def atualizar(self, dt_segundos):
        self.vida -= dt_segundos
        self.y -= 25 * dt_segundos
        return self.vida > 0

    def desenhar(self, surface, font):
        if self.vida > 0 and font:
            alpha = max(0, min(255, int(255 * (self.vida / self.max_vida))))
            surf = font.render(self.texto, True, self.cor)
            surf.set_alpha(alpha)
            rect = surf.get_rect(center=(int(self.x), int(self.y)))
            surface.blit(surf, rect)


class TetrisGame:
    """Controlador central de estado e regras de Tetris."""
    def __init__(self, sound_engine=None):
        self.sound = sound_engine
        self.recorde = self.carregar_recorde()
        self.reiniciar()

    def carregar_recorde(self):
        """Carrega a maior pontuação guardada localmente."""
        if os.path.exists(HIGHSCORE_FILE):
            try:
                with open(HIGHSCORE_FILE, "r") as f:
                    dados = json.load(f)
                    return dados.get("recorde", 0)
            except Exception:
                return 0
        return 0

    def guardar_recorde(self):
        """Guarda o novo recorde no ficheiro."""
        try:
            with open(HIGHSCORE_FILE, "w") as f:
                json.dump({"recorde": self.recorde}, f)
        except Exception:
            pass

    def reiniciar(self):
        """Reinicia o tabuleiro e todas as variáveis de jogo."""
        self.grid = [[None for _ in range(GRID_COLUNAS)] for _ in range(GRID_LINHAS)]
        self.bag = []
        self.proximas_pecas = [self._retirar_da_bag(), self._retirar_da_bag(), self._retirar_da_bag()]
        self.peca_atual = self._retirar_da_bag()
        self.peca_guardada = None
        self.pode_guardar = True

        self.pontuacao = 0
        self.linhas = 0
        self.nivel = 1
        self.combo = -1

        self.game_over = False
        self.pausado = False
        self.novo_recorde = False

        # Temporizadores e Animações
        self.tempo_acumulado = 0
        self.lock_delay_timer = 0
        self.LOCK_DELAY_MAX = 500  # 0.5 segundos para mover no chão antes de trancar
        self.linhas_a_limpar = []
        self.tempo_animacao_limpeza = 0

        # Efeitos visuais
        self.particulas = []
        self.textos_flutuantes = []
        self.shake_amount = 0

    def _retirar_da_bag(self):
        """Gera peças utilizando o sistema oficial 7-Bag Randomizer."""
        if not self.bag:
            self.bag = list(PECAS.keys())
            random.shuffle(self.bag)
        tipo = self.bag.pop()
        return Peca(tipo)

    def obter_tempo_queda(self):
        """Calcula o intervalo de queda em milissegundos com base no nível."""
        # Aceleração progressiva por nível
        return max(70, 750 - (self.nivel - 1) * 65)

    def posicao_valida(self, peca, offset_x=0, offset_y=0, forma_override=None):
        """Verifica se a peça nas coordenadas pretendidas colide com bordas ou blocos fixos."""
        forma = forma_override if forma_override is not None else peca.forma
        for col, lin in peca.obter_blocos(offset_x, offset_y, forma):
            # Limites horizontais
            if col < 0 or col >= GRID_COLUNAS:
                return False
            # Limite inferior
            if lin >= GRID_LINHAS:
                return False
            # Colisão com blocos já fixados na grelha
            if lin >= 0 and self.grid[lin][col] is not None:
                return False
        return True

    def mover(self, dx, dy):
        """Tenta mover a peça ativa. Devolve True se foi bem sucedido."""
        if self.game_over or self.pausado or self.linhas_a_limpar:
            return False

        if self.posicao_valida(self.peca_atual, offset_x=dx, offset_y=dy):
            self.peca_atual.mover(dx, dy)
            if dx != 0 and self.sound:
                self.sound.play("move")
            return True
        return False

    def rotacionar(self, sentido=1):
        """Rotaciona a peça com sistema de Wall Kicks (SRS básico)."""
        if self.game_over or self.pausado or self.linhas_a_limpar:
            return False

        nova_forma = self.peca_atual.girar(sentido)
        # Lista de offsets para testar se a rotação é válida junto a paredes ou chão
        kicks = [(0, 0), (-1, 0), (1, 0), (0, -1), (-2, 0), (2, 0), (0, -2)]

        for ox, oy in kicks:
            if self.posicao_valida(self.peca_atual, offset_x=ox, offset_y=oy, forma_override=nova_forma):
                self.peca_atual.forma = nova_forma
                self.peca_atual.mover(ox, oy)
                self.peca_atual.rotacao = (self.peca_atual.rotacao + sentido) % 4
                if self.sound:
                    self.sound.play("rotate")
                # Reinicia temporizador de lock delay ao rotacionar no chão
                if not self.posicao_valida(self.peca_atual, offset_y=1):
                    self.lock_delay_timer = 0
                return True
        return False

    def descer_suave(self):
        """Descida suave acionada pelo jogador (Down Arrow), pontua 1 ponto."""
        if self.mover(0, 1):
            self.pontuacao += 1
            if self.pontuacao > self.recorde:
                self.recorde = self.pontuacao
                self.novo_recorde = True
            return True
        return False

    def queda_instantanea(self):
        """Queda instantânea (Hard Drop - Barra de Espaço)."""
        if self.game_over or self.pausado or self.linhas_a_limpar:
            return

        linhas_descidas = 0
        while self.posicao_valida(self.peca_atual, offset_y=1):
            self.peca_atual.mover(0, 1)
            linhas_descidas += 1

        self.pontuacao += linhas_descidas * 2
        if self.pontuacao > self.recorde:
            self.recorde = self.pontuacao
            self.novo_recorde = True

        self.shake_amount = 6
        if self.sound:
            self.sound.play("hard_drop")

        # Fixa a peça imediatamente
        self.fixar_peca()

    def guardar_peca(self):
        """Guarda a peça atual no inventário (Hold) ou troca pela já guardada."""
        if self.game_over or self.pausado or not self.pode_guardar or self.linhas_a_limpar:
            return

        if self.sound:
            self.sound.play("hold")

        tipo_atual = self.peca_atual.tipo
        if self.peca_guardada is None:
            self.peca_guardada = tipo_atual
            self.peca_atual = self.proximas_pecas.pop(0)
            self.proximas_pecas.append(self._retirar_da_bag())
        else:
            self.peca_guardada, self.peca_atual = tipo_atual, Peca(self.peca_guardada)

        self.pode_guardar = False

    def obter_ghost_peca(self):
        """Calcula a projeção onde a peça atual irá cair."""
        if not self.peca_atual:
            return None
        ghost = Peca(self.peca_atual.tipo, x=self.peca_atual.x, y=self.peca_atual.y)
        ghost.forma = [linha[:] for linha in self.peca_atual.forma]
        while self.posicao_valida(ghost, offset_y=1):
            ghost.mover(0, 1)
        return ghost

    def fixar_peca(self):
        """Fixa a peça ativa na matriz e verifica game over e eliminação de linhas."""
        for col, lin in self.peca_atual.obter_blocos():
            if lin < 0:
                # Peça bloqueada acima do topo -> Game Over
                self.finalizar_jogo()
                return
            self.grid[lin][col] = self.peca_atual.cor

        # Verificar linhas completas
        linhas_completas = []
        for r_idx, linha in enumerate(self.grid):
            if all(celula is not None for celula in linha):
                linhas_completas.append(r_idx)

        if linhas_completas:
            self.linhas_a_limpar = linhas_completas
            self.tempo_animacao_limpeza = 180  # ms
            # Gerar partículas na área das linhas
            for r in linhas_completas:
                for c in range(GRID_COLUNAS):
                    cor = self.grid[r][c] or (255, 255, 255)
                    px = BOARD_X + c * TAMANHO_BLOCO + TAMANHO_BLOCO // 2
                    py = BOARD_Y + r * TAMANHO_BLOCO + TAMANHO_BLOCO // 2
                    for _ in range(4):
                        self.particulas.append(Particula(px, py, cor))
        else:
            self.combo = -1
            self.proxima_rodada()

    def processar_linhas_eliminadas(self):
        """Remove as linhas completas da matriz e calcula a pontuação oficial."""
        qtd = len(self.linhas_a_limpar)
        if qtd == 0:
            return

        self.combo += 1

        # Pontuação Oficial Tetris Guideline
        pontos_base = {1: 100, 2: 300, 3: 500, 4: 800}
        ganho = pontos_base.get(qtd, qtd * 200) * self.nivel

        # Bónus de Combo
        if self.combo > 0:
            ganho += 50 * self.combo * self.nivel

        self.pontuacao += ganho
        self.linhas += qtd

        # Texto Flutuante
        textos = {1: "SINGLE!", 2: "DOUBLE!", 3: "TRIPLE!", 4: "TETRIS!"}
        msg = f"+{ganho} {textos.get(qtd, '')}"
        if self.combo > 0:
            msg += f" (Combo x{self.combo + 1})"

        tx = BOARD_X + BOARD_LARGURA // 2
        ty = BOARD_Y + (self.linhas_a_limpar[0] * TAMANHO_BLOCO)
        self.textos_flutuantes.append(TextoFlutuante(msg, tx, ty, COR_TEXTO_OURO if qtd == 4 else COR_TEXTO_DESTAQUE))

        # Efeitos de som e shake
        if qtd == 4:
            self.shake_amount = 12
            if self.sound:
                self.sound.play("tetris")
        else:
            self.shake_amount = 4
            if self.sound:
                self.sound.play("line_clear")

        # Verificar subida de nível (a cada 10 linhas)
        novo_nivel = (self.linhas // 10) + 1
        if novo_nivel > self.nivel:
            self.nivel = novo_nivel
            self.textos_flutuantes.append(
                TextoFlutuante(f"NÍVEL {self.nivel}!", BOARD_X + BOARD_LARGURA // 2, BOARD_Y + 100, (50, 255, 150), duracao=1.5)
            )
            if self.sound:
                self.sound.play("level_up")

        # Remover linhas da matriz
        for r in sorted(self.linhas_a_limpar):
            del self.grid[r]
            self.grid.insert(0, [None for _ in range(GRID_COLUNAS)])

        self.linhas_a_limpar = []

        if self.pontuacao > self.recorde:
            self.recorde = self.pontuacao
            self.novo_recorde = True

        self.proxima_rodada()

    def proxima_rodada(self):
        """Passa para a próxima peça e renova a fila."""
        self.peca_atual = self.proximas_pecas.pop(0)
        self.proximas_pecas.append(self._retirar_da_bag())
        self.pode_guardar = True
        self.lock_delay_timer = 0

        # Se a nova peça já não tem espaço para entrar -> Game Over
        if not self.posicao_valida(self.peca_atual):
            self.finalizar_jogo()

    def finalizar_jogo(self):
        """Termina a partida e salva recorde."""
        self.game_over = True
        self.guardar_recorde()
        if self.sound:
            self.sound.stop_bgm()
            self.sound.play("game_over")

    def atualizar(self, dt_ms):
        """Atualização principal por frame."""
        # Atualizar partículas
        self.particulas = [p for p in self.particulas if p.atualizar()]

        # Atualizar textos flutuantes
        dt_seg = dt_ms / 1000.0
        self.textos_flutuantes = [t for t in self.textos_flutuantes if t.atualizar(dt_seg)]

        # Decaimento do tremor de ecrã (Screen Shake)
        if self.shake_amount > 0:
            self.shake_amount = max(0, self.shake_amount - dt_ms * 0.03)

        if self.game_over or self.pausado:
            return

        # Animação de eliminação de linhas
        if self.linhas_a_limpar:
            self.tempo_animacao_limpeza -= dt_ms
            if self.tempo_animacao_limpeza <= 0:
                self.processar_linhas_eliminadas()
            return

        # Gravidade / Queda automática
        self.tempo_acumulado += dt_ms
        tempo_queda = self.obter_tempo_queda()

        if self.tempo_acumulado >= tempo_queda:
            if self.posicao_valida(self.peca_atual, offset_y=1):
                self.peca_atual.mover(0, 1)
                self.tempo_acumulado = 0
                self.lock_delay_timer = 0
            else:
                self.tempo_acumulado = tempo_queda

        # Lock delay quando a peça está a tocar no chão
        if not self.posicao_valida(self.peca_atual, offset_y=1):
            self.lock_delay_timer += dt_ms
            if self.lock_delay_timer >= self.LOCK_DELAY_MAX:
                self.fixar_peca()
        else:
            self.lock_delay_timer = 0


# --- FUNÇÃO DE GUI / DESENHO COMPLETO ---

def desenhar_painel(surface, rect, titulo=None, font_titulo=None, cor_borda=COR_PAINEL_BORDA, cor_fundo=COR_PAINEL_FUNDO):
    """Desenha uma caixa/painel com contorno elegante e fundo escuro."""
    # Fundo
    pygame.draw.rect(surface, cor_fundo, rect, border_radius=10)
    # Borda externa
    pygame.draw.rect(surface, cor_borda, rect, width=2, border_radius=10)

    # Título do painel
    if titulo and font_titulo:
        t_surf = font_titulo.render(titulo, True, COR_TEXTO_SECUNDARIO)
        t_rect = t_surf.get_rect(center=(rect.centerx, rect.top + 22))
        surface.blit(t_surf, t_rect)


def desenhar_miniatura_peca(surface, tipo, center_x, center_y, tamanho=22):
    """Desenha uma pré-visualização centrada da peça (Next ou Hold)."""
    if not tipo or tipo not in PECAS:
        return
    dados = PECAS[tipo]
    forma = dados["forma"]
    cor = dados["cor"]

    # Calcular dimensões da forma
    linhas = len(forma)
    colunas = len(forma[0])
    inicio_x = center_x - (colunas * tamanho) // 2
    inicio_y = center_y - (linhas * tamanho) // 2

    for r_idx, linha in enumerate(forma):
        for c_idx, val in enumerate(linha):
            if val:
                px = inicio_x + c_idx * tamanho
                py = inicio_y + r_idx * tamanho
                desenhar_bloco(surface, px, py, tamanho, cor)


def desenhar_tudo(surface, jogo, fonts, estado="JOGANDO"):
    """Renderiza a interface completa de jogo."""
    # Screen shake offset
    offset_shake_x = 0
    offset_shake_y = 0
    if jogo.shake_amount > 0:
        offset_shake_x = random.uniform(-jogo.shake_amount, jogo.shake_amount)
        offset_shake_y = random.uniform(-jogo.shake_amount, jogo.shake_amount)

    # 1. Fundo do ecrã com gradiente suave
    surface.fill(COR_FUNDO)

    # Efeito sutil de estrelas/grid no fundo
    for y_bg in range(0, ALTURA, 40):
        pygame.draw.line(surface, (18, 22, 36), (0, y_bg), (LARGURA, y_bg), 1)
    for x_bg in range(0, LARGURA, 40):
        pygame.draw.line(surface, (18, 22, 36), (x_bg, 0), (x_bg, ALTURA), 1)

    # Coordenadas ajustadas do tabuleiro
    bx = BOARD_X + int(offset_shake_x)
    by = BOARD_Y + int(offset_shake_y)

    # 2. Painel Central (Tabuleiro de Jogo)
    board_rect = pygame.Rect(bx - 4, by - 4, BOARD_LARGURA + 8, BOARD_ALTURA + 8)
    pygame.draw.rect(surface, COR_PAINEL_BORDA_GLOW, board_rect, width=3, border_radius=6)
    pygame.draw.rect(surface, COR_TABULEIRO_FUNDO, (bx, by, BOARD_LARGURA, BOARD_ALTURA))

    # Grelha interna do tabuleiro
    for c in range(1, GRID_COLUNAS):
        gx = bx + c * TAMANHO_BLOCO
        pygame.draw.line(surface, COR_GRELHA, (gx, by), (gx, by + BOARD_ALTURA))
    for r in range(1, GRID_LINHAS):
        gy = by + r * TAMANHO_BLOCO
        pygame.draw.line(surface, COR_GRELHA, (bx, gy), (bx + BOARD_LARGURA, gy))

    # 3. Blocos Fixos na Grelha
    for r in range(GRID_LINHAS):
        is_flashing = r in jogo.linhas_a_limpar
        for c in range(GRID_COLUNAS):
            cor = jogo.grid[r][c]
            if cor is not None:
                px = bx + c * TAMANHO_BLOCO
                py = by + r * TAMANHO_BLOCO
                desenhar_bloco(surface, px, py, TAMANHO_BLOCO, cor, flash=is_flashing)

    # 4. Peça Ativa e Ghost Piece
    if not jogo.game_over and not jogo.linhas_a_limpar:
        # Ghost Piece
        ghost = jogo.obter_ghost_peca()
        if ghost:
            ghost.desenhar(surface, offset_x=bx, offset_y=by, tamanho=TAMANHO_BLOCO, ghost=True)

        # Peça ativa
        if jogo.peca_atual:
            jogo.peca_atual.desenhar(surface, offset_x=bx, offset_y=by, tamanho=TAMANHO_BLOCO)

    # 5. Partículas
    for p in jogo.particulas:
        p.desenhar(surface)

    # 6. Textos Flutuantes
    for tf in jogo.textos_flutuantes:
        tf.desenhar(surface, fonts.get("medio"))

    # --- PAINEL ESQUERDO (HOLD, SCORE, HIGHSCORE, LEVEL, LINES) ---
    painel_esq_x = bx - 260
    
    # Caixa HOLD
    hold_rect = pygame.Rect(painel_esq_x, by, 220, 150)
    desenhar_painel(surface, hold_rect, "GUARDAR [C]", fonts.get("pequeno"))
    if jogo.peca_guardada:
        desenhar_miniatura_peca(surface, jogo.peca_guardada, hold_rect.centerx, hold_rect.centery + 12)

    # Caixa STATS (Pontuação, Recorde, Nível, Linhas)
    stats_rect = pygame.Rect(painel_esq_x, by + 170, 220, 430)
    desenhar_painel(surface, stats_rect, "ESTATÍSTICAS", fonts.get("pequeno"))

    itens_stats = [
        ("PONTOS", f"{jogo.pontuacao:,}".replace(",", " "), COR_TEXTO_PRINCIPAL),
        ("RECORDE", f"{jogo.recorde:,}".replace(",", " "), COR_TEXTO_OURO),
        ("NÍVEL", str(jogo.nivel), COR_TEXTO_DESTAQUE),
        ("LINHAS", str(jogo.linhas), (50, 240, 150)),
    ]

    y_stat = stats_rect.top + 60
    for label, valor, cor_val in itens_stats:
        lbl_surf = fonts["micro"].render(label, True, COR_TEXTO_SECUNDARIO)
        surface.blit(lbl_surf, (painel_esq_x + 20, y_stat))

        val_surf = fonts["grande"].render(valor, True, cor_val)
        surface.blit(val_surf, (painel_esq_x + 20, y_stat + 20))
        y_stat += 85

    # --- PAINEL DIREITO (PRÓXIMAS PEÇAS & CONTROLOS) ---
    painel_dir_x = bx + BOARD_LARGURA + 40

    # Caixa NEXT (Próximas 3 peças)
    next_rect = pygame.Rect(painel_dir_x, by, 240, 320)
    desenhar_painel(surface, next_rect, "PRÓXIMAS PEÇAS", fonts.get("pequeno"))
    y_next = next_rect.top + 65
    for p in jogo.proximas_pecas[:3]:
        desenhar_miniatura_peca(surface, p.tipo, next_rect.centerx, y_next, tamanho=20)
        y_next += 85

    # Caixa CONTROLOS
    ctrl_rect = pygame.Rect(painel_dir_x, by + 340, 240, 260)
    desenhar_painel(surface, ctrl_rect, "CONTROLOS", fonts.get("pequeno"))

    controles = [
        ("← / →", "Mover Esquerda/Direita"),
        ("↑ / X", "Rodar no Sentido Horário"),
        ("Z", "Rodar Anti-Horário"),
        ("↓", "Descida Suave (+1 pt)"),
        ("ESPAÇO", "Queda Instantânea (+2)"),
        ("C / Shift", "Guardar Peça"),
        ("P / ESC", "Pausar Jogo"),
        ("M", "Alternar Som / Música"),
        ("R", "Reiniciar Partida"),
    ]

    y_ctrl = ctrl_rect.top + 45
    for tecla, desc in controles:
        t_surf = fonts["micro_bold"].render(tecla, True, COR_TEXTO_DESTAQUE)
        d_surf = fonts["micro"].render(desc, True, COR_TEXTO_SECUNDARIO)
        surface.blit(t_surf, (painel_dir_x + 16, y_ctrl))
        surface.blit(d_surf, (painel_dir_x + 85, y_ctrl))
        y_ctrl += 23

    # Indicador de Áudio no topo direito
    audio_txt = "♫ Som: LIGADO [M]" if (jogo.sound and jogo.sound.enabled) else "♫ Som: MUDO [M]"
    audio_cor = (0, 255, 200) if (jogo.sound and jogo.sound.enabled) else (180, 80, 80)
    audio_surf = fonts["micro"].render(audio_txt, True, audio_cor)
    surface.blit(audio_surf, (LARGURA - audio_surf.get_width() - 25, 20))

    # --- OVERLAYS ESPECIAIS (MENU, PAUSA, GAME OVER) ---
    if estado == "MENU":
        desenhar_overlay_menu(surface, fonts)
    elif estado == "PAUSA":
        desenhar_overlay_pausa(surface, fonts)
    elif jogo.game_over:
        desenhar_overlay_gameover(surface, jogo, fonts)


def desenhar_overlay_menu(surface, fonts):
    """Ecrã inicial estilizado antes de iniciar a partida."""
    overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    overlay.fill((10, 12, 20, 220))
    surface.blit(overlay, (0, 0))

    # Título Principal com Brilho
    title_shadow = fonts["titulo"].render("T E T R I S", True, (0, 100, 180))
    title_surf = fonts["titulo"].render("T E T R I S", True, (0, 240, 255))
    
    t_rect = title_surf.get_rect(center=(LARGURA // 2, ALTURA // 2 - 100))
    surface.blit(title_shadow, (t_rect.x + 3, t_rect.y + 3))
    surface.blit(title_surf, t_rect)

    # Subtítulo piscante / instrução
    sub_surf = fonts["medio"].render("Pressiona [ ESPAÇO ] ou [ ENTER ] para Começar", True, COR_TEXTO_PRINCIPAL)
    sub_rect = sub_surf.get_rect(center=(LARGURA // 2, ALTURA // 2 + 30))
    surface.blit(sub_surf, sub_rect)

    hint_surf = fonts["pequeno"].render("Usa as setas do teclado para mover e rotacionar as peças", True, COR_TEXTO_SECUNDARIO)
    hint_rect = hint_surf.get_rect(center=(LARGURA // 2, ALTURA // 2 + 80))
    surface.blit(hint_surf, hint_rect)


def desenhar_overlay_pausa(surface, fonts):
    """Overlay de pausa com efeito de vidro fosco."""
    overlay = pygame.Surface((BOARD_LARGURA, BOARD_ALTURA), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    surface.blit(overlay, (BOARD_X, BOARD_Y))

    p_surf = fonts["grande"].render("JOGO EM PAUSA", True, COR_TEXTO_OURO)
    p_rect = p_surf.get_rect(center=(BOARD_X + BOARD_LARGURA // 2, BOARD_Y + BOARD_ALTURA // 2 - 25))
    surface.blit(p_surf, p_rect)

    c_surf = fonts["pequeno"].render("Pressiona [ P ] para Continuar", True, COR_TEXTO_PRINCIPAL)
    c_rect = c_surf.get_rect(center=(BOARD_X + BOARD_LARGURA // 2, BOARD_Y + BOARD_ALTURA // 2 + 25))
    surface.blit(c_surf, c_rect)


def desenhar_overlay_gameover(surface, jogo, fonts):
    """Overlay dramático de Game Over com estatísticas finais e recorde."""
    overlay = pygame.Surface((BOARD_LARGURA, BOARD_ALTURA), pygame.SRCALPHA)
    overlay.fill((20, 0, 10, 200))
    surface.blit(overlay, (BOARD_X, BOARD_Y))

    # Banner Game Over
    go_surf = fonts["grande"].render("GAME OVER", True, (255, 60, 60))
    go_rect = go_surf.get_rect(center=(BOARD_X + BOARD_LARGURA // 2, BOARD_Y + BOARD_ALTURA // 2 - 80))
    surface.blit(go_surf, go_rect)

    if jogo.novo_recorde:
        rec_surf = fonts["pequeno"].render("★ NOVO RECORDE! ★", True, COR_TEXTO_OURO)
        rec_rect = rec_surf.get_rect(center=(BOARD_X + BOARD_LARGURA // 2, BOARD_Y + BOARD_ALTURA // 2 - 35))
        surface.blit(rec_surf, rec_rect)

    # Pontuação final
    pts_surf = fonts["medio"].render(f"Pontos: {jogo.pontuacao:,}".replace(",", " "), True, COR_TEXTO_PRINCIPAL)
    pts_rect = pts_surf.get_rect(center=(BOARD_X + BOARD_LARGURA // 2, BOARD_Y + BOARD_ALTURA // 2 + 10))
    surface.blit(pts_surf, pts_rect)

    # Linhas eliminadas
    lin_surf = fonts["pequeno"].render(f"Linhas: {jogo.linhas} | Nível: {jogo.nivel}", True, COR_TEXTO_SECUNDARIO)
    lin_rect = lin_surf.get_rect(center=(BOARD_X + BOARD_LARGURA // 2, BOARD_Y + BOARD_ALTURA // 2 + 45))
    surface.blit(lin_surf, lin_rect)

    # Instrução para reiniciar
    rst_surf = fonts["pequeno"].render("Pressiona [ R ] para Recomeçar", True, (0, 240, 240))
    rst_rect = rst_surf.get_rect(center=(BOARD_X + BOARD_LARGURA // 2, BOARD_Y + BOARD_ALTURA // 2 + 100))
    surface.blit(rst_surf, rst_rect)


def main_gui(surface):
    """Função legada mantida para retrocompatibilidade."""
    pygame.draw.rect(surface=surface, color="white", rect=(BOARD_X - 4, BOARD_Y - 4, BOARD_LARGURA + 8, BOARD_ALTURA + 8), width=3)
