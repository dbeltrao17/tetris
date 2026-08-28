# 🕹️ Tetris Arcade (Python / Pygame)

Um jogo de Tetris completo, moderno e com estética arcade neon desenvolvido em Python e Pygame.

---

## 🚀 Como Executar

Podes iniciar o jogo diretamente através do script `run.py` ou com `main.py`:

```bash
./run.py
```
ou com o ambiente virtual:
```bash
./venv/bin/python main.py
```

---

## 🎮 Controlos do Jogo

| Tecla | Ação |
| :--- | :--- |
| **← / →** | Mover a peça para a esquerda / direita (com repetição rápida DAS/ARR) |
| **↑** / **X** / **W** | Rodar no sentido horário |
| **Z** / **Ctrl** | Rodar no sentido anti-horário |
| **↓** | Descida suave (Soft Drop - +1 pt por linha) |
| **ESPAÇO** | Queda instantânea (Hard Drop - +2 pts por linha) |
| **C** / **Shift** | Guardar peça (Hold) |
| **P** / **ESC** | Pausar / Retomar o jogo |
| **R** | Reiniciar a partida |
| **M** | Ligar / Desligar som e música |

---

## ✨ Funcionalidades Implementadas

* **7 Peças Oficiais (SRS)**: Todas as 7 peças clássicas (I, J, L, O, S, T, Z) com cores oficiais.
* **7-Bag Randomizer**: Sistema justo de distribuição de peças que impede secas de peças I.
* **Ghost Piece**: Projeção translúcida mostrando exatamente onde a peça vai aterrar.
* **Wall Kicks**: Rotação fluida mesmo encostado a paredes ou blocos adjacentes.
* **Sistema de Hold**: Guarda uma peça estratégica para usar quando precisares.
* **Pontuação Oficial & Níveis**: Pontuações de Single, Double, Triple, Tetris (4 linhas) e bónus de combos contínuos. A velocidade acelera a cada 10 linhas.
* **Recordes Persistentes**: Salva automaticamente a tua maior pontuação em `highscore.json`.
* **Áudio Procedural Chiptune**: Efeitos sonoros 8-bits e o clássico tema musical *Korobeiniki* gerados proceduralmente em Python (sem dependência de ficheiros externos de áudio).
* **Efeitos Visuais**: Blocos com iluminação 3D, partículas de faíscas ao limpar linhas e tremor de ecrã (*Screen Shake*).
