import math
import pygame
import os
from core.constants import *

class Player:
    pygame.init()
    def __init__(self):
        self.x = PLAYER_START_X
        self.y = PLAYER_START_Y
        self.player_width = PLAYER_WIDTH
        self.player_height = PLAYER_HEIGHT
        
        # Hitbox properties
        self.hitbox_x_offset = PLAYER_HITBOX_X_OFFSET
        self.hitbox_y_offset = PLAYER_HITBOX_Y_OFFSET
        self.hitbox_width = PLAYER_HITBOX_WIDTH
        self.hitbox_height = PLAYER_HITBOX_HEIGHT
        
        self.rect = pygame.Rect(
            self.x + self.hitbox_x_offset,
            self.y + self.hitbox_y_offset,
            self.hitbox_width, 
            self.hitbox_height
        )
        
        # Combat properties
        self.attack_damage = PLAYER_ATTACK_DAMAGE
        self.last_attack_time = 0
        self.attack_cooldown = PLAYER_ATTACK_COOLDOWN
        self.attack_range = PLAYER_ATTACK_RANGE
        
        # Movement properties
        self.player_speed = PLAYER_SPEED
        self.prev_x = self.x
        self.prev_y = self.y

        # Animation properties
        self.frame = 0
        self.moving = False
        self.down_facing = False
        self.right_facing = False
        self.left_facing = False
        self.up_facing = True
        self.is_attacking = False
        self.sprite_cache = {}
        self.attack_sprites = []
        self.current_attack_frame = 0
        self.attack_animation_speed = 0.05  # seconds per frame
        self.attack_animation_timer = 0
        
        # Load sprites
        self._load_sprites()
        self._load_attack_sprites()
        
        # Game state properties
        self.can_transition = False
        self.transition_type = None
        self.max_health = 100
        self.health = 100
        self.spike_damage = 20
        self.spike_cooldown_ms = 1000
        self.last_spike_hit_time = 0
        
            

  
    def _load_sprites(self):
        """Load all player sprites into cache"""
        sprite_paths = {
            "down": [
                "assets/animations/player/down/down0.png",
                "assets/animations/player/down/down1.png", 
                "assets/animations/player/down/down2.png", 
                "assets/animations/player/down/down3.png", 
                "assets/animations/player/down/down4.png",
                "assets/animations/player/down/down5.png"
            ],
            "up": [
                "assets/animations/player/up/up0.png",
                "assets/animations/player/up/up1.png"
            ],
            "right": [
                "assets/animations/player/right/right_upward_idle_1.png",
                "assets/animations/player/right/right_upward_idle_2.png", 
                "assets/animations/player/right/right_upward_idle_3.png", 
                "assets/animations/player/right/right_upward_idle_4.png", 
                "assets/animations/player/right/right_upward_idle_5.png"
            ],
            "left": [
                "assets/animations/player/left/left_downward_idle_0.png",
                "assets/animations/player/left/left_downward_idle_1.png", 
                "assets/animations/player/left/left_downward_idle_2.png", 
                "assets/animations/player/left/left_downward_idle_3.png", 
                "assets/animations/player/left/left_downward_idle_4.png"
            ],
        }

        for key, paths in sprite_paths.items():
            self.sprite_cache[key] = []
            for path in paths:
                try:
                    if os.path.exists(path):
                        self.sprite_cache[key].append(pygame.image.load(path).convert_alpha())
                    else:
                        raise FileNotFoundError(f"Sprite file not found: {path}")
                except (pygame.error, FileNotFoundError) as e:
                    print(f"Error loading sprite {path}: {e}")
                    surf = pygame.Surface((self.player_width, self.player_height))
                    self.sprite_cache[key].append(surf)
                    
                    
    def _load_attack_sprites(self):
        """Load all attack animation sprites"""
        try:
            for i in range(1, 10):  # Slash1.png to Slash9.png
                path = f"assets/animations/player/attack/Slash{i}.png"
                if os.path.exists(path):
                    self.attack_sprites.append(pygame.image.load(path).convert_alpha())
                else:
                    raise FileNotFoundError(f"Attack sprite file not found: {path}")
        except (pygame.error, FileNotFoundError) as e:
            print(f"Error loading attack sprites: {e}")
            surf = pygame.Surface((self.player_width, self.player_height))
            surf.fill((255, 0, 0))
            self.attack_sprites = [surf] * 9                   
                    
    def handle_input(self, collision_rects):
        keys = pygame.key.get_pressed()
        self.prev_x, self.prev_y = self.x, self.y
        
        self.moving = False
        dx, dy = 0, 0
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= self.player_speed
            self.moving = True
            self.left_facing = True
            self.right_facing = False
            self.up_facing = False
            self.down_facing = False
            
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += self.player_speed
            self.moving = True
            self.left_facing = False
            self.right_facing = True
            self.up_facing = False
            self.down_facing = False
            
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= self.player_speed
            self.moving = True
            self.left_facing = False
            self.right_facing = False
            self.up_facing = True
            self.down_facing = False
            
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += self.player_speed
            self.moving = True
            self.left_facing = False
            self.right_facing = False
            self.up_facing = False
            self.down_facing = True

        # Attack input
        if (keys[pygame.K_SPACE] and 
            not self.is_attacking and 
            pygame.time.get_ticks() - self.last_attack_time > self.attack_cooldown):
            self.is_attacking = True
            self.last_attack_time = pygame.time.get_ticks()
            self.current_attack_frame = 0
            self.attack_animation_timer = 0
            self._attack()

        # Movement collision handling
        self.x += dx
        self.rect.x = self.x + self.hitbox_x_offset
        if self.check_collision(collision_rects):
            self.x = self.prev_x
            self.rect.x = self.x + self.hitbox_x_offset
        
        self.y += dy
        self.rect.y = self.y + self.hitbox_y_offset
        if self.check_collision(collision_rects):
            self.y = self.prev_y
            self.rect.y = self.y + self.hitbox_y_offset
        
        self.frame += 1
        
            
    def update(self, collision_rects, spike_tiles=None):
        self.handle_input(collision_rects)
        if spike_tiles:
            self.check_spike_collision(spike_tiles)
        
        # Update attack animation
        if self.is_attacking:
            self.attack_animation_timer += 1/FPS
            if self.attack_animation_timer >= self.attack_animation_speed:
                self.attack_animation_timer = 0
                self.current_attack_frame += 1
                if self.current_attack_frame >= len(self.attack_sprites):
                    self.is_attacking = False
                    self.current_attack_frame = 0
                

    def _attack(self):
        """Handle player attack logic"""
        if not hasattr(self, 'enemies') or not self.enemies:
            return
            
        attack_rect = self._get_attack_hitbox()
        
        for enemy in self.enemies:
            if attack_rect.colliderect(enemy.rect) and not enemy.is_dead:
                enemy.take_damage(self.attack_damage)





    # def _check_attack_hit(self, enemies):
    #     """Check if attack hits any enemies"""
    #     attack_rect = self._get_attack_hitbox()
        
    #     for enemy in enemies:
    #         if attack_rect.colliderect(enemy.rect) and not enemy.is_dead():
    #             enemy.take_damage(self.damage)





    def _get_attack_hitbox(self):
        """Create attack hitbox based on facing direction"""
        base_rect = pygame.Rect(
            self.rect.x, 
            self.rect.y, 
            self.rect.width, 
            self.rect.height
        )
        
        if self.down_facing:
            return pygame.Rect(
                base_rect.x,
                base_rect.y + base_rect.height,
                base_rect.width,
                self.attack_range
            )
        elif self.up_facing:
            return pygame.Rect(
                base_rect.x,
                base_rect.y - self.attack_range,
                base_rect.width,
                self.attack_range
            )
        elif self.left_facing:
            return pygame.Rect(
                base_rect.x - self.attack_range,
                base_rect.y,
                self.attack_range,
                base_rect.height
            )
        elif self.right_facing:
            return pygame.Rect(
                base_rect.x + base_rect.width,
                base_rect.y,
                self.attack_range,
                base_rect.height
            )
        return base_rect

    def check_collision(self, collision_rects):
        for collision in collision_rects:
            rect = collision[1] if isinstance(collision, (tuple, list)) else collision
            if self.rect.colliderect(rect):
                return True
        return False
    
    
    def check_transitions(self, transition_areas, overlap_threshold=0.2):
        self.can_transition = False
        self.transition_type = None
        
        for area in transition_areas:
            area_rect = area[1]
            overlap = self.rect.clip(area_rect)
            
            if overlap.width > 0 and overlap.height > 0:
                overlap_area = overlap.width * overlap.height
                player_area = self.rect.width * self.rect.height
                overlap_percentage = overlap_area / player_area
                
                if overlap_percentage >= overlap_threshold:
                    self.can_transition = True
                    self.transition_type = area[0]
                    return

                
    def draw(self, surface, camera_rect=None, debug=False):
        # Draw player sprite
        if self.down_facing:
            key = "down"
        elif self.right_facing:
            key = "right"
        elif self.left_facing:
            key = "left"
        elif self.up_facing:
            key = "up"
        else:
            key = "down"
        
        anim_frame = math.floor((self.frame % 60) / 10) % len(self.sprite_cache[key]) if self.moving else math.floor((self.frame % 120) / 20) % len(self.sprite_cache[key])
        
        try:
            sprite = self.sprite_cache[key][anim_frame]
        except (KeyError, IndexError):
            sprite = pygame.Surface((self.player_width, self.player_height))
            pygame.draw.rect(sprite, (255, 0, 0), (0, 0, self.player_width, self.player_height))
        
        if camera_rect is None:
            sprite_x = self.x
            sprite_y = self.y
        else:
            sprite_x = camera_rect.x - self.hitbox_x_offset
            sprite_y = camera_rect.y - self.hitbox_y_offset
        
        surface.blit(sprite, (sprite_x, sprite_y))
        
        # Draw attack animation
        if self.is_attacking and len(self.attack_sprites) > 0:
            attack_sprite = self.attack_sprites[self.current_attack_frame]
            
            # Rotate based on direction
            if self.down_facing:
                rotated_sprite = pygame.transform.rotate(attack_sprite, 180)
                offset_x, offset_y = 0, self.player_height
            elif self.up_facing:
                rotated_sprite = attack_sprite
                offset_x, offset_y = 0, -rotated_sprite.get_height()
            elif self.left_facing:
                rotated_sprite = pygame.transform.rotate(attack_sprite, 90)
                offset_x, offset_y = -rotated_sprite.get_width(), 0
            elif self.right_facing:
                rotated_sprite = pygame.transform.rotate(attack_sprite, -90)
                offset_x, offset_y = self.player_width, 0
            
            attack_pos = (sprite_x + offset_x, sprite_y + offset_y)
            surface.blit(rotated_sprite, attack_pos)
        
        # Debug drawing
        if debug:
            self._draw_debug_info(surface, camera_rect)

    def _draw_debug_info(self, surface, camera_rect):
        font = pygame.font.SysFont(DEBUG_FONT, DEBUG_FONT_SIZE)
        debug_text = [
            f"State: {'moving' if self.moving else 'idle'}",
            f"Facing: {'down' if self.down_facing else ''}" +
            f"{'right' if self.right_facing else ''}" +
            f"{'left' if self.left_facing else ''}" +
            f"{'up' if self.up_facing else ''}",
            f"Health: {self.health}/{self.max_health}",
            f"Attacking: {self.is_attacking}"
        ]
        
        for i, text in enumerate(debug_text):
            text_surface = font.render(text, True, DEBUG_COLOR)
            surface.blit(text_surface, (10, 10 + i*20))
        
        # Draw hitbox
        if camera_rect:
            debug_rect = pygame.Rect(
                self.rect.x - camera_rect.x + camera_rect.width//2,
                self.rect.y - camera_rect.y + camera_rect.height//2,
                self.rect.width,
                self.rect.height
            )
            pygame.draw.rect(surface, DEBUG_COLOR, debug_rect, 1)
        
        # Draw attack hitbox
        if self.is_attacking:
            attack_rect = self._get_attack_hitbox()
            if camera_rect:
                debug_attack_rect = pygame.Rect(
                    attack_rect.x - camera_rect.x + camera_rect.width//2,
                    attack_rect.y - camera_rect.y + camera_rect.height//2,
                    attack_rect.width,
                    attack_rect.height
                )
                pygame.draw.rect(surface, (255, 0, 0), debug_attack_rect, 1)

            
    def draw_health_bar(self, surface, camera=None):
        font = pygame.font.SysFont("Arial", HEALTH_BAR_FONT_SIZE)

        # Position on screen, NOT affected by camera
        bar_x = HEALTH_BAR_X_BUFFER
        bar_y = HEALTH_BAR_Y_BUFFER

        # Draw "Health:" label
        label_surface = font.render("Health:", True, HEALTH_BAR_TEXT_COLOR)
        surface.blit(label_surface, (bar_x, bar_y))

        # Calculate health bar dimensions
        bar_fill_width = HEALTH_BAR_WIDTH * (self.health / self.max_health)
        label_width = label_surface.get_width()
        bar_start_x = bar_x + label_width + 10  # space between label and bar

        # Draw bar background
        pygame.draw.rect(
            surface,
            HEALTH_BAR_BG_COLOR,
            (bar_start_x, bar_y, HEALTH_BAR_WIDTH, HEALTH_BAR_HEIGHT)
        )

        # Draw health fill
        pygame.draw.rect(
            surface,
            HEALTH_BAR_FILL_COLOR,
            (bar_start_x, bar_y, bar_fill_width, HEALTH_BAR_HEIGHT)
        )
    def check_spike_collision(self, spike_tiles):
        now = pygame.time.get_ticks()
        if now - self.last_spike_hit_time < self.spike_cooldown_ms:
            return  # Still on cooldown

        for y, row in enumerate(spike_tiles):
            for x, tile in enumerate(row):
                if tile == "spike0":
                    spike_rect = pygame.Rect(
                        x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE
                    )
                    if self.rect.colliderect(spike_rect):
                        self.health = max(0, self.health - self.spike_damage)
                        self.last_spike_hit_time = now
                        return
    def respawn(self):
        self.health = self.max_health
        self.x = PLAYER_START_X
        self.y = PLAYER_START_Y
        self.rect.x = self.x + self.hitbox_x_offset
        self.rect.y = self.y + self.hitbox_y_offset

    def take_damage(self, damage_amount):
        """Reduce player health by the given amount"""
        self.health = max(0, self.health - damage_amount)
        
        self.is_invincible = True
        self.invincibility_timer = 30  # frames of invincibility
        
    def _get_attack_hitbox(self):
        """Create attack hitbox based on facing direction"""
        attack_rect = pygame.Rect(
            self.rect.x, 
            self.rect.y, 
            self.rect.width, 
            self.rect.height
        )
        
        # Extend hitbox in facing direction
        if self.down_facing:
            attack_rect.height += self.attack_range
        elif self.up_facing:
            attack_rect.height += self.attack_range
            attack_rect.y -= self.attack_range
        elif self.left_facing:
            attack_rect.width += self.attack_range
            attack_rect.x -= self.attack_range
        elif self.right_facing:
            attack_rect.width += self.attack_range
            
        return attack_rect
