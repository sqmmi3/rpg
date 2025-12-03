import pygame
from core.constants import *

class DebugRenderer:
    def __init__(self, font_name=DEBUG_FONT, font_size=DEBUG_FONT_SIZE):
        self.font = pygame.font.SysFont(font_name, font_size)
        
    def render_debug_info(self, surface, fps, player_pos, location):
        # Render the text surfaces
        debug_text = self.font.render("DEBUG MODE", True, DEBUG_HIGHLIGHT_TXT)
        fps_text = self.font.render(f"FPS: {int(fps)}", True, DEBUG_COLOR)
        pos_text = self.font.render(
            f"Player Position: ({player_pos[0]:.1f}, {player_pos[1]:.1f})", 
            True, DEBUG_COLOR
        )
        location_text = self.font.render(
            f"Current Location: {location}", 
            True, DEBUG_COLOR
        )

        # Calculate total height of all debug lines
        spacing = 5
        text_surfaces = [debug_text, fps_text, pos_text, location_text]
        total_height = sum(text.get_height() + spacing for text in text_surfaces) - spacing

        # Start drawing from bottom right, padding a bit
        padding = 10
        start_y = surface.get_height() - total_height - padding

        for text_surface in text_surfaces:
            x = surface.get_width() - text_surface.get_width() - padding
            surface.blit(text_surface, (x, start_y))
            start_y += text_surface.get_height() + spacing

        
    def highlight_collisions(self, surface, camera, collisions):
        for collision in collisions:
            rect = collision[1] if isinstance(collision, (tuple, list)) else collision
            debug_rect = camera.apply(rect)
            pygame.draw.rect(surface, DEBUG_HIGHLIGHT_COLLISIONS, debug_rect, 1)
            
    def highlight_special_tiles(self, surface, camera, tilemap):
        for y, row in enumerate(tilemap):
            for x, tile in enumerate(row):
                if tile == "stairs_down":
                    self._draw_tile_highlight(surface, camera, x, y, DEBUG_HIGHLIGHT_STAIRS)
                elif "spike" in str(tile):
                    self._draw_tile_highlight(surface, camera, x, y, DEBUG_HIGHLIGHT_SPIKES)
    
    def _draw_tile_highlight(self, surface, camera, x, y, color):
        tile_rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        debug_rect = camera.apply(tile_rect)
        pygame.draw.rect(surface, color, debug_rect, 2)