import pygame
import random
import sys
import os

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (34, 139, 34)
ORANGE = (255, 140, 0)
GOLD = (255, 215, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
RED = (220, 20, 60)
BLUE = (30, 144, 255)
BROWN = (139, 69, 19)

# Game states
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_LEVEL_COMPLETE = "level_complete"
STATE_GAME_OVER = "game_over"
STATE_VICTORY = "victory"

# Get resource path for PyInstaller
def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)

# Load images
def load_image(filename, width, height):
    """Load and scale an image"""
    try:
        # Use resource_path to find the image
        image_path = resource_path(filename)
        image = pygame.image.load(image_path)
        return pygame.transform.scale(image, (width, height))
    except Exception as e:
        print(f"Warning: Could not load {filename}: {e}")
        return None


class Rabbit:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 50
        self.base_width = 40
        self.base_height = 50
        self.vel_x = 0
        self.vel_y = 0
        self.image = load_image("Rabbit.png", self.width, self.height)
        self.flip = False  # Track direction for flipping
        self.speed = 5
        self.jump_power = 15
        self.gravity = 0.8
        self.on_ground = False
        self.size_multiplier = 1.0
        
    def move(self, keys):
        # Horizontal movement
        if keys[pygame.K_LEFT]:
            self.vel_x = -self.speed
            self.flip = True  # Face left
        elif keys[pygame.K_RIGHT]:
            self.vel_x = self.speed
            self.flip = False  # Face right
        else:
            self.vel_x = 0
            
        self.x += self.vel_x
        
        # Keep within screen bounds
        if self.x < 0:
            self.x = 0
        elif self.x + self.width > SCREEN_WIDTH:
            self.x = SCREEN_WIDTH - self.width
    
    def jump(self):
        if self.on_ground:
            self.vel_y = -self.jump_power
            self.on_ground = False
    
    def update(self, hurdles, platforms):
        # Apply gravity
        self.vel_y += self.gravity
        self.y += self.vel_y
        
        # Ground collision
        ground_level = SCREEN_HEIGHT - 80
        if self.y + self.height >= ground_level:
            self.y = ground_level - self.height
            self.vel_y = 0
            self.on_ground = True
        
        # Hurdle collision
        for hurdle in hurdles:
            if self.collides_with(hurdle):
                # Landing on top of hurdle
                if self.vel_y > 0 and self.y + self.height - self.vel_y <= hurdle.y:
                    self.y = hurdle.y - self.height
                    self.vel_y = 0
                    self.on_ground = True
        
        # Platform collision
        for platform in platforms:
            if self.collides_with(platform):
                # Landing on top of platform
                if self.vel_y > 0 and self.y + self.height - self.vel_y <= platform.y:
                    self.y = platform.y - self.height
                    self.vel_y = 0
                    self.on_ground = True
    
    def grow(self):
        self.size_multiplier *= 1.2
        self.width = int(self.base_width * self.size_multiplier)
        self.height = int(self.base_height * self.size_multiplier)
        # Rescale image
        if self.image:
            self.image = load_image("Rabbit.png", self.width, self.height)
    
    def collides_with(self, obj):
        return (self.x < obj.x + obj.width and
                self.x + self.width > obj.x and
                self.y < obj.y + obj.height and
                self.y + self.height > obj.y)
    
    def draw(self, screen):
        if self.image:
            # Flip image horizontally if moving left
            img = pygame.transform.flip(self.image, self.flip, False)
            screen.blit(img, (self.x, self.y))
        else:
            # Fallback to drawing shapes
            pygame.draw.rect(screen, GREEN, (self.x, self.y, self.width, self.height))
            ear_width = self.width // 5
            ear_height = self.height // 3
            pygame.draw.rect(screen, GREEN, (self.x + self.width // 4, self.y - ear_height, ear_width, ear_height))
            pygame.draw.rect(screen, GREEN, (self.x + 3 * self.width // 4 - ear_width, self.y - ear_height, ear_width, ear_height))
            eye_size = max(3, int(5 * self.size_multiplier))
            pygame.draw.circle(screen, BLACK, (int(self.x + self.width * 0.35), int(self.y + self.height * 0.3)), eye_size)
            pygame.draw.circle(screen, BLACK, (int(self.x + self.width * 0.65), int(self.y + self.height * 0.3)), eye_size)


class Carrot:
    def __init__(self, x, y, special=False):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 30
        self.special = special
        self.image = load_image("food.png", self.width, self.height)
        self.collected = False
        
    def draw(self, screen):
        if not self.collected:
            if self.image:
                # Draw food image
                if self.special:
                    # Add a golden glow/border for special carrots
                    glow_rect = pygame.Rect(self.x - 3, self.y - 3, self.width + 6, self.height + 6)
                    pygame.draw.rect(screen, GOLD, glow_rect, 3)
                screen.blit(self.image, (self.x, self.y))
            else:
                # Fallback to drawing shapes
                if self.special:
                    pygame.draw.polygon(screen, GOLD, [
                        (self.x + self.width // 2, self.y + self.height),
                        (self.x, self.y + self.height // 3),
                        (self.x + self.width // 2, self.y),
                        (self.x + self.width, self.y + self.height // 3)
                    ])
                else:
                    pygame.draw.polygon(screen, ORANGE, [
                        (self.x + self.width // 2, self.y + self.height),
                        (self.x, self.y + self.height // 3),
                        (self.x + self.width // 2, self.y),
                        (self.x + self.width, self.y + self.height // 3)
                    ])


class Wolf:
    def __init__(self, x, y, speed, patrol_range):
        self.x = x
        self.y = y
        self.width = 60
        self.height = 50
        self.speed = speed
        self.patrol_start = x
        self.patrol_range = patrol_range
        self.image = load_image("wolf.png", self.width, self.height)
        self.direction = 1  # 1 for right, -1 for left
        
    def update(self):
        self.x += self.speed * self.direction
        
        # Reverse direction at patrol boundaries
        if self.x > self.patrol_start + self.patrol_range:
            self.direction = -1
        elif self.x < self.patrol_start - self.patrol_range:
            self.direction = 1
    
    def draw(self, screen):
        if self.image:
            # Flip wolf based on direction
            img = pygame.transform.flip(self.image, self.direction < 0, False)
            screen.blit(img, (self.x, self.y))
        else:
            # Fallback to drawing shapes
            pygame.draw.rect(screen, GRAY, (self.x, self.y, self.width, self.height))
            head_size = self.height
            pygame.draw.circle(screen, GRAY, (int(self.x + self.width), int(self.y + self.height // 2)), head_size // 2)
            ear_points_1 = [
                (self.x + self.width - 5, self.y - 5),
                (self.x + self.width - 10, self.y + 5),
                (self.x + self.width, self.y + 5)
            ]
            ear_points_2 = [
                (self.x + self.width + 10, self.y - 5),
                (self.x + self.width + 5, self.y + 5),
                (self.x + self.width + 15, self.y + 5)
            ]
            pygame.draw.polygon(screen, DARK_GRAY, ear_points_1)
            pygame.draw.polygon(screen, DARK_GRAY, ear_points_2)
            pygame.draw.circle(screen, RED, (int(self.x + self.width + 8), int(self.y + self.height // 2 - 3)), 4)
            pygame.draw.circle(screen, RED, (int(self.x + self.width + 8), int(self.y + self.height // 2 + 3)), 4)


class Hurdle:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
    def draw(self, screen):
        pygame.draw.rect(screen, BROWN, (self.x, self.y, self.width, self.height))
        # Add some texture
        for i in range(0, self.width, 10):
            pygame.draw.line(screen, DARK_GRAY, (self.x + i, self.y), (self.x + i, self.y + self.height), 2)


class Platform:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
    def draw(self, screen):
        # Main platform surface
        pygame.draw.rect(screen, (139, 90, 43), (self.x, self.y, self.width, self.height))
        # Highlight edge for 3D effect
        pygame.draw.rect(screen, (180, 120, 60), (self.x, self.y, self.width, 3))
        # Shadow edge
        pygame.draw.rect(screen, (90, 60, 30), (self.x, self.y + self.height - 3, self.width, 3))


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Carrot Collection Adventure")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        self.small_font = pygame.font.Font(None, 24)
        
        self.state = STATE_MENU
        self.current_level = 1
        self.score = 0
        self.lives = 3
        
        self.rabbit = None
        self.carrots = []
        self.wolves = []
        self.hurdles = []
        self.platforms = []
        
    def reset_level(self):
        # Create rabbit
        self.rabbit = Rabbit(100, SCREEN_HEIGHT - 130)
        
        # Level configurations
        level_config = self.get_level_config(self.current_level)
        
        # Create floating platforms first
        self.platforms = []
        num_platforms = 3 + (self.current_level // 2)  # More platforms in higher levels
        platform_spacing = SCREEN_WIDTH // (num_platforms + 1)
        
        for i in range(num_platforms):
            x = platform_spacing * (i + 1) - 40
            # Platforms at various heights
            y = SCREEN_HEIGHT - random.randint(200, 400)
            width = random.randint(80, 120)
            height = 15
            self.platforms.append(Platform(x, y, width, height))
        
        # Create carrots - ensuring ALL are reachable
        self.carrots = []
        max_jump_height = 200  # Maximum height rabbit can reach with one jump
        
        # Ground carrots (always reachable)
        for i in range(level_config['regular_carrots'] // 2):
            x = random.randint(100, SCREEN_WIDTH - 100)
            y = SCREEN_HEIGHT - random.randint(120, 150)  # On or near ground
            self.carrots.append(Carrot(x, y, False))
        
        # Platform carrots (elevated but reachable)
        for i in range(level_config['regular_carrots'] // 2):
            if self.platforms:
                # Place on a random platform
                platform = random.choice(self.platforms)
                x = platform.x + random.randint(5, max(5, platform.width - 35))
                y = platform.y - 35  # Just above platform
            else:
                # Reachable jump height from ground
                x = random.randint(100, SCREEN_WIDTH - 100)
                y = SCREEN_HEIGHT - random.randint(150, 200)
            self.carrots.append(Carrot(x, y, False))
        
        # Special carrots - on platforms for challenge
        for i in range(level_config['special_carrots']):
            if self.platforms:
                # Always place on platforms
                platform = random.choice(self.platforms)
                x = platform.x + random.randint(5, max(5, platform.width - 35))
                y = platform.y - 35
            else:
                # Reachable from ground
                x = random.randint(100, SCREEN_WIDTH - 100)
                y = SCREEN_HEIGHT - random.randint(150, 180)
            self.carrots.append(Carrot(x, y, True))
        
        # Create wolves
        self.wolves = []
        wolf_spacing = SCREEN_WIDTH // (level_config['wolves'] + 1)
        for i in range(level_config['wolves']):
            x = wolf_spacing * (i + 1)
            y = SCREEN_HEIGHT - 130  # Adjusted for new wolf height
            speed = 1 + (self.current_level * 0.3)
            patrol_range = 100 + (self.current_level * 10)
            self.wolves.append(Wolf(x, y, speed, patrol_range))
        
        # Create hurdles
        self.hurdles = []
        hurdle_spacing = SCREEN_WIDTH // (level_config['hurdles'] + 1)
        for i in range(level_config['hurdles']):
            x = hurdle_spacing * (i + 1) - 20
            height = random.randint(40, 80)
            y = SCREEN_HEIGHT - 80 - height
            self.hurdles.append(Hurdle(x, y, 40, height))
    
    def get_level_config(self, level):
        # Progressive difficulty
        return {
            'regular_carrots': 15 + (level - 1) * 2,
            'special_carrots': 2 + (level - 1) // 3,
            'wolves': min(1 + (level - 1) // 2, 5),
            'hurdles': 2 + (level - 1),
            'carrots_needed': 10 + (level - 1) * 2
        }
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.state == STATE_MENU:
                    if event.key == pygame.K_RETURN:
                        self.state = STATE_PLAYING
                        self.reset_level()
                elif self.state == STATE_PLAYING:
                    if event.key == pygame.K_SPACE:
                        self.rabbit.jump()
                    elif event.key == pygame.K_ESCAPE:
                        self.state = STATE_MENU
                elif self.state == STATE_LEVEL_COMPLETE:
                    if event.key == pygame.K_RETURN:
                        self.current_level += 1
                        if self.current_level > 10:
                            self.state = STATE_VICTORY
                        else:
                            self.state = STATE_PLAYING
                            self.reset_level()
                elif self.state == STATE_GAME_OVER or self.state == STATE_VICTORY:
                    if event.key == pygame.K_RETURN:
                        self.current_level = 1
                        self.score = 0
                        self.lives = 3
                        self.state = STATE_MENU
        
        return True
    
    def update(self):
        if self.state == STATE_PLAYING:
            keys = pygame.key.get_pressed()
            self.rabbit.move(keys)
            self.rabbit.update(self.hurdles, self.platforms)
            
            # Update wolves
            for wolf in self.wolves:
                wolf.update()
            
            # Check carrot collection
            carrots_collected = 0
            for carrot in self.carrots:
                if not carrot.collected and self.rabbit.collides_with(carrot):
                    carrot.collected = True
                    carrots_collected += 1
                    if carrot.special:
                        self.score += 25
                        self.rabbit.grow()
                    else:
                        self.score += 10
            
            # Check wolf collision
            for wolf in self.wolves:
                if self.rabbit.collides_with(wolf):
                    # If rabbit is jumping (in air) and coming from above, safe
                    if not self.rabbit.on_ground and self.rabbit.vel_y > 0 and self.rabbit.y < wolf.y:
                        # Successfully jumped over
                        pass
                    else:
                        # Caught by wolf - lose life
                        self.lives -= 1
                        if self.lives <= 0:
                            self.state = STATE_GAME_OVER
                        else:
                            # Respawn at start
                            self.rabbit.x = 100
                            self.rabbit.y = SCREEN_HEIGHT - 130
                            self.rabbit.vel_y = 0
            
            # Check level completion
            level_config = self.get_level_config(self.current_level)
            collected_count = sum(1 for c in self.carrots if c.collected)
            if collected_count >= level_config['carrots_needed']:
                self.state = STATE_LEVEL_COMPLETE
    
    def draw(self):
        self.screen.fill(BLUE)
        
        # Draw ground
        pygame.draw.rect(self.screen, GREEN, (0, SCREEN_HEIGHT - 80, SCREEN_WIDTH, 80))
        
        if self.state == STATE_MENU:
            self.draw_menu()
        elif self.state == STATE_PLAYING:
            self.draw_game()
        elif self.state == STATE_LEVEL_COMPLETE:
            self.draw_level_complete()
        elif self.state == STATE_GAME_OVER:
            self.draw_game_over()
        elif self.state == STATE_VICTORY:
            self.draw_victory()
        
        pygame.display.flip()
    
    def draw_menu(self):
        title = self.big_font.render("Carrot Collection", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)
        
        subtitle = self.big_font.render("Adventure", True, GOLD)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 220))
        self.screen.blit(subtitle, subtitle_rect)
        
        instructions = [
            "Help the rabbit collect carrots!",
            "",
            "Controls:",
            "← → Arrow Keys - Move",
            "SPACE - Jump",
            "",
            "• Collect carrots to score points",
            "• Golden carrots make you grow bigger!",
            "• Jump over wolves to escape",
            "• Complete all 10 levels to win!",
            "",
            "Press ENTER to Start"
        ]
        
        y_offset = 280
        for line in instructions:
            text = self.small_font.render(line, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 30
    
    def draw_game(self):
        # Draw platforms
        for platform in self.platforms:
            platform.draw(self.screen)
        
        # Draw hurdles
        for hurdle in self.hurdles:
            hurdle.draw(self.screen)
        
        # Draw carrots
        for carrot in self.carrots:
            carrot.draw(self.screen)
        
        # Draw wolves
        for wolf in self.wolves:
            wolf.draw(self.screen)
        
        # Draw rabbit
        self.rabbit.draw(self.screen)
        
        # Draw HUD
        self.draw_hud()
    
    def draw_hud(self):
        # Score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # Level
        level_text = self.font.render(f"Level: {self.current_level}/10", True, WHITE)
        self.screen.blit(level_text, (SCREEN_WIDTH - 200, 10))
        
        # Lives
        lives_text = self.font.render(f"Lives: {'❤️' * self.lives}", True, WHITE)
        self.screen.blit(lives_text, (10, 50))
        
        # Carrots collected
        level_config = self.get_level_config(self.current_level)
        collected = sum(1 for c in self.carrots if c.collected)
        carrot_text = self.small_font.render(f"Carrots: {collected}/{level_config['carrots_needed']}", True, WHITE)
        self.screen.blit(carrot_text, (SCREEN_WIDTH - 200, 50))
    
    def draw_level_complete(self):
        self.draw_game()  # Show game state in background
        
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Level complete message
        title = self.big_font.render("Level Complete!", True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(title, title_rect)
        
        # Score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(score_text, score_rect)
        
        # Continue instruction
        continue_text = self.small_font.render("Press ENTER for next level", True, WHITE)
        continue_rect = continue_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
        self.screen.blit(continue_text, continue_rect)
    
    def draw_game_over(self):
        title = self.big_font.render("Game Over!", True, RED)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(title, title_rect)
        
        score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(score_text, score_rect)
        
        level_text = self.font.render(f"Reached Level: {self.current_level}", True, WHITE)
        level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        self.screen.blit(level_text, level_rect)
        
        continue_text = self.small_font.render("Press ENTER to return to menu", True, WHITE)
        continue_rect = continue_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 130))
        self.screen.blit(continue_text, continue_rect)
    
    def draw_victory(self):
        # Colorful victory screen
        colors = [RED, ORANGE, GOLD, GREEN, BLUE]
        for i, color in enumerate(colors):
            pygame.draw.rect(self.screen, color, (0, i * SCREEN_HEIGHT // 5, SCREEN_WIDTH, SCREEN_HEIGHT // 5))
        
        title = self.big_font.render("🎉 VICTORY! 🎉", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        
        # Draw text shadow
        shadow = self.big_font.render("🎉 VICTORY! 🎉", True, BLACK)
        shadow_rect = shadow.get_rect(center=(SCREEN_WIDTH // 2 + 3, SCREEN_HEIGHT // 2 - 77))
        self.screen.blit(shadow, shadow_rect)
        self.screen.blit(title, title_rect)
        
        subtitle = self.font.render("You completed all 10 levels!", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(subtitle, subtitle_rect)
        
        score_text = self.big_font.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        shadow_score = self.big_font.render(f"Final Score: {self.score}", True, BLACK)
        shadow_score_rect = shadow_score.get_rect(center=(SCREEN_WIDTH // 2 + 3, SCREEN_HEIGHT // 2 + 73))
        self.screen.blit(shadow_score, shadow_score_rect)
        self.screen.blit(score_text, score_rect)
        
        continue_text = self.small_font.render("Press ENTER to play again", True, WHITE)
        continue_rect = continue_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 140))
        self.screen.blit(continue_text, continue_rect)
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
