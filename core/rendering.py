import pygame
import os
import random
import numpy as np
from core.constants import *
from core.spikes import SpikeManager

class Renderer:
    def __init__(self, tile_folder="assets/img/dungeon/tiles"):
        self.tile_folder = tile_folder
        self.tile_images = {}
        self.TILE_SIZE = TILE_SIZE
        self.spike_manager = SpikeManager()
        self.load_tiles()
        
    def load_tiles(self):
        # Automatically load all .png files in the folder into the dictionary
        for filename in os.listdir(self.tile_folder):
            if filename.endswith(".png"):
                name = filename[:-4]
                path = os.path.join(self.tile_folder, filename)
                self.tile_images[name] = pygame.image.load(path).convert_alpha()

    def render(self, surface, tilemap, camera=None):
        """Render tiles with camera transformation"""
        for y, row in enumerate(tilemap):
            for x, tile_name in enumerate(row):
                tile_image = self.tile_images.get(tile_name)
                if not tile_name:
                    continue
                # Handle spike animation
                if "spike" in tile_name:
                    frame = self.spike_manager.get_spike_frame(x, y)
                    tile_image = self.tile_images.get(frame)
                else:
                    tile_image = self.tile_images.get(tile_name)
                    
        
                if tile_image:
                    if camera:
                        screen_x = (x * TILE_SIZE - camera.offset.x) * camera.zoom
                        screen_y = (y * TILE_SIZE - camera.offset.y) * camera.zoom
                        if (screen_x + TILE_SIZE * camera.zoom > 0 and 
                            screen_y + TILE_SIZE * camera.zoom > 0 and
                            screen_x < camera.base_width and 
                            screen_y < camera.base_height):
                            surface.blit(tile_image, (screen_x, screen_y))
                    else:
                        surface.blit(tile_image, (x * TILE_SIZE, y * TILE_SIZE))
    
    def find_valid_player_pos(self, tilemap, player_pos):
        while True:
            random_x = random.randint(0, len(tilemap[0]) - 1)
            random_y = random.randint(0, len(tilemap) - 1)
            if tilemap[random_y][random_x].__contains__("floor"):
                return random_x*64, random_y*64
            
    def update(self, dt, player_rect, dungeon_map):
        self.spike_manager.update(dt, player_rect, dungeon_map)