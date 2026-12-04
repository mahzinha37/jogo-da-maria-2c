import pygame
import math
import array

# Inicialização
pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=1)

LARGURA, ALTURA = 800, 600
TELA = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Desafio Python - Fazenda Retrô (Estilo Stardew Valley)")
RELOGIO = pygame.time.Clock()
FONTE = pygame.font.SysFont("Courier", 19, bold=True)
FONTE_GRANDE = pygame.font.SysFont("Courier", 28, bold=True)

# Paleta de Cores Retrô
RELVA = (106, 190, 48)
RELVA_ESCURA = (82, 154, 36)
TERRA_ARADA = (143, 86, 59)
TERRA_REGADA = (92, 54, 36)
MADEIRA = (138, 72, 54)
TELHADO = (172, 50, 50)
OURO = (251, 242, 54)
AZUL_AGUA = (99, 155, 255)
VERDE_PLANTA = (55, 148, 110)
TOMATE_COR = (217, 87, 99)
PRETO = (20, 20, 25)
BRANCO = (255, 255, 255)

# Sons Retrô 8-bit gerados por código
def criar_som(freq, duracao):
    sample_rate = 22050
    buf = array.array('h')
    for i in range(int(sample_rate * duracao)):
        val = 10000 if math.sin(2 * math.pi * freq * i / sample_rate) > 0 else -10000
        buf.append(val)
    return pygame.mixer.Sound(buffer=buf)

SOM_ENXADA = criar_som(220, 0.08)
SOM_REGA = criar_som(440, 0.1)
SOM_MOEDA = criar_som(880, 0.14)
SOM_DORMIR = criar_som(330, 0.25)

class Canteiro:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 48, 48)
        self.estado = "VAZIO"  # VAZIO, ARADO, PLANTADO, MADURO
        self.regado = False
        self.dias_crescidos = 0

    def desenhar(self, superficie):
        if self.estado == "VAZIO":
            pygame.draw.rect(superficie, RELVA_ESCURA, self.rect, 2)
        else:
            cor_solo = TERRA_REGADA if self.regado else TERRA_ARADA
            pygame.draw.rect(superficie, cor_solo, self.rect)
            pygame.draw.rect(superficie, PRETO, self.rect, 2)

            if self.estado == "PLANTADO":
                if self.dias_crescidos == 0:
                    # Sementes
                    pygame.draw.rect(superficie, OURO, (self.rect.x + 14, self.rect.y + 14, 6, 6))
                    pygame.draw.rect(superficie, OURO, (self.rect.x + 28, self.rect.y + 26, 6, 6))
                else:
                    # Broto a crescer
                    pygame.draw.rect(superficie, VERDE_PLANTA, (self.rect.x + 18, self.rect.y + 12, 12, 24))
            elif self.estado == "MADURO":
                # Planta pronta a colher com frutos
                pygame.draw.rect(superficie, VERDE_PLANTA, (self.rect.x + 12, self.rect.y + 10, 24, 28))
                pygame.draw.rect(superficie, TOMATE_COR, (self.rect.x + 14, self.rect.y + 14, 8, 8))
                pygame.draw.rect(superficie, TOMATE_COR, (self.rect.x + 26, self.rect.y + 22, 8, 8))

