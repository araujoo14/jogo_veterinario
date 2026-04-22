import sys
import random
import pygame

from settings import (
    TITLE, WINDOW_WIDTH, WINDOW_HEIGHT, SCREEN_WIDTH, SCREEN_HEIGHT,
    FPS, WHITE, BLACK, GOLD, RED, SOFT_OVERLAY
)
from entities.player import Player
from entities.animal import Animal
from entities.item import Item
from ui.dialogue_box import DialogueBox
from ui.pixel_text import draw_pixel_text
from world.map_data import draw_world, get_collision_rects


class Game:
    def __init__(self):
        self.window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        self.title_font = pygame.font.SysFont("georgia", 30, bold=True)
        self.big_font = pygame.font.SysFont("georgia", 20, bold=True)
        self.small_font = pygame.font.SysFont("arial", 12, bold=True)
        self.story_font = pygame.font.SysFont("georgia", 18, bold=False)
        self.end_main_font = pygame.font.SysFont("georgia", 22, bold=True)
        self.end_extra_font = pygame.font.SysFont("trebuchetms", 18, bold=True)

        self.dialogue_box = DialogueBox()
        self.collisions = get_collision_rects()

        self.reset_world()

        self.state = "title"
        self.final_fade = 0
        self.ending_timer = 0

        self.story_pages = [
            "Existe uma antiga fazenda escondida entre campos tranquilos, onde a luz do fim da tarde toca cada folha como se o mundo inteiro respirasse mais devagar. Era um lugar simples, bonito e silencioso... mas, naquele dia, havia algo diferente no ar.",
            "O vento passou macio entre as árvores. O lago brilhou em silêncio. O celeiro pareceu guardar um segredo. E a própria fazenda parecia esperar por alguém especial, como se soubesse que só uma pessoa com ternura suficiente conseguiria mudar o destino daquele lugar.",
            "Perto do celeiro, um pequeno animal havia se ferido. Sozinho, assustado e frágil, ele precisava de mais do que ajuda. Precisava de calma. Precisava de carinho. Precisava de alguém capaz de tocar a dor sem machucar ainda mais.",
            "Mas esta não seria apenas uma tarefa qualquer. Seria uma pequena jornada de cuidado, coragem e amor. Para salvá-lo, seria preciso explorar a fazenda, reunir os itens certos e provar que as mãos de uma verdadeira médica veterinária também podem ser heroicas.",
            "E talvez, quando tudo terminasse, ficasse claro que algumas pessoas não nasceram apenas para curar feridas... nasceram para trazer paz, beleza e luz para tudo aquilo que tocam.",
            "Sua missão começa agora."
        ]
        self.story_page_index = 0
        self.story_visible_chars = 0
        self.story_char_timer = 0
        self.story_finished_page = False
        self.story_type_speed = 43
        self.story_fade_alpha = 255
        self.story_phase = "idle"  # fade_in, typing, fade_out

        self.objective_banner = ""
        self.objective_timer = 0
        self.interaction_prompt = ""

        self.discovery_pages = [
            "Você encontrou o pequeno paciente.",
            "Ele está frágil, assustado e precisa sentir que está seguro.",
            "Encontre o que for necessário e volte para cuidar dele com carinho."
        ]

        self.task_pages = [
            "Objetivos da missão:",
            "- Pegue a bandagem na caixa de suprimentos.",
            "- Busque a erva calmante perto da água.",
            "- Consiga água limpa no poço.",
            "Depois disso, volte ao paciente."
        ]

        self.final_pages = [
            "Nem toda missão heroica acontece em grandes batalhas.",
            "Às vezes, ela acontece em silêncio, com mãos gentis e um coração disposto a cuidar.",
            "Hoje, você provou exatamente quem você é.",
            "Uma verdadeira médica veterinária."
        ]

        self.particles = []

        # sistema novo de cuidado
        self.care_step = 0
        self.care_hint = ""

    def reset_world(self):
        self.player = Player(70, 190)
        self.animal = Animal(250, 185)

        self.items = {
            "bandagem": Item("bandagem", 200, 160, (232, 232, 222), "Bandagem"),
            "erva": Item("erva", 430, 100, (82, 171, 87), "Erva calmante"),
            "agua": Item("agua", 505, 180, (80, 155, 220), "Água limpa"),
        }

        self.inventory = set()

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000
            self.handle_events()
            self.update(dt)
            self.draw()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if self.state == "title":
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.start_story()

                elif self.state == "story":
                    if event.key == pygame.K_RETURN and self.story_phase == "typing":
                        if not self.story_finished_page:
                            self.story_visible_chars = len(self.story_pages[self.story_page_index])
                            self.story_finished_page = True
                        else:
                            self.next_story_page()

                elif self.state in ("intro_dialogue", "tasks_dialogue", "final_dialogue"):
                    if event.key == pygame.K_RETURN:
                        advanced = self.dialogue_box.next_page()
                        if not advanced:
                            self.advance_state()

                elif self.state == "explore":
                    if event.key == pygame.K_e:
                        self.try_interaction()

                elif self.state == "care":
                    if event.key == pygame.K_1:
                        self.do_care_action(1)
                    elif event.key == pygame.K_2:
                        self.do_care_action(2)
                    elif event.key == pygame.K_3:
                        self.do_care_action(3)
                    elif event.key == pygame.K_4:
                        self.do_care_action(4)
                    elif event.key == pygame.K_ESCAPE:
                        self.state = "explore"
                        self.care_hint = ""
                        self.show_objective("Continue cuidando do paciente", 2.0)

                elif self.state == "fail":
                    if event.key == pygame.K_r:
                        self.restart_after_fail()

    def start_story(self):
        self.state = "story"
        self.story_phase = "fade_in"
        self.story_page_index = 0
        self.story_visible_chars = 0
        self.story_char_timer = 0
        self.story_finished_page = False
        self.story_fade_alpha = 255

    def next_story_page(self):
        if self.story_page_index < len(self.story_pages) - 1:
            self.story_page_index += 1
            self.story_visible_chars = 0
            self.story_char_timer = 0
            self.story_finished_page = False
        else:
            self.story_phase = "fade_out"

    def update_story(self, dt):
        if self.story_phase == "fade_in":
            self.story_fade_alpha -= 220 * dt
            if self.story_fade_alpha <= 0:
                self.story_fade_alpha = 0
                self.story_phase = "typing"

        elif self.story_phase == "typing":
            if not self.story_finished_page:
                self.story_char_timer += dt
                chars = int(self.story_char_timer * self.story_type_speed)
                self.story_visible_chars = min(chars, len(self.story_pages[self.story_page_index]))
                if self.story_visible_chars >= len(self.story_pages[self.story_page_index]):
                    self.story_finished_page = True

        elif self.story_phase == "fade_out":
            self.story_fade_alpha += 220 * dt
            if self.story_fade_alpha >= 255:
                self.story_fade_alpha = 255
                self.state = "intro_dialogue"
                self.dialogue_box.set_dialogue(self.discovery_pages, speaker="Narrador")
                self.show_objective("Nova missão iniciada")

    def advance_state(self):
        if self.state == "intro_dialogue":
            self.state = "tasks_dialogue"
            self.dialogue_box.set_dialogue(self.task_pages, speaker="Missão")

        elif self.state == "tasks_dialogue":
            self.state = "explore"
            self.show_objective("Encontre os 3 itens para cuidar do paciente")

        elif self.state == "final_dialogue":
            self.state = "ending"
            self.ending_timer = 0
            self.final_fade = 0

    def show_objective(self, text, duration=3.2):
        self.objective_banner = text
        self.objective_timer = duration

    def get_nearby_interaction(self):
        player_zone = self.player.hitbox.inflate(16, 16)

        if player_zone.colliderect(self.animal.rect):
            if len(self.inventory) < 3:
                return "VER PACIENTE"
            return "INICIAR CUIDADOS"

        for item in self.items.values():
            if not item.collected and player_zone.colliderect(item.rect):
                return f"PEGAR {item.label}"

        sign_rect = pygame.Rect(80, 150, 20, 20)
        if player_zone.colliderect(sign_rect):
            return "LER PLACA"

        return ""

    def try_interaction(self):
        player_zone = self.player.hitbox.inflate(16, 16)

        if player_zone.colliderect(self.animal.rect):
            if len(self.inventory) < 3:
                faltando = []
                if "bandagem" not in self.inventory:
                    faltando.append("bandagem")
                if "erva" not in self.inventory:
                    faltando.append("erva")
                if "agua" not in self.inventory:
                    faltando.append("água")

                self.dialogue_box.set_dialogue(
                    [f"Ainda faltam itens: {', '.join(faltando)}."],
                    speaker="Paciente"
                )
                self.state = "tasks_dialogue"
                return

            self.state = "care"
            self.care_step = 0
            self.care_hint = "1 LIMPAR"
            self.show_objective("Comece limpando o paciente", 2.0)
            return

        for key, item in self.items.items():
            if not item.collected and player_zone.colliderect(item.rect):
                item.collected = True
                self.inventory.add(key)
                self.dialogue_box.set_dialogue(
                    [f"Você conseguiu: {item.label}."],
                    speaker="Item"
                )
                self.state = "tasks_dialogue"
                self.show_objective(f"Item obtido: {item.label}", 2.2)
                return

        sign_rect = pygame.Rect(80, 150, 20, 20)
        if player_zone.colliderect(sign_rect):
            self.dialogue_box.set_dialogue(
                ["Placa da fazenda: 'Cuidar também é uma forma de amar.'"],
                speaker="Placa"
            )
            self.state = "tasks_dialogue"

    def do_care_action(self, action):
        if action == 1 and self.care_step == 0:
            self.animal.cleaned = True
            self.care_step = 1
            self.care_hint = "2 CURATIVO"
            self.show_objective("Agora faça o curativo", 2.0)
            return

        if action == 2 and self.care_step == 1:
            if "bandagem" not in self.inventory:
                self.show_objective("Você ainda não pegou a bandagem", 2.0)
                return
            self.animal.bandaged = True
            self.care_step = 2
            self.care_hint = "3 AGUA"
            self.show_objective("Agora dê água ao paciente", 2.0)
            return

        if action == 3 and self.care_step == 2:
            if "agua" not in self.inventory:
                self.show_objective("Você ainda não pegou a água", 2.0)
                return
            self.animal.watered = True
            self.care_step = 3
            self.care_hint = "4 ERVA"
            self.show_objective("Agora use a erva calmante", 2.0)
            return

        if action == 4 and self.care_step == 3:
            if "erva" not in self.inventory:
                self.show_objective("Você ainda não pegou a erva", 2.0)
                return
            self.animal.calmed = True
            self.animal.hurt = False
            self.animal.follow_player = True
            self.spawn_heal_particles(self.animal.rect.centerx, self.animal.rect.y, 24)
            self.state = "final_dialogue"
            self.dialogue_box.set_dialogue(self.final_pages, speaker="Narrador")
            self.show_objective("Paciente estabilizado", 2.5)
            self.care_hint = ""
            return

        self.show_objective("Essa etapa ainda não é a correta", 1.8)

    def restart_after_fail(self):
        self.reset_world()
        self.state = "explore"
        self.show_objective("Tente novamente e cuide melhor do paciente")
        self.particles.clear()
        self.care_hint = ""

    def spawn_heal_particles(self, x, y, count=18):
        for _ in range(count):
            kind = random.choice(["heart", "spark"])
            self.particles.append({
                "x": x + random.randint(-8, 8),
                "y": y + random.randint(-4, 4),
                "vx": random.uniform(-12, 12),
                "vy": random.uniform(-26, -12),
                "life": random.uniform(0.9, 1.6),
                "max_life": 1.6,
                "kind": kind,
            })

    def update_particles(self, dt):
        alive = []
        for p in self.particles:
            p["life"] -= dt
            if p["life"] > 0:
                p["x"] += p["vx"] * dt
                p["y"] += p["vy"] * dt
                alive.append(p)
        self.particles = alive

    def draw_heart(self, surface, x, y, color):
        pixels = [
            (1,0),(2,0),(4,0),(5,0),
            (0,1),(1,1),(2,1),(3,1),(4,1),(5,1),(6,1),
            (0,2),(1,2),(2,2),(3,2),(4,2),(5,2),(6,2),
            (1,3),(2,3),(3,3),(4,3),(5,3),
            (2,4),(3,4),(4,4),
            (3,5),
        ]
        for px, py in pixels:
            surface.fill(color, (int(x + px), int(y + py), 1, 1))

    def draw_spark(self, surface, x, y, color):
        pts = [(1,0),(1,1),(0,1),(2,1),(1,2)]
        for px, py in pts:
            surface.fill(color, (int(x + px), int(y + py), 1, 1))

    def draw_particles(self, surface):
        for p in self.particles:
            alpha_ratio = max(0, p["life"] / p["max_life"])
            if p["kind"] == "heart":
                color = (255, 180, 205) if alpha_ratio > 0.5 else (245, 225, 235)
                self.draw_heart(surface, p["x"], p["y"], color)
            else:
                color = (255, 245, 190) if alpha_ratio > 0.5 else (255, 255, 255)
                self.draw_spark(surface, p["x"], p["y"], color)

    def update(self, dt):
        keys = pygame.key.get_pressed()

        if self.objective_timer > 0:
            self.objective_timer -= dt
            if self.objective_timer <= 0:
                self.objective_timer = 0
                self.objective_banner = ""

        if self.state == "story":
            self.update_story(dt)

        elif self.state == "explore":
            self.player.update(dt, keys, self.collisions)
            self.animal.update(dt)
            self.interaction_prompt = self.get_nearby_interaction()

        elif self.state == "care":
            self.animal.update(dt)
            self.interaction_prompt = ""
            # paciente fica no centro da atenção
            self.care_hint = (
                "1 LIMPAR" if self.care_step == 0 else
                "2 CURATIVO" if self.care_step == 1 else
                "3 AGUA" if self.care_step == 2 else
                "4 ERVA"
            )

        elif self.state == "ending":
            self.animal.update(dt, self.player.rect)
            self.final_fade = min(255, self.final_fade + 3)
            self.ending_timer += dt
            if random.random() < 0.12:
                self.spawn_heal_particles(self.animal.rect.centerx, self.animal.rect.y, 2)

        elif self.state in ("intro_dialogue", "tasks_dialogue", "final_dialogue"):
            self.animal.update(dt, self.player.rect if self.animal.follow_player else None)
            self.dialogue_box.update(dt)
            self.interaction_prompt = ""

        self.update_particles(dt)

    def draw_inventory(self):
        x = 10
        y = 10
        pygame.draw.rect(self.screen, (38, 46, 52), (x, y, 150, 26), border_radius=6)
        pygame.draw.rect(self.screen, (221, 203, 162), (x, y, 150, 26), 2, border_radius=6)

        draw_pixel_text(self.screen, "KIT", x + 8, y + 7, color=WHITE, scale=2)

        labels = [("bandagem", "B"), ("erva", "E"), ("agua", "A")]
        px = x + 48
        for key, letter in labels:
            color = GOLD if key in self.inventory else (90, 96, 101)
            pygame.draw.rect(self.screen, color, (px, y + 6, 18, 12), border_radius=3)
            pygame.draw.rect(self.screen, BLACK, (px, y + 6, 18, 12), 1, border_radius=3)
            draw_pixel_text(self.screen, letter, px + 5, y + 8, color=BLACK, scale=1)
            px += 24

    def draw_interaction_prompt(self):
        if not self.interaction_prompt:
            return

        box = pygame.Rect(SCREEN_WIDTH - 250, SCREEN_HEIGHT - 42, 230, 28)
        pygame.draw.rect(self.screen, (44, 55, 63), box, border_radius=8)
        pygame.draw.rect(self.screen, (221, 203, 162), box, 2, border_radius=8)

        key_box = pygame.Rect(box.x + 8, box.y + 5, 20, 18)
        pygame.draw.rect(self.screen, GOLD, key_box, border_radius=4)
        pygame.draw.rect(self.screen, BLACK, key_box, 1, border_radius=4)
        draw_pixel_text(self.screen, "E", key_box.x + 6, key_box.y + 5, color=BLACK, scale=1)

        draw_pixel_text(self.screen, self.interaction_prompt.upper(), box.x + 36, box.y + 8, color=WHITE, scale=1)

    def draw_care_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 110))
        self.screen.blit(overlay, (0, 0))

        panel = pygame.Rect(120, 70, 400, 200)
        pygame.draw.rect(self.screen, (44, 55, 63), panel, border_radius=10)
        pygame.draw.rect(self.screen, (221, 203, 162), panel, 2, border_radius=10)

        title = self.big_font.render("Cuidados do paciente", True, WHITE)
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 95)))

        lines = [
            "1 - Limpar a ferida" + ("  OK" if self.animal.cleaned else ""),
            "2 - Fazer o curativo" + ("  OK" if self.animal.bandaged else ""),
            "3 - Dar água" + ("  OK" if self.animal.watered else ""),
            "4 - Usar erva calmante" + ("  OK" if self.animal.calmed else ""),
            "ESC - Voltar"
        ]

        y = 125
        for line in lines:
            txt = self.small_font.render(line, True, WHITE)
            self.screen.blit(txt, (150, y))
            y += 26

        hint = self.small_font.render(f"Próxima etapa: {self.care_hint}", True, GOLD)
        self.screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, 235)))

    def draw_world_layer(self):
        self.screen.fill((101, 170, 88))
        draw_world(self.screen)

        for item in self.items.values():
            item.draw(self.screen)

        self.animal.draw(self.screen)
        self.player.draw(self.screen)
        self.draw_particles(self.screen)
        self.draw_inventory()

        draw_pixel_text(self.screen, "WASD MOVER / E INTERAGIR", SCREEN_WIDTH - 195, 14, color=WHITE, scale=1)

        if self.objective_banner:
            box = pygame.Rect(SCREEN_WIDTH // 2 - 200, 10, 400, 30)
            pygame.draw.rect(self.screen, (44, 55, 63), box, border_radius=8)
            pygame.draw.rect(self.screen, (221, 203, 162), box, 2, border_radius=8)
            draw_pixel_text(self.screen, self.objective_banner.upper(), SCREEN_WIDTH // 2, 18, color=WHITE, scale=1, align="center")

        self.draw_interaction_prompt()

    def wrap_story_text(self, text, width):
        words = text.split()
        lines = []
        current = ""

        for word in words:
            test = f"{current} {word}".strip()
            if self.story_font.size(test)[0] <= width:
                current = test
            else:
                lines.append(current)
                current = word

        if current:
            lines.append(current)

        return lines

    def draw_title(self):
        self.draw_world_layer()

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 115))
        self.screen.blit(overlay, (0, 0))

        title = self.title_font.render("MISSÃO VETERINÁRIA", True, GOLD)
        sub = self.big_font.render("uma aventura feita com carinho", True, WHITE)
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 92)))
        self.screen.blit(sub, sub.get_rect(center=(SCREEN_WIDTH // 2, 124)))

        box = pygame.Rect(108, 166, 424, 86)
        pygame.draw.rect(self.screen, (44, 55, 63), box, border_radius=10)
        pygame.draw.rect(self.screen, (221, 203, 162), box, 2, border_radius=10)

        l1 = self.small_font.render("Existe um pequeno paciente esperando na fazenda.", True, WHITE)
        l2 = self.small_font.render("Pressione ENTER para começar.", True, WHITE)
        self.screen.blit(l1, (140, 193))
        self.screen.blit(l2, (216, 217))

    def draw_story(self):
        self.screen.fill((0, 0, 0))

        current_page = self.story_pages[self.story_page_index]
        visible_text = current_page[:self.story_visible_chars]
        lines = self.wrap_story_text(visible_text, SCREEN_WIDTH - 118)

        y = 92
        for line in lines[:10]:
            rendered = self.story_font.render(line, True, WHITE)
            self.screen.blit(rendered, (58, y))
            y += 28

        page_info = self.small_font.render(
            f"{self.story_page_index + 1}/{len(self.story_pages)}",
            True,
            (180, 186, 180)
        )
        self.screen.blit(page_info, (SCREEN_WIDTH - 50, 20))

        if self.story_finished_page and self.story_phase == "typing":
            draw_pixel_text(self.screen, "ENTER PARA CONTINUAR", SCREEN_WIDTH - 170, SCREEN_HEIGHT - 34, color=WHITE, scale=1)

        fade_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        fade_surface.fill((0, 0, 0))
        fade_surface.set_alpha(int(self.story_fade_alpha))
        self.screen.blit(fade_surface, (0, 0))

    def draw_fail(self):
        self.draw_world_layer()

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((30, 10, 10, 140))
        self.screen.blit(overlay, (0, 0))

        box = pygame.Rect(120, 145, 400, 80)
        pygame.draw.rect(self.screen, (68, 39, 39), box, border_radius=10)
        pygame.draw.rect(self.screen, (220, 172, 172), box, 2, border_radius=10)

        t1 = self.big_font.render("O paciente ainda precisa de você...", True, RED)
        t2 = self.small_font.render("Pressione R para tentar novamente.", True, WHITE)
        self.screen.blit(t1, t1.get_rect(center=(SCREEN_WIDTH // 2, 175)))
        self.screen.blit(t2, t2.get_rect(center=(SCREEN_WIDTH // 2, 200)))

    def draw_ending(self):
        self.draw_world_layer()

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, self.final_fade))
        self.screen.blit(overlay, (0, 0))

        if self.final_fade >= 120:
            title = self.title_font.render("MISSAO CUMPRIDA", True, GOLD)
            text_main = self.end_main_font.render("Você é uma verdadeira médica veterinária.", True, WHITE)

            self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 108)))
            self.screen.blit(text_main, text_main.get_rect(center=(SCREEN_WIDTH // 2, 150)))

            if self.ending_timer >= 2.8:
                extra1 = self.end_extra_font.render(
                    "E uma verdadeira médica veterinária precisa dos seus kitizinhos,",
                    True,
                    WHITE
                )
                extra2 = self.end_extra_font.render(
                    "para ir trabalhar bem arrumada e exalando a sua beleza.",
                    True,
                    WHITE
                )
                self.screen.blit(extra1, extra1.get_rect(center=(SCREEN_WIDTH // 2, 220)))
                self.screen.blit(extra2, extra2.get_rect(center=(SCREEN_WIDTH // 2, 250)))

    def draw(self):
        self.screen.fill(BLACK)

        if self.state == "title":
            self.draw_title()
        elif self.state == "story":
            self.draw_story()
        elif self.state == "explore":
            self.draw_world_layer()
        elif self.state == "care":
            self.draw_world_layer()
            self.draw_care_overlay()
        elif self.state in ("intro_dialogue", "tasks_dialogue", "final_dialogue"):
            self.draw_world_layer()
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill(SOFT_OVERLAY)
            self.screen.blit(overlay, (0, 0))
            self.dialogue_box.draw(self.screen)
        elif self.state == "fail":
            self.draw_fail()
        elif self.state == "ending":
            self.draw_ending()

        scaled = pygame.transform.scale(self.screen, (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.window.blit(scaled, (0, 0))
        pygame.display.flip()