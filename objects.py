import pygame
import random
from os import path
from config import *

class Player(pygame.sprite.Sprite):
    def __init__(self, all_sprites, bullets, laser_sound):
        pygame.sprite.Sprite.__init__(self)
        player_img = pygame.image.load(path.join(img_dir, "player.png")).convert_alpha()
        self.image = pygame.transform.scale(player_img, (50, 50))
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH / 2
        self.rect.bottom = HEIGHT - 10
        self.speedx = 0
        self.all_sprites = all_sprites
        self.bullets = bullets
        self.laser_sound = laser_sound

    def update(self):
        self.speedy = 0
        keystate = pygame.key.get_pressed()
        if keystate[pygame.K_UP] or keystate[pygame.K_w]:
            self.speedy = -8
        if keystate[pygame.K_DOWN] or keystate[pygame.K_s]:
            self.speedy = 8
        self.rect.y += self.speedy
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > HEIGHT:
            self.rect.bottom = HEIGHT

    def shoot(self):
        bullet_center = Bullet(self.rect.right, self.rect.centery, 0)
        bullet_up = Bullet(self.rect.right, self.rect.centery, -3)
        bullet_down = Bullet(self.rect.right, self.rect.centery, 3)

        self.all_sprites.add(bullet_center, bullet_up, bullet_down)
        self.bullets.add(bullet_center, bullet_up, bullet_down)
        self.laser_sound.play()

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, offset_y=0):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((10, 5))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect()
        self.rect.left = x
        self.rect.centery = y
        self.speedx = 10
        self.offset_y = offset_y

    def update(self):
        self.rect.x += self.speedx
        self.rect.y += self.offset_y
        if self.rect.left > WIDTH:
            self.kill()


class Mob(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        meteor_img = pygame.image.load(path.join(img_dir, "Ship.png")).convert_alpha()
        self.image = meteor_img
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()

        self.rect.x = random.randrange(WIDTH + 20, WIDTH + 100)
        self.rect.y = random.randrange(0, HEIGHT - self.rect.height)

        self.speedx = random.randrange(3, 7)
        self.speedy = random.randrange(-2, 3)

    def update(self):
        self.rect.x -= self.speedx
        self.rect.y += self.speedy

        if self.rect.right < 0 or self.rect.top < -40 or self.rect.bottom > HEIGHT + 40:
            self.rect.x = random.randrange(WIDTH + 20, WIDTH + 100)
            self.rect.y = random.randrange(0, HEIGHT - self.rect.height)
            self.speedx = random.randrange(3, 7)
            self.speedy = random.randrange(-2, 3)

class Boss(pygame.sprite.Sprite):
    def __init__(self, all_sprites, boss_lasers):
        pygame.sprite.Sprite.__init__(self)
        try:
            boss_image = pygame.image.load(path.join(img_dir, "Boss.png")).convert_alpha()
            self.image = pygame.transform.scale(boss_image, (90, 150))
            self.image.set_colorkey(BLACK)
        except Exception as e:
            print(f"Ошибка загрузки картинки босса: {e}")
            self.image = pygame.Surface((90, 150))
            self.image.fill((255, 0, 0))

        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2
        self.rect.centery = HEIGHT // 2

        self.health = 50
        self.last_shot = pygame.time.get_ticks()
        self.shoot_delay = 2000

        self.all_sprites = all_sprites
        self.boss_lasers = boss_lasers

        all_sprites.add(self)

    def update(self):

        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            laser = BossLaser(self.rect.centerx, self.rect.bottom)
            self.all_sprites.add(laser)
            self.boss_lasers.add(laser)

    def damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.kill()


class BossLaser(pygame.sprite.Sprite):

    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((5, 20))
        self.image.fill(BOSS_LASER_COLOR)
        self.image = self.image.convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speedy = 5

    def update(self):
        self.rect.x -= self.speedy
        if self.rect.right < 0:
            self.kill()


class ScoreCount:
    def __init__(self, initial_score=0):
        self.score = initial_score
        self.font = pygame.font.Font(None, 36)
        self.update_score_surface()

    def add(self, points):
        self.score += points
        self.update_score_surface()

    def get_score(self):
        return self.score

    def update_score_surface(self):
        self.score_surface = self.font.render(f"Score: {int(self.score)}", True, WHITE)

    def reset(self):
        self.score = 0

    def draw(self, screen, x=10, y=10):
        if self.score_surface:
            screen.blit(self.score_surface, (x, y))