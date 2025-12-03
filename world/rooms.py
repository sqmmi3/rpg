import random
import numpy as np
from core.constants import *
from pathfinding.finder.a_star import AStarFinder
from pathfinding.core.grid import Grid
from pathfinding.core.diagonal_movement import DiagonalMovement

from entities.enemy import Enemy

class MapGenerator:
    WALL = 0
    FLOOR = 1
    
    
    def __init__(self, player=None, camera=None):
        self.stair_tile = None
        self.current_floor_size = roomWidth * roomHeight
        self.player = player
        self.camera = camera
        self.current_floor = 1
     
    def swap_map(self, map):
        if map == "random":
            valid_map = False
            attempts = 0
            
            while not valid_map and attempts < MAX_GENERATION_ATTEMPTS:
                attempts += 1
                generated_map, origin_map = self.generate_room()
                
                floor_coords = list(zip(*np.where(origin_map == self.FLOOR)))
                if len(floor_coords) < MINIMUM_ROOM_SIZE:
                    continue
                
                floor_list = list(zip(*np.where(origin_map == self.FLOOR)))

                # GENERATE ROOMS
                if len(floor_list) >= MIN_FLOOR_TILES:
                    is_valid_tile = False
                    while not is_valid_tile:
                        self.stair_tile = random.choice(floor_list)
                        if not generated_map[self.stair_tile[0]][self.stair_tile[1]] in ["wall_right", "wall_left"]:
                            generated_map[self.stair_tile[0]][self.stair_tile[1]] = "stairs_down"
                            is_valid_tile = True
                        else:
                            continue
                else:
                    continue

                np_map = np.array(generated_map)
                spikes_pos = list(zip(*np.where(np_map == "spike")))
                
                # SELECT PLAYER SPAWN POSITION
                player_start_tile = random.choice(floor_list)

                matrix = np.array(origin_map)
                grid = Grid(matrix=matrix)
                start = grid.node(player_start_tile[1], player_start_tile[0])
                end = grid.node(self.stair_tile[1], self.stair_tile[0])

                finder = AStarFinder(diagonal_movement=DiagonalMovement.never)
                path, runs = finder.find_path(start, end, grid)

                if len(path) <= 4 or player_start_tile in spikes_pos:
                    continue
                else:
                    
                    player_x = player_start_tile[1] * TILE_SIZE
                    player_y = player_start_tile[0] * TILE_SIZE
                    
                    MAP = generated_map
                    originMap = origin_map
                    valid_map = True

        else:
            MAP = map

        SURFACE_WIDTH = PIXELS * len(MAP)
        SURFACE_HEIGHT = PIXELS * max([len(y) for y in MAP])
        
        if self.player:
            self.player.x = max(0, min(player_x, SURFACE_WIDTH - PLAYER_WIDTH))
            self.player.y = max(0, min(player_y, SURFACE_HEIGHT - PLAYER_HEIGHT))
            self.player.rect.x = self.player.x
            self.player.rect.y = self.player.y
            
        MAP = generated_map
        if valid_map:
            # Spawn enemies
            self.enemies = []
            floor_coords = [coord for coord in floor_list if coord != player_start_tile and coord != self.stair_tile]
                # Spawn 3-5 enemies per floor
            num_enemies = random.randint(3 + self.current_floor, 5 + self.current_floor)
            for _ in range(num_enemies):
                if floor_coords:
                    enemy_tile = random.choice(floor_coords)
                    floor_coords.remove(enemy_tile)  # Prevent overlapping spawns
                    enemy_x = enemy_tile[1] * TILE_SIZE
                    enemy_y = enemy_tile[0] * TILE_SIZE
                    self.enemies.append(Enemy(enemy_x, enemy_y))
        return MAP, self.enemies
            
    def generate_room(self):
        self.current_floor_size = min(
            self.current_floor_size + random.randint(MINIMUM_ROOM_SIZE_INCREASE, MAXIMUM_ROOM_SIZE_INCREASE), 
            MAX_FLOOR_TILES
        )
        
        target_floor_ratio = self.current_floor_size / (roomWidth * roomHeight)
        wall_chance = max(0.3, 0.6 - (target_floor_ratio * 0.3))
        
        
        room = [[0 for _ in range(roomWidth)] for _ in range(roomHeight)]
        shape = (roomWidth, roomHeight)

        # Initialize map with random walls/floors
        new_map = np.ones(shape)
        for i in range(shape[0]):
            for j in range(shape[1]):
                choice = random.uniform(0, 1)
                new_map[i, j] = self.WALL if choice < wall_chance else self.FLOOR

        # Ensure borders are walls
        self._set_border_walls(new_map)

        # Apply cellular automata rules
        generations = 6
        for generation in range(generations):
            new_map = self._apply_generation_rules(new_map, generation)

        # Ensure borders are walls again
        self._set_border_walls(new_map)

        # Connect all floor regions
        new_map = self._connect_floor_regions(new_map)

        originMap = new_map
        room = self._determine_tile_types(room, new_map)

        return [room, new_map]

    def _connect_floor_regions(self, map_array):
        # Find all floor regions using flood fill
        regions = []
        visited = np.zeros_like(map_array, dtype=bool)
        
        for i in range(map_array.shape[0]):
            for j in range(map_array.shape[1]):
                if map_array[i,j] == self.FLOOR and not visited[i,j]:
                    region = []
                    stack = [(i,j)]
                    
                    while stack:
                        x, y = stack.pop()
                        if visited[x,y]:
                            continue
                        visited[x,y] = True
                        region.append((x,y))
                        
                        # Check 4-way neighbors
                        for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
                            nx, ny = x+dx, y+dy
                            if (0 <= nx < map_array.shape[0] and 
                                0 <= ny < map_array.shape[1] and 
                                map_array[nx,ny] == self.FLOOR):
                                stack.append((nx,ny))
                    
                    regions.append(region)
        
        # If only one region, no need to connect
        if len(regions) <= 1:
            return map_array
        
        # Sort regions by size (largest first)
        regions.sort(key=len, reverse=True)
        main_region = regions[0]
        
        # Connect other regions to main region
        for region in regions[1:]:
            # Find closest pair of tiles between regions
            min_dist = float('inf')
            best_pair = None
            
            for (x1,y1) in main_region:
                for (x2,y2) in region:
                    dist = (x1-x2)**2 + (y1-y2)**2  # Squared distance
                    if dist < min_dist:
                        min_dist = dist
                        best_pair = ((x1,y1), (x2,y2))
            
            if best_pair:
                # Create path between regions
                (x1,y1), (x2,y2) = best_pair
                self._create_path(map_array, x1, y1, x2, y2)
        
        return map_array

    def _create_path(self, map_array, x1, y1, x2, y2):
        # Simple straight path algorithm (can be improved)
        x, y = x1, y1
        while x != x2 or y != y2:
            if x < x2:
                x += 1
            elif x > x2:
                x -= 1
            if y < y2:
                y += 1
            elif y > y2:
                y -= 1
            
            # Set to floor and ensure walls around are passable
            map_array[x,y] = self.FLOOR
            for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
                nx, ny = x+dx, y+dy
                if (0 <= nx < map_array.shape[0] and 
                    0 <= ny < map_array.shape[1] and 
                    map_array[nx,ny] == self.WALL):
                    # Make surrounding walls thinner
                    wall_count = 0
                    for dx2, dy2 in [(-1,0),(1,0),(0,-1),(0,1)]:
                        if (0 <= nx+dx2 < map_array.shape[0] and 
                            0 <= ny+dy2 < map_array.shape[1] and 
                            map_array[nx+dx2,ny+dy2] == self.WALL):
                            wall_count += 1
                    if wall_count <= 2:  # Don't remove corner walls
                        map_array[nx,ny] = self.FLOOR

    def _set_border_walls(self, map_array):
        for i in range(len(map_array)):
            for j in range(len(map_array[i])):
                if (j == 0 or j == roomWidth - 1 or 
                    i == 0 or i == roomHeight - 1):
                    map_array[i][j] = self.WALL

    def _apply_generation_rules(self, map_array, generation):
        shape = map_array.shape
        new_map = np.copy(map_array)
        
        for i in range(shape[0]):
            for j in range(shape[1]):
                submap = map_array[max(i-1, 0):min(i+2, map_array.shape[0]), 
                                 max(j-1, 0):min(j+2, map_array.shape[1])]
                wallcount_1away = len(np.where(submap.flatten() == self.WALL)[0])
                
                submap = map_array[max(i-2, 0):min(i+3, map_array.shape[0]), 
                                 max(j-2, 0):min(j+3, map_array.shape[1])]
                wallcount_2away = len(np.where(submap.flatten() == self.WALL)[0])

                if generation < 5:
                    if wallcount_1away >= 5 or wallcount_2away <= 7:
                        new_map[i][j] = self.WALL
                    else:
                        new_map[i][j] = self.FLOOR
                    if (i == 0 or j == 0 or 
                        i == shape[0]-1 or j == shape[1]-1):
                        new_map[i][j] = self.WALL 
                else:
                    if wallcount_1away >= 5:
                        new_map[i][j] = self.WALL
                    else:
                        new_map[i][j] = self.FLOOR
        return new_map

    def _get_neighbors(self, map_array, i, j):
        neighbors = {
            'top_left': map_array[i-1][j-1] if i > 0 and j > 0 else self.WALL,
            'left': map_array[i][j-1] if j > 0 else self.WALL,
            'bottom_left': map_array[i+1][j-1] if i < len(map_array)-1 and j > 0 else self.WALL,
            'top': map_array[i-1][j] if i > 0 else self.WALL,
            'bottom': map_array[i+1][j] if i < len(map_array)-1 else self.WALL,
            'top_right': map_array[i-1][j+1] if i > 0 and j < len(map_array[i])-1 else self.WALL,
            'right': map_array[i][j+1] if j < len(map_array[i])-1 else self.WALL,
            'bottom_right': map_array[i+1][j+1] if i < len(map_array)-1 and j < len(map_array[i])-1 else self.WALL
        }
        return neighbors

    def _determine_tile_types(self, room, map_array):
        for i in range(len(map_array)):
            for j in range(len(map_array[i])):
                neighbors = self._get_neighbors(map_array, i, j)
                
                if map_array[i][j] == self.WALL:
                    room[i][j] = self._determine_wall_tile(neighbors)
                else:
                    room[i][j] = self._determine_floor_tile(neighbors)
        return room

    def _determine_wall_tile(self, neighbors):
        if all(val == self.FLOOR for val in neighbors.values()):
            return "wall_single"
        elif (neighbors['top'] == self.FLOOR and neighbors['left'] == self.FLOOR and 
              neighbors['right'] == self.FLOOR and neighbors['bottom'] == self.WALL):
            return "singlewall_top_connected"
        elif (neighbors['top'] == self.FLOOR and neighbors['right'] == self.FLOOR and 
              neighbors['bottom'] == self.FLOOR and neighbors['left'] == self.WALL):
            return "singlewall_right_connected"
        elif (neighbors['top'] == self.WALL and neighbors['right'] == self.FLOOR and 
              neighbors['bottom'] == self.FLOOR and neighbors['left'] == self.FLOOR):
            return "singlewall_bottom_connected"
        elif (neighbors['top'] == self.FLOOR and neighbors['right'] == self.WALL and 
              neighbors['bottom'] == self.FLOOR and neighbors['left'] == self.FLOOR):
            return "singlewall_left_connected"
        elif (neighbors['top'] == self.WALL and neighbors['bottom'] == self.FLOOR) or (
              neighbors['top'] == self.FLOOR and neighbors['bottom'] == self.FLOOR):
            return random.choices(["frontwall_center", "frontwall_left", "frontwall_right"], weights=(80,10,10), k=1)[0]
        elif (neighbors['top'] == self.FLOOR and neighbors['right'] == self.FLOOR and 
              neighbors['bottom'] == self.WALL):
            return "wallcorner_topright"
        elif (neighbors['top'] == self.FLOOR and neighbors['left'] == self.FLOOR and 
              neighbors['bottom'] == self.WALL):
            return "wallcorner_topleft"
        elif (neighbors['top_left'] == self.FLOOR and neighbors['top'] == self.WALL and 
              neighbors['left'] == self.WALL and neighbors['bottom'] == self.WALL and 
              neighbors['right'] == self.WALL):
            return "void_connection_topleft"
        elif (neighbors['top'] == self.FLOOR and neighbors['left'] == self.WALL and 
              neighbors['right'] == self.WALL):
            return "frontwall_center"
        else:
            return None

    def _determine_floor_tile(self, neighbors):
        if (neighbors['right'] == self.WALL and neighbors['top_right'] == self.WALL and 
            neighbors['bottom_right'] == self.WALL and neighbors['bottom'] == self.WALL and 
            neighbors['bottom_left'] == self.WALL and neighbors['top'] == self.FLOOR and 
            neighbors['left'] == self.FLOOR):
            return "wallcorner_bottomright"
        elif (neighbors['left'] == self.WALL and neighbors['top_left'] == self.WALL and 
            neighbors['bottom_left'] == self.WALL and neighbors['top'] == self.FLOOR and 
            neighbors['bottom'] == self.WALL and neighbors['bottom_right'] == self.WALL and 
            neighbors['top_right'] == self.FLOOR):
            return "wallcorner_bottomleft"
        elif (neighbors['left'] == self.WALL and neighbors['top_left'] == self.WALL and 
            neighbors['bottom_left'] == self.WALL):
            return "wall_left"
        elif (neighbors['right'] == self.WALL and neighbors['top_right'] == self.WALL and 
            neighbors['bottom_right'] == self.WALL):
            return "wall_right"
        elif (neighbors['bottom'] == self.WALL and neighbors['bottom_right'] == self.WALL and 
            neighbors['bottom_left'] == self.WALL):
            return "wall_bottom"
        else:
            # 5% chance to place a spike, otherwise regular floor
            return SPIKE_TILE_NAME if random.random() < SPIKE_CHANCE else random.choice(["floor", "floor2", "floor3"])