import pygame
import random
import math
import os
from enum import Enum
from core.constants import *

class EnemyState(Enum):
    IDLE = "idle"
    MOVE = "move"
    ALERT = "alert"
    ATTACK = "attack"
    HURT = "hurt"
    DEATH = "death"

class Enemy:
    def __init__(self, x, y, enemy_type="ToxicSlime"):
        self.x = x
        self.y = y
        self.enemy_type = enemy_type
        
        # Physics and movement
        self.speed = ENEMY_SPEED
        self.velocity = pygame.Vector2(0, 0)
        self.direction = pygame.Vector2(0, 0)
        self.acceleration = 0.5
        self.friction = -0.15
        
        # Combat properties
        self.attack_cooldown = 0
        self.last_attack_time = 0
        self.detection_radius = ENEMY_DETECTION_RANGE
        self.attack_radius = ENEMY_ATTACK_RANGE
        self.attack_damage = ENEMY_DAMAGE
        
        # State management
        self.state = EnemyState.IDLE
        self.prev_state = self.state
        self.state_timers = {
            EnemyState.HURT: 0,
            EnemyState.DEATH: 0
        }
        
        # Animation system
        self.animation_frame = 0
        self.animation_timer = 0
        self.frame_counts = {
            EnemyState.IDLE: 2,
            EnemyState.MOVE: 5,
            EnemyState.ALERT: 5,
            EnemyState.ATTACK: 15,
            EnemyState.HURT: 5,
            EnemyState.DEATH: 10
        }
        
        # Sprite setup
        self._load_sprites()
        self._setup_collision()
        
        # Health system
        self.max_health = ENEMY_MAX_HEALTH
        self.health = self.max_health
        self._is_dead = False

    def _setup_collision(self):
        """Initialize the enemy's collision rectangle"""
        # Center the hitbox on the enemy's position with optional offsets
        self.rect = pygame.Rect(
            self.x - ENEMY_HITBOX_WIDTH/2 + ENEMY_HITBOX_X_OFFSET,
            self.y - ENEMY_HITBOX_HEIGHT/2 + ENEMY_HITBOX_Y_OFFSET,
            ENEMY_HITBOX_WIDTH,
            ENEMY_HITBOX_HEIGHT
        )

    def _load_sprites(self):
        self.sprites = {}
        states = [EnemyState.IDLE, EnemyState.MOVE, 
                 EnemyState.ALERT, EnemyState.ATTACK,
                 EnemyState.HURT, EnemyState.DEATH]
        
        for state in states:
            path = f"assets/animations/enemy/{self.enemy_type}/{self.enemy_type}_{state.value.capitalize()}.png"
            try:
                sheet = pygame.image.load(path).convert_alpha()
                frame_width = sheet.get_width() // self.frame_counts[state]
                self.sprites[state] = [sheet.subsurface(pygame.Rect(i * frame_width, 0, frame_width, sheet.get_height()))
                                      for i in range(self.frame_counts[state])]
            except Exception as e:
                print(f"Error loading {state} sprites: {e}")
                self.sprites[state] = [pygame.Surface((32, 32))] * self.frame_counts[state]
    @property
    def is_dead(self):
        return self._is_dead
    
    def update(self, dt, player, collision_rects):
        if self.is_dead:
            return
            
        self._handle_state_transitions(player)
        self._update_movement(dt, player, collision_rects)
        self._update_animations(dt)
        self._update_combat(player)
        self._update_timers(dt)

    def _handle_state_transitions(self, player):
        distance_to_player = math.hypot(player.x - self.x, player.y - self.y)
        
        if self.state == EnemyState.DEATH:
            return
            
        if distance_to_player <= self.attack_radius:
            self._change_state(EnemyState.ATTACK)
        elif distance_to_player <= self.detection_radius:
            self._change_state(EnemyState.ALERT)
        elif self.state == EnemyState.IDLE and random.random() < 0.02:
            self._change_state(EnemyState.MOVE)
        elif self.state == EnemyState.MOVE and random.random() < 0.05:
            self._change_state(EnemyState.IDLE)

    def _change_state(self, new_state):
        if self.state != new_state:
            self.prev_state = self.state
            self.state = new_state
            self.animation_frame = 0
            self.animation_timer = 0

    def _update_movement(self, dt, player, collision_rects):
        if self.state in [EnemyState.ALERT, EnemyState.ATTACK]:
            self._move_towards_player(player, dt)
        elif self.state == EnemyState.MOVE:
            self._wander(dt)
            
        self._apply_movement(dt)
        self._handle_collisions(collision_rects)

    def _move_towards_player(self, player, dt):
        direction = pygame.Vector2(player.x - self.x, player.y - self.y)
        if direction.length() > 0:
            direction = direction.normalize()
            
        self.velocity += direction * self.acceleration * dt
        self.velocity.x = max(-self.speed, min(self.speed, self.velocity.x))
        self.velocity.y = max(-self.speed, min(self.speed, self.velocity.y))

    def _wander(self, dt):
        if random.random() < 0.02:
            self.direction = pygame.Vector2(random.uniform(-1, 1), random.uniform(-1, 1)).normalize()
            
        self.velocity += self.direction * self.acceleration * dt
        self.velocity.x = max(-self.speed/2, min(self.speed/2, self.velocity.x))
        self.velocity.y = max(-self.speed/2, min(self.speed/2, self.velocity.y))

    def _apply_movement(self, dt):
        # Apply friction
        self.velocity *= 1 + self.friction * dt
        
        # Update position
        self.x += self.velocity.x * dt * 60
        self.y += self.velocity.y * dt * 60
        
        # Update collision rect position (maintaining same offset relationship)
        self.rect.x = self.x - ENEMY_HITBOX_WIDTH/2 + ENEMY_HITBOX_X_OFFSET
        self.rect.y = self.y - ENEMY_HITBOX_HEIGHT/2 + ENEMY_HITBOX_Y_OFFSET

    def _handle_collisions(self, collision_rects):
        for rect in collision_rects:
            if self.rect.colliderect(rect[1]):
                # Simple collision response
                overlap = self.rect.clip(rect[1])
                if overlap.width < overlap.height:
                    if self.rect.centerx < rect[1].centerx:
                        self.x -= overlap.width
                    else:
                        self.x += overlap.width
                    self.velocity.x = 0
                else:
                    if self.rect.centery < rect[1].centery:
                        self.y -= overlap.height
                    else:
                        self.y += overlap.height
                    self.velocity.y = 0

    def _update_animations(self, dt):
        self.animation_timer += dt
        if self.animation_timer >= ENEMY_ANIMATION_SPEED:
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % self.frame_counts[self.state]

    def _update_combat(self, player):
        if self.state == EnemyState.ATTACK and pygame.time.get_ticks() - self.last_attack_time > ENEMY_ATTACK_COOLDOWN:
            if self.rect.colliderect(player.rect):
                player.take_damage(self.attack_damage)
                self.last_attack_time = pygame.time.get_ticks()

    def _update_timers(self, dt):
        for state in self.state_timers:
            if self.state == state:
                self.state_timers[state] += dt
                if self.state_timers[state] > self.frame_counts[state] * ENEMY_ANIMATION_SPEED:
                    if state == EnemyState.HURT:
                        self.state = self.prev_state
                    elif state == EnemyState.DEATH:
                        self._is_dead = True

    def take_damage(self, damage_amount):
        if not self._is_dead and self.state != EnemyState.DEATH:
            self.health -= damage_amount
            self.damaged_cooldown = ENEMY_DAMAGE_COOLDOWN
            
            if self.health <= 0:
                self._is_dead = True  # Modify private variable directly
                self.state = EnemyState.DEATH
                self.animation_timer = 0
            else:
                self.state = EnemyState.HURT
                self.animation_timer = 0

    def draw(self, surface, camera, debug=False):
        if self.is_dead:
            return
            
        # Get current frame
        try:
            frame = self.sprites[self.state][self.animation_frame]
        except IndexError:
            frame = self.sprites[self.state][0]
            
        # Apply camera transformations
        frame = pygame.transform.scale(frame, 
            (int(frame.get_width() * camera.zoom), 
            int(frame.get_height() * camera.zoom)))
        pos = camera.apply_pos((self.x, self.y))
        
        # Draw to surface
        surface.blit(frame, pos)
        
        # Debug drawing
        if debug:
            self._draw_debug_info(surface, camera)

    def _draw_debug_info(self, surface, camera):
        # Get the enemy's visual center point (where circles should be centered)
        enemy_center = camera.apply_pos((self.x, self.y))
        
        # Draw the hitbox (green outline)
        debug_rect = camera.apply(self.rect)
        pygame.draw.rect(surface, (0, 255, 0), debug_rect, 1)
        
        # Draw health bar (positioned above hitbox)
        health_rect = pygame.Rect(
            debug_rect.x,
            debug_rect.y - 15,  # 15 pixels above hitbox
            debug_rect.width * (self.health / self.max_health),
            5
        )
        pygame.draw.rect(surface, (255, 0, 0), health_rect)
        
        # Draw detection/attack circles (centered on enemy)
        if self.state in [EnemyState.ALERT, EnemyState.ATTACK]:
            # Convert radii to screen space considering camera zoom
            detection_radius = int(self.detection_radius * camera.zoom)
            attack_radius = int(self.attack_radius * camera.zoom)
            
            # Draw detection radius (yellow)
            pygame.draw.circle(surface, (255, 255, 0), enemy_center, detection_radius, 1)
            
            # Draw attack radius (red)
            pygame.draw.circle(surface, (255, 0, 0), enemy_center, attack_radius, 1)
            
            # Draw a small dot at the exact center point
            pygame.draw.circle(surface, (255, 255, 255), enemy_center, 3)