import pygame
from sys import exit
from random import choices, randint

class Game:
    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode((800, 600))  # окно
        pygame.display.set_caption("Rabbit's adventure")
        self.clock = pygame.time.Clock()
        self.game_active = True
        self.font = pygame.font.Font("background/monogram.ttf", 50)
        self.game_active = False
        self.game_won = False
        self.house_spawned = False
        self.max_lives = 3

        #картинки
        self.sky_day = pygame.image.load("background/sky_day.png")
        #self.sky_evening = pygame.image.load("background/Warm Sunset Pixel Forest.png")
        #self.sky_night = pygame.image.load("background/Twilight Pixel Forest Landscape.png")

        self.ground = pygame.image.load("background/ground.png").convert_alpha()
        self.ground_width = self.ground.get_width()
        self.ground_x = 0
        self.ground_speed = 1

        self.name_surface = self.font.render("Rabbit's adventure", False, (255, 255, 255))  # цифры - цвет надписи
        self.name_surface_big = pygame.transform.scale_by(self.name_surface, 2.1)
        self.name_rect = self.name_surface_big.get_rect(center=(400, 105))

        # Текст экрана победы
        self.win_surface = self.font.render("You reached home!", False, (255, 230, 140))
        self.win_surface_big = pygame.transform.scale_by(self.win_surface, 2.0)
        self.win_rect = self.win_surface_big.get_rect(center=(400, 120))

        self.space_surface = self.font.render("Press [space] to start the game", False, (255, 255, 255))  # цифры - цвет надписи
        self.space_surface_big = pygame.transform.scale_by(self.space_surface, 1.15)
        self.space_rect = self.space_surface_big.get_rect(center=(400, 210))

        self.player_front_1 = pygame.transform.scale_by(pygame.image.load("animation/front_1.png").convert_alpha(), 8)
        self.player_front_2 = pygame.transform.scale_by(pygame.image.load("animation/front_2.png").convert_alpha(), 8)
        self.player_front = [self.player_front_1, self.player_front_2]
        self.player_index = 0
        self.player_stand = self.player_front[self.player_index]
        self.player_stand_rect = self.player_stand.get_rect(center = (400,450))

        # Настройки смены дня и вечера
        self.target_score = 30  # На каком счёте наступает полный вечер
        self.evening_progress = 0.0  # Текущий прогресс от 0.0 (день) до 1.0 (вечер)
        self.evening_overlay = pygame.Surface((800, 600))

        # СЧЁТ И СЕРДЦА
        self.hit_counter = 0
        self.already_hit = False
        self.score = 0
        self.heart_image = pygame.transform.scale_by(pygame.image.load("background/heart.png").convert_alpha(), 0.16)
        self.heart_image_rect_1 = self.heart_image.get_rect(topleft = (5, 10))
        self.heart_image_rect_2 = self.heart_image.get_rect(topleft = (55, 10))
        self.heart_image_rect_3 = self.heart_image.get_rect(topleft = (105, 10))

        self.player_stand
        self.player_index = 0

        self.obstacle_timer = pygame.USEREVENT + 1
        pygame.time.set_timer(self.obstacle_timer, 2000)

        self.player = pygame.sprite.GroupSingle()
        self.player.add(Player())
        self.obstacle_group = pygame.sprite.Group()
        self.house_group = pygame.sprite.GroupSingle()

    def collision_sprite(self):
        hit_any = False
        for obstacle in self.obstacle_group:
            if self.player.sprite.hitbox.colliderect(obstacle.hitbox):
                hit_any = True
                obstacle.was_hit = True
                break

        if hit_any:
            if not self.already_hit:
                self.hit_counter += 1
                self.already_hit = True
                if self.hit_counter >= 3:
                    self.obstacle_group.empty()
                    self.hit_counter = 0
                    self.already_hit = False
                    return False  # Игра окончена
        else:
            self.already_hit = False

        return True

    def draw_evening_effect(self):
        # Вычисляем целевой прогресс (от 0.0 до 1.0)
        target = min(self.score / self.target_score, 1.0)
        # Плавно подтягиваем прогресс каждый кадр, чтобы не было резких скачков
        self.evening_progress += (target - self.evening_progress) * 0.03

        if self.evening_progress <= 0.01:
            return

        # Первая половина пути — оранжевый закат, вторая — переход в синие сумерки
        if self.evening_progress < 0.5:
            t = self.evening_progress * 2
            r, g, b = 255, 120, 50
            alpha = int(75 * t)
        else:
            t = (self.evening_progress - 0.5) * 2
            r = int(255 + (20 - 255) * t)
            g = int(120 + (25 - 120) * t)
            b = int(50 + (85 - 50) * t)
            alpha = int(75 + (155 - 75) * t)

        # Рисуем вечерний фильтр (без повторного вызова draw_evening_effect!)
        self.evening_overlay.fill((r, g, b))
        self.evening_overlay.set_alpha(alpha)
        self.screen.blit(self.evening_overlay, (0, 0))

    def update_score(self):
        for obstacle in self.obstacle_group:
            if not obstacle.passed:
                # Враг справа налево прошёл игрока
                passed_left = (
                    obstacle.direction == -1
                    and obstacle.rect.right < self.player.sprite.rect.left
                )
                # Чайка слева направо прошла игрока
                passed_right = (
                    obstacle.direction == 1
                    and obstacle.rect.left > self.player.sprite.rect.right
                )

                if passed_left or passed_right:
                    obstacle.passed = True
                    if not obstacle.was_hit:
                        self.score += 1

    def player_intro_animation(self):
        self.player_index += 0.1
        if self.player_index >= len(self.player_front):
            self.player_index = 0
        self.player_stand = self.player_front[int(self.player_index)]

    def player_intro_animation(self):
        self.player_index += 0.1
        if self.player_index >= len(self.player_front):
            self.player_index = 0
        self.player_stand = self.player_front[int(self.player_index)]

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()

                if self.game_active:
                    # Враги появляются только пока не набрано target_score
                    if event.type == self.obstacle_timer and self.score < self.target_score:
                        self.enemy_type = choices(
                            ["mouse", "bird", "bear", "ejik", "seagul"],
                            weights=[5, 4.5, 2, 3.5, 1.8],
                            k=1,
                        )[0]
                        self.obstacle_group.add(Obstacle(self.enemy_type))
                else:
                    # Старт новой игры из меню или после победы
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                        self.game_active = True
                        self.game_won = False
                        self.house_spawned = False
                        self.score = 0
                        self.hit_counter = 0
                        self.already_hit = False
                        self.evening_progress = 0.0
                        self.obstacle_group.empty()
                        self.house_group.empty()

                        # Возвращаем зайца на стартовую позицию
                        self.player.sprite.rect.midbottom = (100, self.player.sprite.ground_y)
                        self.player.sprite.hitbox.center = self.player.sprite.rect.center
                        self.player.sprite.gravity = 0
                        self.player.sprite.jump_count = 0

            if self.game_active:
                # Проверяем, остановился ли домик у правого края
                house_stopped = (
                    self.house_group.sprite is not None
                    and self.house_group.sprite.stopped
                )

                # 1. Небо и земля (земля едет, только пока домик не остановился)
                self.screen.blit(self.sky_day, (0, 0))

                if not house_stopped:
                    self.ground_x -= self.ground_speed
                    if self.ground_x <= -self.ground_width:
                        self.ground_x += self.ground_width

                self.screen.blit(self.ground, (self.ground_x, 345))
                self.screen.blit(
                    self.ground, (self.ground_x + self.ground_width, 345)
                )

                # 2. Появление домика со скоростью земли
                if (
                    self.score >= self.target_score
                    and not self.house_spawned
                    and len(self.obstacle_group) == 0
                ):
                    self.house_group.add(House(speed=self.ground_speed))
                    self.house_spawned = True

                # 3. Если домик остановился — заяц сам бежит к нему
                if house_stopped:
                    self.player.sprite.rect.x += 4

                # 4. Отрисовка и обновление спрайтов
                self.house_group.draw(self.screen)
                self.house_group.update()

                self.player.draw(self.screen)
                self.player.update()
                self.obstacle_group.draw(self.screen)
                self.obstacle_group.update()

                # 5. Вечерний фильтр поверх сцены
                self.draw_evening_effect()


                # 6. Проверка столкновений, счёта и победы
                self.game_active = self.collision_sprite()
                self.update_score()

                if (
                    self.house_group.sprite
                    and self.player.sprite.hitbox.colliderect(self.house_group.sprite.hitbox)
                ):
                    self.game_won = True
                    self.game_active = False

                # 7. Интерфейс
                self.lives_left = max(0, self.max_lives - self.hit_counter)
                if self.lives_left == 3:
                    self.screen.blit(self.heart_image, self.heart_image_rect_1)
                    self.screen.blit(self.heart_image, self.heart_image_rect_2)
                    self.screen.blit(self.heart_image, self.heart_image_rect_3)
                elif self.lives_left == 2:
                    self.screen.blit(self.heart_image, self.heart_image_rect_1)
                    self.screen.blit(self.heart_image, self.heart_image_rect_2)
                elif self.lives_left == 1:
                    self.screen.blit(self.heart_image, self.heart_image_rect_1)

                self.score_surf = self.font.render(f"Score: {self.score}", False, (255, 255, 255))
                self.score_rect = self.score_surf.get_rect(midbottom=(400, 100))
                self.screen.blit(self.score_surf, self.score_rect)

            else:
                if self.game_won:
                    self.screen.fill((25, 25, 70))
                    self.player_intro_animation()
                    self.screen.blit(self.player_stand, self.player_stand_rect)
                    self.screen.blit(self.win_surface_big, self.win_rect)
                    self.screen.blit(self.space_surface_big, self.space_rect)
                else:
                    self.screen.fill((153, 102, 204))
                    self.player_intro_animation()
                    self.screen.blit(self.player_stand, self.player_stand_rect)
                    self.screen.blit(self.name_surface_big, self.name_rect)
                    self.screen.blit(self.space_surface_big, self.space_rect)

            pygame.display.update()
            self.clock.tick(60)

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        player_walk_1 = pygame.transform.scale_by(
            pygame.image.load("animation/bunny_walk_1.png").convert_alpha(), 4
        )
        player_walk_2 = pygame.transform.scale_by(
            pygame.image.load("animation/bunny_walk_2.png").convert_alpha(), 4
        )
        self.player_walk = [player_walk_1, player_walk_2]
        self.player_index = 0
        self.player_jump = pygame.transform.scale_by(
            pygame.image.load("animation/bunny_jump.png").convert_alpha(), 4
        )

        self.image = self.player_walk[self.player_index]
        self.rect = self.image.get_rect(midbottom=(100, 480))
        self.gravity = 0
        self.hitbox = self.rect.inflate(-30, -20)
        self.ground_y = 475

        # Переменные для двойного прыжка
        self.jump_count = 0
        self.space_pressed = False

    def player_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            # Сработает только при новом нажатии, если сделано меньше 2 прыжков
            if not self.space_pressed and self.jump_count < 2:
                self.gravity = -20 if self.jump_count == 0 else -16
                self.jump_count += 1
                self.space_pressed = True
        else:
            # Пробел отпустили — сбрасываем флаг
            self.space_pressed = False

    def apply_gravity(self):
        self.gravity += 1
        self.rect.y += self.gravity
        if self.rect.bottom >= self.ground_y:
            self.rect.bottom = self.ground_y
            self.gravity = 0
            self.jump_count = 0  # Возвращаем оба прыжка после приземления

    def animation_state(self):
        if self.rect.bottom < self.ground_y:
            self.image = self.player_jump
        else:
            self.player_index += 0.1
            if self.player_index >= len(self.player_walk):
                self.player_index = 0
            self.image = self.player_walk[int(self.player_index)]

    def update(self):
        self.player_input()
        self.apply_gravity()
        self.animation_state()
        self.hitbox.center = self.rect.center

