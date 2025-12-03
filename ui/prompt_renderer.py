import pygame
from core.constants import *

class PromptRenderer:
    def __init__(self):
        self.font = pygame.font.SysFont(DEBUG_FONT, DEBUG_FONT_SIZE)
        
    def render_transition_prompt(self, surface, transition_type):
        text_map = {
            CAVE: TRANSITION_CAVE_TEXT,
            ITEM_SHOP: TRANSITION_SHOP1_TEXT,
            WEAPON_SHOP: TRANSITION_SHOP2_TEXT,
            INN: TRANSITION_INN_TEXT
        }
        
        text = text_map.get(transition_type)
        if not text:
            return
            
        display_text = self.font.render(text, True, TRANSITION_TEXT_COLOR)
        self._render_text_with_background(surface, display_text)
        
    def render_stair_prompt(self, surface):
        prompt = self.font.render(TRANSITION_STAIR_TEXT, True, TRANSITION_TEXT_COLOR)
        self._render_text_with_background(surface, prompt)
        
    def _render_text_with_background(self, surface, text_surface):
        text_rect = text_surface.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        bg_rect = pygame.Rect(
            text_rect.x - 20, 
            text_rect.y - 10,
            text_rect.width + 40,
            text_rect.height + 20
        )
        
        s = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
        s.fill(TRANSITION_TEXT_BACKGROUND)
        surface.blit(s, bg_rect)
        surface.blit(text_surface, text_rect)