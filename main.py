import sys
import pygame
import funcion
from sound import SoundEngine


def carregar_fontes():
    """Carrega as fontes do sistema ou utiliza a padrão caso não existam."""
    fontes = {}
    try:
        # Tentar fontes modernas do sistema
        nomes_fonte = ["Ubuntu", "DejaVu Sans", "Segoe UI", "Arial", "Helvetica", None]
        nome_escolhido = None
        for nome in nomes_fonte:
            if nome is None or pygame.font.match_font(nome):
                nome_escolhido = nome
                break

        fontes["titulo"] = pygame.font.SysFont(nome_escolhido, 64, bold=True)
        fontes["grande"] = pygame.font.SysFont(nome_escolhido, 32, bold=True)
        fontes["medio"] = pygame.font.SysFont(nome_escolhido, 22, bold=True)
        fontes["pequeno"] = pygame.font.SysFont(nome_escolhido, 16, bold=False)
        fontes["micro"] = pygame.font.SysFont(nome_escolhido, 13, bold=False)
        fontes["micro_bold"] = pygame.font.SysFont(nome_escolhido, 13, bold=True)
    except Exception:
        # Fallback de segurança para fontes nativas do Pygame
        fontes["titulo"] = pygame.font.Font(None, 64)
        fontes["grande"] = pygame.font.Font(None, 32)
        fontes["medio"] = pygame.font.Font(None, 22)
        fontes["pequeno"] = pygame.font.Font(None, 16)
        fontes["micro"] = pygame.font.Font(None, 13)
        fontes["micro_bold"] = pygame.font.Font(None, 13)

    return fontes


def main():
    # 1. Inicialização do Pygame
    pygame.init()
    pygame.font.init()

    screen = pygame.display.set_mode((funcion.LARGURA, funcion.ALTURA), pygame.DOUBLEBUF)
    pygame.display.set_caption("TETRIS")
    clock = pygame.time.Clock()

    # 2. Inicialização dos Módulos
    sound_engine = SoundEngine()
    fontes = carregar_fontes()
    jogo = funcion.TetrisGame(sound_engine=sound_engine)

    # Estados do Jogo: "MENU", "JOGANDO", "PAUSA"
    estado = "MENU"

    # 3. Controlo de Repetição Rápida de Teclas (DAS - Delayed Auto Shift / ARR - Auto Repeat Rate)
    # Proporciona a movimentação fluida e precisa de Tetris competitivo
    DAS_DELAY = 140   # ms antes de começar a repetir movimento
    ARR_RATE = 35     # ms de intervalo entre repetições
    SOFT_DROP_RATE = 40  # ms entre descidas suaves ao segurar DOWN

    tecla_pressionada = None  # pygame.K_LEFT ou pygame.K_RIGHT
    tempo_pressionada = 0
    tempo_ultimo_movimento = 0

    segurando_baixo = False
    tempo_ultimo_drop = 0

    running = True

    while running:
        dt = clock.tick(funcion.FPS)  # Tempo decorrido em milissegundos
        tempo_atual = pygame.time.get_ticks()

        # --- PROCESSAMENTO DE EVENTOS ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            if event.type == pygame.KEYDOWN:
                # Teclas Globais
                if event.key == pygame.K_m:
                    sound_engine.toggle_mute()

                # --- ESTADO: MENU ---
                if estado == "MENU":
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                        estado = "JOGANDO"
                        jogo.reiniciar()
                        sound_engine.start_bgm()
                    elif event.key == pygame.K_ESCAPE:
                        running = False

                # --- ESTADO: PAUSA ---
                elif estado == "PAUSA":
                    if event.key in (pygame.K_p, pygame.K_ESCAPE):
                        estado = "JOGANDO"
                        sound_engine.start_bgm()
                    elif event.key == pygame.K_r:
                        jogo.reiniciar()
                        estado = "JOGANDO"
                        sound_engine.start_bgm()

                # --- ESTADO: JOGANDO / GAME OVER ---
                elif estado == "JOGANDO":
                    if jogo.game_over:
                        if event.key in (pygame.K_r, pygame.K_SPACE, pygame.K_RETURN):
                            jogo.reiniciar()
                            sound_engine.start_bgm()
                        elif event.key == pygame.K_ESCAPE:
                            estado = "MENU"
                    else:
                        # Pausa
                        if event.key in (pygame.K_p, pygame.K_ESCAPE):
                            estado = "PAUSA"
                            sound_engine.stop_bgm()

                        # Movimento Esquerda
                        elif event.key == pygame.K_LEFT:
                            jogo.mover(-1, 0)
                            tecla_pressionada = pygame.K_LEFT
                            tempo_pressionada = tempo_atual
                            tempo_ultimo_movimento = tempo_atual

                        # Movimento Direita
                        elif event.key == pygame.K_RIGHT:
                            jogo.mover(1, 0)
                            tecla_pressionada = pygame.K_RIGHT
                            tempo_pressionada = tempo_atual
                            tempo_ultimo_movimento = tempo_atual

                        # Rotação Horária (UP, X ou W)
                        elif event.key in (pygame.K_UP, pygame.K_x, pygame.K_w):
                            jogo.rotacionar(sentido=1)

                        # Rotação Anti-Horária (Z ou Ctrl)
                        elif event.key in (pygame.K_z, pygame.K_LCTRL, pygame.K_RCTRL):
                            jogo.rotacionar(sentido=-1)

                        # Descida Suave (DOWN)
                        elif event.key == pygame.K_DOWN:
                            jogo.descer_suave()
                            segurando_baixo = True
                            tempo_ultimo_drop = tempo_atual

                        # Queda Instantânea (Hard Drop - ESPAÇO)
                        elif event.key == pygame.K_SPACE:
                            jogo.queda_instantanea()

                        # Guardar Peça (HOLD - C ou SHIFT)
                        elif event.key in (pygame.K_c, pygame.K_LSHIFT, pygame.K_RSHIFT):
                            jogo.guardar_peca()

                        # Reinício Rápido (R)
                        elif event.key == pygame.K_r:
                            jogo.reiniciar()
                            sound_engine.start_bgm()

            elif event.type == pygame.KEYUP:
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    if tecla_pressionada == event.key:
                        tecla_pressionada = None
                elif event.key == pygame.K_DOWN:
                    segurando_baixo = False

        # --- REPETIÇÃO CONTÍNUA DE TECLAS (DAS / ARR) ---
        if estado == "JOGANDO" and not jogo.game_over and not jogo.pausado:
            # Movimento Lateral Contínuo
            if tecla_pressionada:
                tempo_decorrido = tempo_atual - tempo_pressionada
                if tempo_decorrido >= DAS_DELAY:
                    if tempo_atual - tempo_ultimo_movimento >= ARR_RATE:
                        dx = -1 if tecla_pressionada == pygame.K_LEFT else 1
                        jogo.mover(dx, 0)
                        tempo_ultimo_movimento = tempo_atual

            # Descida Suave Contínua
            if segurando_baixo:
                if tempo_atual - tempo_ultimo_drop >= SOFT_DROP_RATE:
                    jogo.descer_suave()
                    tempo_ultimo_drop = tempo_atual

        # --- ATUALIZAÇÃO DA LÓGICA DO JOGO ---
        if estado == "JOGANDO":
            jogo.atualizar(dt)

        # --- RENDERIZAÇÃO ---
        funcion.desenhar_tudo(screen, jogo, fontes, estado=estado)
        pygame.display.flip()

    # Encerramento limpo
    sound_engine.stop_bgm()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
