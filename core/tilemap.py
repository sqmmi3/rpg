import pygame
from pytmx.util_pygame import load_pygame
from core.constants import *

class TileMap:
    def __init__(self, filename):
        self.tmx_data = load_pygame(filename)
        self.width = self.tmx_data.width
        self.height = self.tmx_data.height
        self.tilewidth = self.tmx_data.tilewidth
        self.tileheight = self.tmx_data.tileheight
        
        self.collision_rects = []
        self._load_collision_rects() 
        
        self.transition_areas = []
        self._load_transitions()
        
        self.tile_cache = {}

    def _load_collision_rects(self):
        for layer in self.tmx_data.layers:
            if layer.properties.get("collidable"):
                for obj in layer:
                    self.collision_rects.append(
                        ("collision", pygame.Rect(obj.x, obj.y, obj.width, obj.height))
                    )
                    
    def _load_transitions(self):
        """Load all transition areas"""
        for layer in self.tmx_data.layers:
            if hasattr(layer, 'properties') and ( len(layer.properties) > 0 ) and (
                layer.properties.get("enter_cave") or
                layer.properties.get("enter_shop1") or
                layer.properties.get("enter_shop2") or
                layer.properties.get("enter_inn")
            ):
                for obj in layer:
                    self.transition_areas.append( (layer.name, pygame.Rect(obj.x, obj.y, obj.width, obj.height)) )
    
    def _get_scaled_tile(self, tile, zoom):
        key = (id(tile), zoom)
        if key not in self.tile_cache:
            size = (int(self.tilewidth * zoom), int(self.tileheight * zoom))
            self.tile_cache[key] = pygame.transform.scale(tile, size)
        return self.tile_cache[key]

    def _get_tile_gid(self, layer, x, y):
        """Safe method to get tile GID from different layer types"""
        if hasattr(layer, 'data'):
            # Handle infinite maps
            if hasattr(layer.data, 'get'):
                return layer.data.get((x, y), 0)
            # Handle regular array-based maps
            elif y < len(layer.data) and x < len(layer.data[y]):
                return layer.data[y][x]
            return 0
        elif hasattr(layer, 'tiledgidmap'):
            return layer.tiledgidmap.get((x, y), 0)
        return 0

    def draw(self, surface, camera, debug=False):
        visible_rect = camera.get_visible_rect()
        
        # Calculate tile range to render (with margin)
        start_x = max(0, int(visible_rect.left // self.tilewidth) - RENDER_MARGIN)
        end_x = min(self.width - 1, int(visible_rect.right // self.tilewidth) + RENDER_MARGIN)
        start_y = max(0, int(visible_rect.top // self.tileheight) - RENDER_MARGIN)
        end_y = min(self.height - 1, int(visible_rect.bottom // self.tileheight) + RENDER_MARGIN)

        # Draw only visible tiles
        for layer in self.tmx_data.visible_layers:
            if hasattr(layer, 'tiles'):
                for x in range(start_x, end_x + 1):
                    for y in range(start_y, end_y + 1):
                        gid = self._get_tile_gid(layer, x, y)
                        if gid:
                            tile = self.tmx_data.get_tile_image_by_gid(gid)
                            if tile:
                                world_pos = (x * self.tilewidth, y * self.tileheight)
                                screen_pos = camera.apply_pos(world_pos)
                                scaled_tile = self._get_scaled_tile(tile, camera.zoom)
                                surface.blit(scaled_tile, screen_pos)

        # Draw visible collision boxes
        if debug:
            for rect in self.collision_rects:
                if camera.is_visible(rect[1]):
                    pygame.draw.rect(surface, DEBUG_HIGHLIGHT_COLLISIONS, camera.apply(rect[1]), 2)
            for rect in self.transition_areas:
                if camera.is_visible(rect[1]):
                    if rect[0] == "enter_cave":
                        pygame.draw.rect(surface, DEBUG_HIGHLIGHT_CAVE_ENTENCE, camera.apply(rect[1]), 2)
                    elif rect[0] == "enter_shop1":
                        pygame.draw.rect(surface, DEBUG_HIGHLIGHT_SHOP1_ENTENCE, camera.apply(rect[1]), 2)
                    elif rect[0] == "enter_shop2":
                        pygame.draw.rect(surface, DEBUG_HIGHLIGHT_SHOP2_ENTENCE, camera.apply(rect[1]), 2)
                    elif rect[0] == "enter_inn":
                        pygame.draw.rect(surface, DEBUG_HIGHLIGHT_INN_ENTENCE, camera.apply(rect[1]), 2)
                        