class House(pygame.sprite.Sprite):
    def __init__(self, speed=1):
        super().__init__()
        raw_img = pygame.image.load("background/house.png").convert_alpha()

        target_height = 400
        scale = target_height / raw_img.get_height()
        target_width = int(raw_img.get_width() * scale)
        self.image = pygame.transform.scale(raw_img, (target_width, target_height))

        self.rect = self.image.get_rect(bottomleft=(850, 475))
        self.hitbox = self.rect.inflate(-int(target_width * 0.4), 0)
        self.speed = speed
        self.stopped = False

    def update(self):
        if self.rect.right > 780:
            self.rect.x -= self.speed
            self.hitbox.center = self.rect.center
        else:
            self.stopped = True
class Obstacle(pygame.sprite.Sprite):
    def __init__(self, type):
        super().__init__()
        # Настройки по умолчанию (для врагов справа налево)
        self.direction = -1
        x_pos = randint(1000, 1100)

        if type == "mouse":
            mouse_1 = pygame.transform.scale_by(
                pygame.image.load("animation/mouse_1.png").convert_alpha(), 4.2
            )
            mouse_2 = pygame.transform.scale_by(
                pygame.image.load("animation/mouse_2.png").convert_alpha(), 4.2
            )
            self.frames = [mouse_1, mouse_2]
            y_pos = 475
            self.speed = 5

        elif type == "bird":
            bird_1 = pygame.transform.scale_by(
                pygame.image.load("animation/bird_1.png").convert_alpha(), 4
            )
            bird_2 = pygame.transform.scale_by(
                pygame.image.load("animation/bird_2.png").convert_alpha(), 4
            )
            self.frames = [bird_1, bird_2]
            y_pos = 350
            self.speed = 7

        elif type == "bear":
            bear_1 = pygame.transform.scale_by(
                pygame.image.load("animation/bear_1.png").convert_alpha(), 0.5
            )
            bear_2 = pygame.transform.scale_by(
                pygame.image.load("animation/bear_2.png").convert_alpha(), 0.5
            )
            self.frames = [bear_1, bear_2]
            y_pos = 475
            self.speed = 8

        elif type == "ejik":
            ejik_1 = pygame.transform.scale_by(
                pygame.image.load("animation/ejik_1.png").convert_alpha(), 2
            )
            ejik_2 = pygame.transform.scale_by(
                pygame.image.load("animation/ejik_2.png").convert_alpha(), 2
            )
            self.frames = [ejik_1,ejik_2]
            y_pos = 475
            self.speed = 2.5

        elif type == "seagul":
            seagul_1 = pygame.transform.scale_by(
                pygame.image.load("animation/seagul_1.png").convert_alpha(), 0.22
            )
            seagul_2 = pygame.transform.scale_by(
                pygame.image.load("animation/seagul_2.png").convert_alpha(), 0.22
            )

            self.frames = [seagul_1, seagul_2]
            y_pos = 260
            self.speed = 6
            self.direction = 1
            x_pos = randint(-150, -80)  # Появляется за левым краем экрана

        self.animation_index = 0
        self.image = self.frames[self.animation_index]
        self.rect = self.image.get_rect(midbottom=(x_pos, y_pos))

        self.hitbox = self.rect.inflate(-15, -15)
        self.passed = False  # Флаг: мышь уже пройдена или нет
        self.was_hit = False  # Флаг: было ли столкновение с этой мышью

    def animation_state(self):
        self.animation_index += 0.1
        if self.animation_index >= len(self.frames):
            self.animation_index = 0
        self.image = self.frames[int(self.animation_index)]

    def update(self):
        self.animation_state()
        self.rect.x += self.speed * self.direction
        self.hitbox.center = self.rect.center
        self.destroy()

    def destroy(self):
        if self.direction == -1 and self.rect.x <= -150:
            self.kill()
        elif self.direction == 1 and self.rect.x >= 1150:
            self.kill()

game = Game()
game.run()



