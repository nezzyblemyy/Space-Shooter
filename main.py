import pygame
from os import path
from config import *
from objects import *

class Application:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Space Shooter")
        self.clock = pygame.time.Clock()

        self.background = pygame.transform.scale(
            pygame.image.load(path.join(img_dir, "starfield.png")).convert(),
            (WIDTH, HEIGHT)
        )
        self.background_rect = self.background.get_rect()
        self.background_rect = self.background.get_rect()

        self.boss = None
        self.all_sprites = pygame.sprite.Group()
        self.mobs = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.boss_lasers = pygame.sprite.Group()
        self.score_counter = ScoreCount()
        self.game_over = True
        self.last_boss_score = 0

        self.laser_sound = pygame.mixer.Sound(path.join(sound_dir, 'blaster.mp3'))
        pygame.mixer.music.load(path.join(sound_dir, 'Star_Wars_-_Marsh.mp3'))
        pygame.mixer.music.play(-1)

    def reset_game(self):
        self.all_sprites = pygame.sprite.Group()
        self.mobs = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.boss_lasers = pygame.sprite.Group()
        self.score_counter = ScoreCount()

        self.player = Player(self.all_sprites, self.bullets, self.laser_sound)
        self.all_sprites.add(self.player)
        self.player.rect.centery = HEIGHT // 2
        self.player.rect.left = 10

        for _ in range(4):
            m = Mob()
            self.all_sprites.add(m)
            self.mobs.add(m)

    def start_screen(self):
        start_image = pygame.transform.scale(
            pygame.image.load(path.join(img_dir, "start.png")).convert_alpha(),
            (WIDTH, HEIGHT)
        )
        start_rect = start_image.get_rect(topleft=(0, 0))

        font_name = pygame.font.match_font('arial')
        font = pygame.font.Font(font_name, 30)
        line1 = "Нажмите любую кнопку,"
        line2 = "чтобы начать игру, или Esc — выйти"

        text_surface1 = font.render(line1, True, WHITE)
        text_surface2 = font.render(line2, True, WHITE)
        text_rect1 = text_surface1.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
        text_rect2 = text_surface2.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20))

        running = True
        while running:
            self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        return False
                    else:
                        running = False

            self.screen.blit(start_image, start_rect)
            self.screen.blit(text_surface1, text_rect1)
            self.screen.blit(text_surface2, text_rect2)
            pygame.display.flip()

        self.game_over = False
        self.reset_game()
        return True

    def run(self):
        while True:
            if self.game_over:
                if not self.start_screen():
                    return
                continue

            self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.player.shoot()
                    elif event.key == pygame.K_ESCAPE:
                        return

            self.all_sprites.update()

            hits = pygame.sprite.groupcollide(self.mobs, self.bullets, True, True)
            for hit in hits:
                m = Mob()
                self.all_sprites.add(m)
                self.mobs.add(m)
                self.score_counter.add(1)
                if self.boss is not None:
                    for bullet in self.bullets:
                        if pygame.sprite.collide_rect(bullet, self.boss):
                            self.boss.damage(3)
                            self.bullets.remove(bullet)
                            self.all_sprites.remove(bullet)
                            break

                    if self.boss is not None and self.boss.health <= 0:
                        self.boss.kill()
                        self.boss = None

            score = self.score_counter.get_score()
            if score != 0 and score % 20 == 0 and score != self.last_boss_score and self.boss is None:
                self.boss = Boss(self.all_sprites, self.boss_lasers)
                self.last_boss_score = score

            hits = pygame.sprite.spritecollide(self.player, self.boss_lasers, True)
            if hits:
                self.game_over = True
            hits = pygame.sprite.spritecollide(self.player, self.mobs, False)
            if hits:
                self.game_over = True

            self.screen.fill(BLACK)
            self.screen.blit(self.background, self.background_rect)
            self.all_sprites.draw(self.screen)
            self.score_counter.draw(self.screen)
            pygame.display.flip()

if __name__ == "__main__":
     Application().run()