def main():
    jogador = pygame.Rect(200, 250, 32, 36)
    direcao = "BAIXO"
    ferramenta = 1  # 1: Enxada, 2: Sementes, 3: Regador
    
    moedas = 50
    sementes = 5
    colheitas = 0
    energia = 100
    dia = 1
    meta_moedas = 500
    mensagem = "Use [1]Enxada [2]Semente [3]Regador e [ESPAÇO]!"

    # Criar horta 5x4
    horta = []
    for linha in range(4):
        for col in range(5):
            horta.append(Canteiro(340 + col * 54, 200 + linha * 54))

    # Estruturas da Fazenda
    casa = pygame.Rect(60, 90, 160, 130)
    porta_casa = pygame.Rect(120, 180, 40, 40)
    caixa_venda = pygame.Rect(240, 140, 55, 55)
    loja_sementes = pygame.Rect(650, 140, 70, 60)

    while True:
        RELOGIO.tick(60)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return

            if evento.type == pygame.KEYDOWN:
                # Trocar ferramenta
                if evento.key == pygame.K_1:
                    ferramenta = 1
                elif evento.key == pygame.K_2:
                    ferramenta = 2
                elif evento.key == pygame.K_3:
                    ferramenta = 3

                # Reiniciar após vencer
                if evento.key == pygame.K_r and moedas >= meta_moedas:
                    return main()

                # Ação principal (Espaço)
                if evento.key == pygame.K_SPACE and moedas < meta_moedas:
                    # Calcular ponto à frente do jogador
                    alvo = jogador.copy()
                    if direcao == "CIMA": alvo.y -= 25
                    elif direcao == "BAIXO": alvo.y += 25
                    elif direcao == "ESQUERDA": alvo.x -= 25
                    elif direcao == "DIREITA": alvo.x += 25

                    # 1. Dormir na porta de casa (passa o dia)
                    if alvo.colliderect(porta_casa):
                        dia += 1
                        energia = 100
                        SOM_DORMIR.play()
                        for c in horta:
                            if c.estado == "PLANTADO" and c.regado:
                                c.dias_crescidos += 1
                                if c.dias_crescidos >= 2:
                                    c.estado = "MADURO"
                            c.regado = False
                        mensagem = f"Bom dia! Começou o Dia {dia}. Energia restaurada!"

                    # 2. Vender colheitas na caixa
                    elif alvo.colliderect(caixa_venda):
                        if colheitas > 0:
                            ganho = colheitas * 45
                            moedas += ganho
                            colheitas = 0
                            SOM_MOEDA.play()
                            mensagem = f"Vendeu a colheita por +{ganho} moedas!"
                        else:
                            mensagem = "Não tem colheitas na mochila para vender!"

                    # 3. Comprar sementes na banca
                    elif alvo.colliderect(loja_sementes):
                        if moedas >= 15:
                            moedas -= 15
                            sementes += 2
                            SOM_MOEDA.play()
                            mensagem = "Comprou +2 sementes por 15 moedas!"
                        else:
                            mensagem = "Moedas insuficientes (custa 15)!"

                    # 4. Interagir com os canteiros da horta
                    else:
                        for c in horta:
                            if alvo.colliderect(c.rect):
                                # Colher sempre tem prioridade se estiver maduro
                                if c.estado == "MADURO":
                                    c.estado = "ARADO"
                                    c.dias_crescidos = 0
                                    colheitas += 1
                                    SOM_MOEDA.play()
                                    mensagem = "Colheu 1 produto! Venda na caixa ao lado da casa."
                                elif energia < 5:
                                    mensagem = "Sem energia! Vá até à porta de casa dormir."
                                elif ferramenta == 1 and c.estado == "VAZIO":
                                    c.estado = "ARADO"
                                    energia -= 5
                                    SOM_ENXADA.play()
                                    mensagem = "Terra arada! Agora plante sementes [2]."
                                elif ferramenta == 2 and c.estado == "ARADO":
                                    if sementes > 0:
                                        c.estado = "PLANTADO"
                                        sementes -= 1
                                        energia -= 5
                                        SOM_ENXADA.play()
                                        mensagem = "Plantado! Use o regador [3] antes de dormir."
                                    else:
                                        mensagem = "Sem sementes! Compre na banca à direita."
                                elif ferramenta == 3 and c.estado in ("ARADO", "PLANTADO"):
                                    c.regado = True
                                    energia -= 5
                                    SOM_REGA.play()
                                    mensagem = "Solo regado! Durma em casa para crescer."
                                break

        # Movimento do Fazendeiro
        if moedas < meta_moedas:
            teclas = pygame.key.get_pressed()
            dx, dy = 0, 0
            if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
                dx = -4
                direcao = "ESQUERDA"
            elif teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
                dx = 4
                direcao = "DIREITA"
            if teclas[pygame.K_UP] or teclas[pygame.K_w]:
                dy = -4
                direcao = "CIMA"
            elif teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
                dy = 4
                direcao = "BAIXO"

            jogador.x = max(10, min(LARGURA - 42, jogador.x + dx))
            if jogador.colliderect(casa) or jogador.colliderect(caixa_venda) or jogador.colliderect(loja_sementes):
                jogador.x -= dx

            jogador.y = max(65, min(ALTURA - 85, jogador.y + dy))
            if jogador.colliderect(casa) or jogador.colliderect(caixa_venda) or jogador.colliderect(loja_sementes):
                jogador.y -= dy

        # --- DESENHO ---
        TELA.fill(RELVA)

        # Caminho de terra
        pygame.draw.rect(TELA, (210, 180, 140), (125, 220, 30, 100))
        pygame.draw.rect(TELA, (210, 180, 140), (125, 290, 200, 30))

        # Casa do Jogador
        pygame.draw.rect(TELA, MADEIRA, casa)
        pygame.draw.polygon(TELA, TELHADO, [(50, 90), (140, 45), (230, 90)])
        pygame.draw.rect(TELA, (80, 40, 20), porta_casa)
        TELA.blit(FONTE.render("CASA", True, BRANCO), (115, 115))

        # Caixa de Vendas
        pygame.draw.rect(TELA, (180, 120, 60), caixa_venda)
        pygame.draw.rect(TELA, OURO, caixa_venda, 3)
        TELA.blit(FONTE.render("VENDA", True, PRETO), (238, 115))

        # Loja de Sementes
        pygame.draw.rect(TELA, (70, 110, 180), loja_sementes)
        pygame.draw.rect(TELA, BRANCO, (650, 140, 70, 18))
        TELA.blit(FONTE.render("LOJA", True, PRETO), (660, 115))

        # Horta
        for c in horta:
            c.desenhar(TELA)

        # Desenho do Personagem (Pixel Art)
        pygame.draw.rect(TELA, (50, 100, 220), jogador)  # Macacão
        pygame.draw.rect(TELA, (255, 205, 160), (jogador.x + 6, jogador.y + 4, 20, 14))  # Rosto
        pygame.draw.rect(TELA, OURO, (jogador.x + 2, jogador.y, 28, 6))  # Chapéu de palha

        # Barra Superior (HUD)
        pygame.draw.rect(TELA, PRETO, (0, 0, LARGURA, 50))
        hud = FONTE.render(
            f"DIA: {dia} | MOEDAS: {moedas}/{meta_moedas} | ENERGIA: {energia}% | SEMENTES: {sementes} | COLHEITA: {colheitas}",
            True, OURO
        )
        TELA.blit(hud, (15, 15))

        # Barra Inferior (Ferramentas e Mensagens)
        pygame.draw.rect(TELA, PRETO, (0, ALTURA - 70, LARGURA, 70))
        nomes_ferramentas = {1: "[1] ENXADA", 2: "[2] SEMENTES", 3: "[3] REGADOR"}
        txt_ferr = FONTE.render(f"EQUIPADO: {nomes_ferramentas[ferramenta]}   (Use 1, 2, 3 para trocar)", True, AZUL_AGUA)
        txt_msg = FONTE.render(mensagem, True, BRANCO)
        TELA.blit(txt_ferr, (20, ALTURA - 62))
        TELA.blit(txt_msg, (20, ALTURA - 32))

        # Ecrã de Vitória
        if moedas >= meta_moedas:
            pygame.draw.rect(TELA, PRETO, (90, 210, 620, 150))
            pygame.draw.rect(TELA, OURO, (90, 210, 620, 150), 4)
            TELA.blit(FONTE_GRANDE.render(f"FAZENDA PRÓSPERA EM {dia} DIAS!", True, OURO), (165, 240))
            TELA.blit(FONTE.render("Atingiu a meta de 500 moedas! Pressione R para jogar.", True, BRANCO), (120, 300))

        pygame.display.flip()

if __name__ == "__main__":
    main() 