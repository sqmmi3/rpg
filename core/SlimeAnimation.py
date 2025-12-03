import pygame

class SlimeAnimation:
    def __init__(self, sprite_sheet_path, frame_width, frame_height, frame_count, animations):
        self.sprite_sheet = pygame.image.load(sprite_sheet_path)
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.frame_count = frame_count
        self.animations = animations  # Dictionary of animation names and their frame ranges
        self.current_frame_index = 0
        self.current_animation = 'idle'  # Default animation is 'idle'

        # Extract frames from the sprite sheet
        self.frames = self._extract_frames()

    def _extract_frames(self):
        frames = []
        for row in range(self.frame_count // 1):  # Assuming there are 4 rows of frames (adjust as needed)
            for col in range(5):  # 4 frames per row (adjust as needed)
                frame = self.sprite_sheet.subsurface(
                    col * self.frame_width, row * self.frame_height, self.frame_width, self.frame_height
                )
                frames.append(frame)
        return frames

    def set_animation(self, animation_name):
        if animation_name in self.animations:
            self.current_animation = animation_name
            self.current_frame_index = 0  # Reset frame index when changing animation

    def update(self, dt):
        # Update the current frame index based on time (for animation speed)
        self.current_frame_index += 10 * dt  # Adjust speed by changing the multiplier
        if self.current_frame_index >= len(self.animations[self.current_animation]):
            self.current_frame_index = 0  # Loop back to the first frame

    def get_current_frame(self):
        # Get the current frame based on the animation
        frame_index = int(self.current_frame_index)
        frame_range = self.animations[self.current_animation]
        return self.frames[frame_range[frame_index]]

