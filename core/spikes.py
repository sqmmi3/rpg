import pygame
from core.constants import *
class SpikeManager:
    def __init__(self):
        self.active_spikes = {}  # {(x,y): [current_frame, time_since_last, is_playing]}
        
    def update(self, dt, player_rect, dungeon_map):
        # First check for new spike collisions
        for y, row in enumerate(dungeon_map):
            for x, tile in enumerate(row):
                if tile and "spike" in tile:
                    spike_rect = pygame.Rect(
                        x * TILE_SIZE,
                        y * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )
                    
                    # Check if player is on spike
                    if player_rect.colliderect(spike_rect):
                        # If not already animating or animation finished
                        if (x,y) not in self.active_spikes:
                            # New collision - start animation
                            self.active_spikes[(x,y)] = [0, 0, True]
                        else:
                            # Check if previous animation finished
                            frame, time, is_playing = self.active_spikes[(x,y)]
                            if not is_playing:
                                # Can restart animation
                                self.active_spikes[(x,y)] = [0, 0, True]
        
        # Update active animations
        for pos in list(self.active_spikes.keys()):
            frame, time, is_playing = self.active_spikes[pos]
            if is_playing:
                time += dt
                if time >= SPIKE_ANIMATION_SPEED:
                    frame += 1
                    time = 0
                    if frame >= len(SPIKE_FRAMES):
                        # Animation complete
                        self.active_spikes[pos] = [frame-1, 0, False]
                    else:
                        self.active_spikes[pos] = [frame, time, True]
                else:
                    self.active_spikes[pos] = [frame, time, True]
    
    def get_spike_frame(self, x, y):
        if (x,y) in self.active_spikes:
            frame_idx = self.active_spikes[(x,y)][0]
            return SPIKE_FRAMES[frame_idx]
        return "spike0"  # Default frame