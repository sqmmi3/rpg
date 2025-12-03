from enum import Enum, auto
from core.constants import *

class GameState(Enum):
    VILLAGE = auto()
    DUNGEON = auto()
    TRANSITION = auto()

class LocationManager:
    def __init__(self, player, camera):
        self.state = GameState.VILLAGE
        self.player = player
        self.camera = camera
        self.cave_level = 0
        self.next_cave_level = 1
        
    def transition_to(self, new_state):
        if self.state == GameState.VILLAGE and new_state == GameState.DUNGEON:
            self._enter_dungeon()
        elif self.state == GameState.DUNGEON and new_state == GameState.DUNGEON:
            self._descend_dungeon()
        self.state = new_state
        
    def _enter_dungeon(self):
        self.cave_level = 1
        self._setup_dungeon()
        
    def _descend_dungeon(self):
        self.cave_level += 1
        self._setup_dungeon()
        
    def _setup_dungeon(self):
        # This would be called from Game class with appropriate parameters
        pass