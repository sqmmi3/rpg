import pygame
from core.constants import *

class Animation:
    def __init__(self, spritesheet, frame_count, state):
        self.spritesheet = spritesheet
        self.frame_count = frame_count
        self.state = state
        self.frames = self._load_frames()
        self.current_frame = 0
        self.animation_speed = ANIMATION_SPEEDS[state]
        self.last_update = pygame.time.get_ticks()
        
    def _load_frames(self):
        frames = []
        for i in range(self.frame_count):
            frame_rect = pygame.Rect(
                i * CHARACTER_SPRITE_SIZE[0],
                0,
                CHARACTER_SPRITE_SIZE[0],
                CHARACTER_SPRITE_SIZE[1]
            )
            frame = self.spritesheet.subsurface(frame_rect)
            frames.append(frame)
        return frames
        
    def update(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > 1000 / self.animation_speed:
            self.last_update = now
            self.current_frame = (self.current_frame + 1) % len(self.frames)
        
    def get_current_frame(self):
        return self.frames[self.current_frame]