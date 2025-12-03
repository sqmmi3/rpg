import pygame
from core.constants import *

class Camera:
    def __init__(self, screen_width, screen_height, map_width, map_height, zoom=ZOOM_LEVEL):
        self.offset = pygame.Vector2(0, 0)
        self.base_width = screen_width
        self.base_height = screen_height
        self.map_width = map_width
        self.map_height = map_height
        self.zoom = zoom
        self.target_zoom = zoom
        self.zoom_speed = ZOOM_SPEED
        self.update_viewport()

    def update_viewport(self):
        """Update viewport dimensions based on current zoom"""
        self.view_width = int(self.base_width / self.zoom)
        self.view_height = int(self.base_height / self.zoom)

    def update(self, target):
        if abs(self.zoom - self.target_zoom) > 0.01:
            self.zoom += (self.target_zoom - self.zoom) * self.zoom_speed
            self.update_viewport()
        
        self.offset.x = target.rect.centerx - self.view_width // 2
        self.offset.y = target.rect.centery - self.view_height // 2
        
        # Clamp to map boundaries
        self.offset.x = max(0, min(self.offset.x, self.map_width - self.view_width))
        self.offset.y = max(0, min(self.offset.y, self.map_height - self.view_height))

    def apply(self, rect):
        zoomed_x = (rect.x - self.offset.x) * self.zoom
        zoomed_y = (rect.y - self.offset.y) * self.zoom
        zoomed_width = rect.width * self.zoom
        zoomed_height = rect.height * self.zoom
        return pygame.Rect(zoomed_x, zoomed_y, zoomed_width, zoomed_height)

    def apply_pos(self, pos):
        return ((pos[0] - self.offset.x) * self.zoom, 
                (pos[1] - self.offset.y) * self.zoom)

    def get_visible_rect(self):
        """Return the visible area in world coordinates"""
        return pygame.Rect(
            self.offset.x,
            self.offset.y,
            self.view_width,
            self.view_height
        )

    def is_visible(self, rect):
        """Check if a rectangle is visible in the viewport"""
        visible_rect = self.get_visible_rect()
        return rect.colliderect(visible_rect)
    # def reset_for_new_map(self, map_width, map_height):
    #     """Reset camera for a new map"""
    #     self.map_width = map_width
    #     self.map_height = map_height
    #     self.offset = pygame.Vector2(0, 0)
    #     self.update_viewport()
        
        
    def reset_for_new_map(self, map_width, map_height):
        self.map_width = map_width
        self.map_height = map_height
        self.zoom = ZOOM_LEVEL
        self.target_zoom = ZOOM_LEVEL
        self.offset = pygame.Vector2(0, 0)  
        self.update_viewport()