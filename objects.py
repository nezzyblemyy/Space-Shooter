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
        self.speedx = 0
        keystate = pygame.key.get_pressed()
        if keystate[pygame.K_LEFT]:
            self.speedx = -8
        if keystate[pygame.K_RIGHT]:
            self.speedx = 8
        self.rect.x += self.speedx
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        if self.rect.left < 0:
            self.rect.left = 0

    def shoot(self):
        bullet = Bullet(self.rect.centerx, self.rect.top)
        self.all_sprites.add(bullet)
        self.bullets.add(bullet)
        self.laser_sound.play()

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((5, 10))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speedy = -10

    def update(self):
        self.rect.y += self.speedy
        if self.rect.bottom < 0:
            self.kill()


class Mob(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        meteor_img = pygame.image.load(path.join(img_dir, "Ship.png")).convert_alpha()
        self.image = meteor_img
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(WIDTH - self.rect.width)
        self.rect.y = random.randrange(-100, -40)
        self.speedy = random.randrange(1, 8)
        self.speedx = random.randrange(-3, 3)

    def update(self):
        self.rect.x += self.speedx
        self.rect.y += self.speedy
        if self.rect.top > HEIGHT + 10 or self.rect.left < -25 or self.rect.right > WIDTH + 20:
            self.rect.x = random.randrange(WIDTH - self.rect.width)
            self.rect.y = random.randrange(-100, -40)
            self.speedy = random.randrange(1, 8)


class Boss(pygame.sprite.Sprite):
    def __init__(self, x, y, all_sprites, boss_lasers):
        pygame.sprite.Sprite.__init__(self)
        boss_image = pygame.image.load(path.join(img_dir, "Boss.png")).convert_alpha()
        self.image = pygame.transform.scale(boss_image, (90, 150))
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.health = 50
        self.last_shot = pygame.time.get_ticks()
        self.shoot_delay = 2000
        self.all_sprites = all_sprites
        self.boss_lasers = boss_lasers

    def update(self):
        self.rect.x += random.choice([-2, -1, 0, 1, 2])
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH

        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            laser = BossLaser(self.rect.centerx, self.rect.bottom)
            self.all_sprites.add(laser)
            self.boss_lasers.add(laser)

    def draw(self, screen):
        screen.blit(self.image, self.rect)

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
        self.speedy = BOSS_LASER_SPEED

    def update(self):
        self.rect.y += self.speedy
        if self.rect.bottom > HEIGHT:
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