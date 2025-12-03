import pygame
import sys
from pygame.locals import *
from core.camera import Camera
from entities.player import Player
from core.tilemap import TileMap
from core.game_state import GameState, LocationManager
from world.rooms import MapGenerator
from core.rendering import Renderer
from ui.debug_renderer import DebugRenderer
from ui.prompt_renderer import PromptRenderer
from core.constants import *


class Game:
    def __init__(self):
        self._initialize_pygame()
        self._setup_screen()
        self._initialize_managers()
        self._load_game_assets()
        self.current_floor = 1
        self.enemies = []
        
    def _initialize_pygame(self):
        pygame.init()
        pygame.display.set_caption(CAPTION)
        
    def _setup_screen(self):
        info = pygame.display.Info()
        global SCREEN_WIDTH, SCREEN_HEIGHT
        SCREEN_WIDTH, SCREEN_HEIGHT = info.current_w, info.current_h
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        
    def _initialize_managers(self):
        self.clock = pygame.time.Clock()
        self.last_time = pygame.time.get_ticks()
        self.debug_renderer = DebugRenderer()
        self.prompt_renderer = PromptRenderer()
        
        # Game state flags
        self.running = True
        self.debug_mode = False
        self.show_transition_prompt = False
        self.show_stair_prompt = False
        
        # Dungeon generation
        self.dungeon_collision_rects = []
        self.new_map = None
        
    def _load_game_assets(self):
        self.tilemap = TileMap(STARTER_VILLAGE_PATH)
        self.player = Player()
        self.renderer = Renderer(DUNGEON_PATH)
        self.rooms = MapGenerator(self.player)
        self.camera = Camera(
            SCREEN_WIDTH, SCREEN_HEIGHT,
            self.tilemap.width * self.tilemap.tilewidth,
            self.tilemap.height * self.tilemap.tileheight,
            zoom=ZOOM_LEVEL
        )
        self.location_manager = LocationManager(self.player, self.camera)

    def run(self):
        while self.running:
            self._handle_events()
            self._update_game_state()
            self._render_frame()
            self.clock.tick(FPS)
        self.quit()
        
    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            elif event.type == KEYDOWN:
                self._handle_keydown(event)
    
    def _handle_keydown(self, event):
        key_handlers = {
            K_F1: lambda: setattr(self, 'debug_mode', not self.debug_mode),
            K_ESCAPE: lambda: setattr(self, 'running', False),
            K_e: self._handle_transition_key
        }
        
        if event.key in key_handlers:
            key_handlers[event.key]()
    
    def _handle_transition_key(self):
        if self.player.can_transition:
            self._initiate_transition()
        elif self.show_stair_prompt:
            self._initiate_transition()

    def _update_game_state(self):
        current_time = pygame.time.get_ticks()
        dt = (current_time - self.last_time) / 1000.0
        self.last_time = current_time

        # Pass enemies to player
        self.player.enemies = self.enemies
        
        self._update_player(dt)
        
        if self.player.health <= 0:
            self._respawn_player_in_village()
            return

        self._update_camera()
        self._check_transitions()
        self._check_stairs()
        
        if self.location_manager.state == GameState.DUNGEON:
            for enemy in self.enemies:
                if not enemy.is_dead:
                    enemy.update(dt, self.player, self.dungeon_collision_rects)
            self.enemies = [enemy for enemy in self.enemies if not enemy.is_dead]


    def _update_player(self, dt):
        collision_rects = (
            self.tilemap.collision_rects 
            if self.location_manager.state == GameState.VILLAGE 
            else self.dungeon_collision_rects
        )
        spike_tiles = self.new_map if self.location_manager.state == GameState.DUNGEON else None
        self.player.update(collision_rects, spike_tiles)
        
        if self.location_manager.state == GameState.DUNGEON:
            self.renderer.update(dt, self.player.rect, self.new_map)
        
    def _update_camera(self):
        self.camera.update(self.player)

    def _check_transitions(self):
        self.player.check_transitions(self.tilemap.transition_areas)
        self.show_transition_prompt = (
            self.player.can_transition and 
            self.location_manager.state == GameState.VILLAGE
        )

    def _check_stairs(self):
        self.show_stair_prompt = False
        if (self.location_manager.state == GameState.DUNGEON and 
            self.new_map and 
            self._is_player_on_stairs()):
            self.show_stair_prompt = True

    def _is_player_on_stairs(self):
        """Check if player is sufficiently over a stair tile (at least 20% overlap)"""
        for y, row in enumerate(self.new_map):
            for x, tile in enumerate(row):
                if tile == "stairs_down":
                    stair_rect = pygame.Rect(
                        x * TILE_SIZE,
                        y * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )
                    
                    # Calculate the intersection between player hitbox and stair tile
                    overlap = self.player.rect.clip(stair_rect)
                    
                    if overlap.width > 0 and overlap.height > 0:
                        # Calculate overlap area and player area
                        overlap_area = overlap.width * overlap.height
                        player_area = self.player.rect.width * self.player.rect.height
                        
                        # Calculate percentage of player hitbox that overlaps with stair tile
                        overlap_percentage = overlap_area / player_area
                        
                        return overlap_percentage >= STAIR_TRANSITION_THRESHOLD
        return False

    def _render_frame(self):
        self.screen.fill(FILL_COLOR)
        
        if self.location_manager.state == GameState.VILLAGE:
            self._render_village()
        elif self.location_manager.state == GameState.DUNGEON:
            self._render_dungeon()
        
        self._render_ui()
        pygame.display.flip()

    def _render_village(self):
        self.tilemap.draw(self.screen, self.camera, self.debug_mode)
        player_rect = self.camera.apply(self.player.rect)
        self.player.draw(self.screen, player_rect, self.debug_mode)

    def _render_dungeon(self):
        self.renderer.render(self.screen, self.new_map, self.camera)
        player_rect = self.camera.apply(self.player.rect)
        self.player.draw(self.screen, player_rect, self.debug_mode)
                # Draw enemies
        for enemy in self.enemies:
            enemy_rect = self.camera.apply(enemy.rect)
            enemy.draw(self.screen, self.camera, self.debug_mode)
            
        if self.debug_mode:
            self._render_debug_overlay()

    def _render_debug_overlay(self):
        self.debug_renderer.highlight_collisions(
            self.screen, self.camera, self.dungeon_collision_rects
        )
        self.debug_renderer.highlight_special_tiles(
            self.screen, self.camera, self.new_map
        )

    def _render_ui(self):
        if self.show_transition_prompt:
            self.prompt_renderer.render_transition_prompt(
                self.screen, self.player.transition_type
            )
        if self.show_stair_prompt:
            self.prompt_renderer.render_stair_prompt(self.screen)
        if self.debug_mode:
            self._render_debug_info()

    def _render_debug_info(self):
        self.debug_renderer.render_debug_info(
            self.screen,
            self.clock.get_fps(),
            (self.player.x, self.player.y),
            self.location_manager.state.name
        )

    def _initiate_transition(self):
        if self.location_manager.state == GameState.VILLAGE:
            self._transition_to_dungeon()
        elif self.location_manager.state == GameState.DUNGEON:
            self._descend_dungeon()

    def _transition_to_dungeon(self):
        self.location_manager.transition_to(GameState.DUNGEON)
        self._generate_dungeon_map()
        self._setup_dungeon_collisions()
        self._reset_camera()
        self.current_floor += 1

    def _descend_dungeon(self):
        self.location_manager.transition_to(GameState.DUNGEON)
        self._generate_dungeon_map()
        self._setup_dungeon_collisions()
        self._reset_camera()

    def _generate_dungeon_map(self):
        self.new_map, self.enemies = self.rooms.swap_map("random")

    def _setup_dungeon_collisions(self):
        self.dungeon_collision_rects = []
        for y, row in enumerate(self.new_map):
            for x, tile in enumerate(row):
                if tile and "wall" in tile or tile is None:
                    if tile in COLLISIONS or tile is None:
                        self.dungeon_collision_rects.append((
                            tile, 
                            pygame.Rect(
                                x * TILE_SIZE,
                                y * TILE_SIZE,
                                TILE_SIZE,
                                TILE_SIZE
                            )
                        ))

    def _reset_camera(self):
        dungeon_width = len(self.new_map[0]) * TILE_SIZE
        dungeon_height = len(self.new_map) * TILE_SIZE
        self.camera.reset_for_new_map(dungeon_width, dungeon_height)
        self.player.rect = pygame.Rect(
            self.player.x,
            self.player.y,
            PLAYER_WIDTH,
            PLAYER_HEIGHT
        )
        self.camera.update(self.player)
        
    def _respawn_player_in_village(self):
        self.player.respawn()
        self.tilemap = TileMap(STARTER_VILLAGE_PATH)
        self.location_manager.transition_to(GameState.VILLAGE)
        self.camera.reset_for_new_map(
            self.tilemap.width * self.tilemap.tilewidth,
            self.tilemap.height * self.tilemap.tileheight
        )
        self.player.rect = pygame.Rect(
            self.player.x + self.player.hitbox_x_offset,
            self.player.y + self.player.hitbox_y_offset,
            self.player.hitbox_width,
            self.player.hitbox_height
        )
        self.camera.update(self.player)

    def quit(self):
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    Game().run()