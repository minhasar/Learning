import pygame
import time
import random
import json
import os
import sys

# --- Configuration & Assets ---
if getattr(sys, 'frozen', False):
    # If the application is run as a bundle, the PyInstaller bootloader
    # extends the sys module by a flag frozen=True and sets the app 
    # path into variable _MEIPASS'.
    SCRIPT_DIR = sys._MEIPASS
else:
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

WIDTH, HEIGHT = 800, 600
CAR_WIDTH = 60
CAR_HEIGHT = 100
OBSTACLE_SIZE = 60
FPS = 60
HIGHSCORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscores.json")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (50, 50, 50)
ROAD_GRAY = (25, 25, 25)  # Much darker road
GRASS_GREEN = (34, 139, 34)
DARK_GREEN = (0, 100, 0)
DARK_BLUE = (10, 20, 40)
RED = (220, 20, 60)

# --- Global Action Constants ---
PLAY_ACTION = "continue"
QUIT_ACTION = "quit"
STAY_ACTION = "stay"
BLUE = (30, 144, 255)
YELLOW = (255, 215, 0)
ORANGE_COL = (255, 140, 0)
SILVER = (192, 192, 192)
GREEN = (0, 200, 0)
GOLD = (255, 215, 0)
BRONZE = (205, 127, 50)

pygame.init()
win = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Nitro Rush")
clock = pygame.time.Clock()

font_sm = pygame.font.SysFont("Verdana", 20)
font_md = pygame.font.SysFont("Verdana", 30, bold=True)
font_lg = pygame.font.SysFont("Verdana", 50, bold=True)
font_logo = pygame.font.SysFont("Arial", 16, bold=True)
font_intro = pygame.font.SysFont("Verdana", 80, bold=True)
font_subtitle = pygame.font.SysFont("Verdana", 25)
font_gameover = pygame.font.SysFont("comicsansms", 40, bold=True)

# --- Car Models Data ---
CAR_MODELS = {
    "superman": {"name": "Superman", "img_name": "flying.png"}
}

# Dynamically find car images: <color>_car.png
for filename in os.listdir(SCRIPT_DIR):
    if filename.endswith("_car.png") and "_" in filename:
        color = filename.split("_")[0]
        # Capitalize for name: e.g. "black" -> "Black Speedster"
        friendly_name = f"{color.capitalize()} Speedster"
        CAR_MODELS[color] = {"name": friendly_name, "img_name": filename}

# --- Image Assets ---
CAR_IMAGES = {}
for mid, data in CAR_MODELS.items():
    img_path = os.path.join(SCRIPT_DIR, data["img_name"])
    if os.path.exists(img_path):
        try:
            raw_img = pygame.image.load(img_path).convert_alpha()
            # Remove white background
            raw_img.set_colorkey((255, 255, 255), pygame.RLEACCEL)
            
            target_w, target_h = CAR_WIDTH, CAR_HEIGHT
            if mid == "superman":
                target_w, target_h = CAR_WIDTH + 20, CAR_HEIGHT + 20
            
            scaled_img = pygame.transform.scale(raw_img, (target_w, target_h))
            CAR_IMAGES[mid] = scaled_img
        except Exception as e:
            print(f"Could not load {data['img_name']}: {e}")

SUPERMAN_IMG = CAR_IMAGES.get("superman")

# --- Level System Configuration ---
LEVEL_CONFIG = {
    1: {"speed": 7, "spawn_interval": 2.0, "max_obstacles": 3, "points_needed": 0},
    2: {"speed": 8, "spawn_interval": 1.8, "max_obstacles": 4, "points_needed": 100},
    3: {"speed": 9, "spawn_interval": 1.6, "max_obstacles": 5, "points_needed": 200},
    4: {"speed": 10, "spawn_interval": 1.4, "max_obstacles": 5, "points_needed": 400},
    5: {"speed": 11, "spawn_interval": 1.2, "max_obstacles": 6, "points_needed": 500},
    6: {"speed": 12, "spawn_interval": 1.0, "max_obstacles": 6, "points_needed": 700},
    7: {"speed": 13, "spawn_interval": 0.9, "max_obstacles": 7, "points_needed": 900},
    8: {"speed": 14, "spawn_interval": 0.8, "max_obstacles": 7, "points_needed": 1400},
    9: {"speed": 15, "spawn_interval": 0.7, "max_obstacles": 8, "points_needed": 1600},
    10: {"speed": 16, "spawn_interval": 0.6, "max_obstacles": 8, "points_needed": 1800}
}

MAX_LEVEL = 10
POINTS_PER_LEVEL = 200

# --- High Score Manager ---
class HighScoreManager:
    def __init__(self, filename):
        self.filename = filename
        self.scores = self.load_scores()

    def load_scores(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_score(self, name, score):
        self.scores.append({"name": name, "score": score})
        self.scores = sorted(self.scores, key=lambda x: x['score'], reverse=True)[:5]
        with open(self.filename, 'w') as f:
            json.dump(self.scores, f)

    def get_top_scores(self):
        return self.scores

score_manager = HighScoreManager(HIGHSCORE_FILE)

# --- Helper Drawing Functions ---

def draw_heart(surface, x, y, size, filled=True):
    """Draw a heart shape"""
    color = RED if filled else GRAY
    # Two circles for top
    pygame.draw.circle(surface, color, (x - size//4, y), size//3)
    pygame.draw.circle(surface, color, (x + size//4, y), size//3)
    # Triangle for bottom
    pygame.draw.polygon(surface, color, [
        (x - size//2, y),
        (x + size//2, y),
        (x, y + size)
    ])

def draw_trophy(surface, x, y, medal_type=1):
    """Draw trophy - 1=gold, 2=silver, 3=bronze"""
    colors = {1: GOLD, 2: SILVER, 3: BRONZE}
    color = colors.get(medal_type, GOLD)
    
    # Cup
    pygame.draw.rect(surface, color, [x, y, 20, 15], border_radius=3)
    # Handles
    pygame.draw.arc(surface, color, [x-5, y+2, 8, 10], 0, 3.14, 2)
    pygame.draw.arc(surface, color, [x+17, y+2, 8, 10], 0, 3.14, 2)
    # Base
    pygame.draw.rect(surface, color, [x+5, y+15, 10, 3])
    pygame.draw.rect(surface, color, [x+3, y+18, 14, 2])

def draw_diamond(surface, x, y):
    """Draw green diamond obstacle"""
    points = [
        (x + OBSTACLE_SIZE//2, y),  # top
        (x + OBSTACLE_SIZE, y + OBSTACLE_SIZE//2),  # right
        (x + OBSTACLE_SIZE//2, y + OBSTACLE_SIZE),  # bottom
        (x, y + OBSTACLE_SIZE//2)  # left
    ]
    pygame.draw.polygon(surface, GREEN, points)
    # Inner shine
    pygame.draw.polygon(surface, (100, 255, 100), [
        (x + OBSTACLE_SIZE//2, y + 10),
        (x + OBSTACLE_SIZE - 15, y + OBSTACLE_SIZE//2),
        (x + OBSTACLE_SIZE//2, y + OBSTACLE_SIZE - 10),
        (x + 15, y + OBSTACLE_SIZE//2)
    ])

def draw_hud(surface, score, level, speed, lives):
    """Draw a professional HUD in the top-left corner with improved clarity and padding"""
    padding = 20
    width = 240
    height = 160
    
    # Semi-transparent background with better styling
    hud_surf = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(hud_surf, (0, 0, 0, 200), (0, 0, width, height), border_radius=15)
    pygame.draw.rect(hud_surf, (255, 215, 0), (0, 0, width, height), 3, border_radius=15) # Gold border
    surface.blit(hud_surf, (20, 20))
    
    # Text info with better spacing
    y_off = 35
    info = [
        ("SCORE", str(score), (255, 255, 255)),
        ("LEVEL", str(level), (0, 255, 255)),
        ("SPEED", f"{int(speed * 10)} km/h", (0, 255, 100)),
    ]
    
    for label, val, color in info:
        lbl_surf = font_sm.render(label, True, (200, 200, 200))
        val_surf = font_md.render(val, True, color)
        
        # Label
        surface.blit(lbl_surf, (40, 20 + y_off))
        # Value (right aligned-ish)
        surface.blit(val_surf, (140, 20 + y_off - 5))
        y_off += 35
        
    # Lives as hearts at the bottom of HUD
    for i in range(5):
        draw_heart(surface, 45 + i * 35, 155, 18, filled=(i < lives))

# --- Bullet Class ---
class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 15
        self.width = 5
        self.height = 15
        self.rect = pygame.Rect(x, y, self.width, self.height)
    
    def move(self):
        self.y -= self.speed
        self.rect.y = self.y
    
    def draw(self, surface):
        # Energy blast effect
        pygame.draw.ellipse(surface, YELLOW, [self.x-2, self.y, self.width+4, self.height])
        pygame.draw.ellipse(surface, ORANGE_COL, [self.x, self.y, self.width, self.height])

# --- Graphics Functions ---

def draw_car_sports(surface, x, y, color, is_player=False):
    """Sports car - sleek and low"""
    pygame.draw.ellipse(surface, (0, 0, 0, 100), [x + 5, y + 10, CAR_WIDTH - 10, CAR_HEIGHT], 0)
    pygame.draw.rect(surface, color, [x, y + 15, CAR_WIDTH, CAR_HEIGHT - 20], border_radius=20)
    roof_color = (max(0, color[0]-50), max(0, color[1]-50), max(0, color[2]-50))
    pygame.draw.rect(surface, roof_color, [x + 10, y + 30, CAR_WIDTH - 20, CAR_HEIGHT - 55], border_radius=8)
    pygame.draw.polygon(surface, (200, 230, 255), [(x+12, y+32), (x+CAR_WIDTH-12, y+32), (x+CAR_WIDTH-16, y+42), (x+16, y+42)])
    pygame.draw.rect(surface, color, [x + 5, y + CAR_HEIGHT - 10, CAR_WIDTH - 10, 5])
    pygame.draw.rect(surface, WHITE, [x + CAR_WIDTH // 2 - 2, y + 15, 4, CAR_HEIGHT - 25])
    tire_color = (20, 20, 20)
    pygame.draw.rect(surface, tire_color, [x - 2, y + 20, 10, 15], border_radius=3)
    pygame.draw.rect(surface, tire_color, [x + CAR_WIDTH - 8, y + 20, 10, 15], border_radius=3)
    pygame.draw.rect(surface, tire_color, [x - 2, y + CAR_HEIGHT - 30, 10, 15], border_radius=3)
    pygame.draw.rect(surface, tire_color, [x + CAR_WIDTH - 8, y + CAR_HEIGHT - 30, 10, 15], border_radius=3)

def draw_car_truck(surface, x, y, color, is_player=False):
    """Truck - tall and boxy"""
    pygame.draw.ellipse(surface, (0, 0, 0, 100), [x + 5, y + 10, CAR_WIDTH - 10, CAR_HEIGHT], 0)
    pygame.draw.rect(surface, (139, 69, 19), [x + 5, y + 50, CAR_WIDTH - 10, CAR_HEIGHT - 55], border_radius=5)
    pygame.draw.rect(surface, color, [x, y + 5, CAR_WIDTH, 50], border_radius=10)
    roof_color = (max(0, color[0]-40), max(0, color[1]-40), max(0, color[2]-40))
    pygame.draw.rect(surface, roof_color, [x + 5, y, CAR_WIDTH - 10, 10], border_radius=5)
    pygame.draw.rect(surface, (200, 230, 255), [x + 10, y + 15, CAR_WIDTH - 20, 20])
    tire_color = (20, 20, 20)
    pygame.draw.rect(surface, tire_color, [x - 3, y + 15, 12, 20], border_radius=4)
    pygame.draw.rect(surface, tire_color, [x + CAR_WIDTH - 9, y + 15, 12, 20], border_radius=4)
    pygame.draw.rect(surface, tire_color, [x - 3, y + CAR_HEIGHT - 25, 12, 20], border_radius=4)
    pygame.draw.rect(surface, tire_color, [x + CAR_WIDTH - 9, y + CAR_HEIGHT - 25, 12, 20], border_radius=4)

def draw_car_sedan(surface, x, y, color, is_player=False):
    """Classic sedan shape"""
    pygame.draw.ellipse(surface, (0, 0, 0, 100), [x + 5, y + 10, CAR_WIDTH - 10, CAR_HEIGHT], 0)
    tire_color = (20, 20, 20)
    pygame.draw.rect(surface, tire_color, [x - 2, y + 10, 12, 18], border_radius=3)
    pygame.draw.rect(surface, tire_color, [x + CAR_WIDTH - 10, y + 10, 12, 18], border_radius=3)
    pygame.draw.rect(surface, tire_color, [x - 2, y + CAR_HEIGHT - 25, 12, 18], border_radius=3)
    pygame.draw.rect(surface, tire_color, [x + CAR_WIDTH - 10, y + CAR_HEIGHT - 25, 12, 18], border_radius=3)
    pygame.draw.rect(surface, color, [x, y, CAR_WIDTH, CAR_HEIGHT], border_radius=15)
    roof_color = (max(0, color[0]-40), max(0, color[1]-40), max(0, color[2]-40))
    pygame.draw.rect(surface, roof_color, [x + 8, y + 25, CAR_WIDTH - 16, CAR_HEIGHT - 45], border_radius=10)
    pygame.draw.polygon(surface, (200, 230, 255), [(x+10, y+28), (x+CAR_WIDTH-10, y+28), (x+CAR_WIDTH-14, y+40), (x+14, y+40)])
    pygame.draw.polygon(surface, (200, 230, 255), [(x+14, y+CAR_HEIGHT-35), (x+CAR_WIDTH-14, y+CAR_HEIGHT-35), (x+CAR_WIDTH-10, y+CAR_HEIGHT-22), (x+10, y+CAR_HEIGHT-22)])

def draw_car_classic(surface, x, y, color, is_player=False):
    """Vintage/classic style"""
    pygame.draw.ellipse(surface, (0, 0, 0, 100), [x + 5, y + 10, CAR_WIDTH - 10, CAR_HEIGHT], 0)
    pygame.draw.ellipse(surface, color, [x, y + 10, CAR_WIDTH, CAR_HEIGHT - 15])
    roof_color = (max(0, color[0]-40), max(0, color[1]-40), max(0, color[2]-40))
    pygame.draw.ellipse(surface, roof_color, [x + 10, y + 30, CAR_WIDTH - 20, CAR_HEIGHT - 50])
    pygame.draw.rect(surface, SILVER, [x + 5, y + 5, CAR_WIDTH - 10, 3], border_radius=2)
    pygame.draw.rect(surface, SILVER, [x + 5, y + CAR_HEIGHT - 8, CAR_WIDTH - 10, 3], border_radius=2)
    pygame.draw.circle(surface, (255, 255, 200), (x + 15, y + 10), 5)
    pygame.draw.circle(surface, (255, 255, 200), (x + CAR_WIDTH - 15, y + 10), 5)
    tire_color = (20, 20, 20)
    for ty in [25, CAR_HEIGHT - 20]:
        pygame.draw.circle(surface, tire_color, (x + 10, y + ty), 8)
        pygame.draw.circle(surface, tire_color, (x + CAR_WIDTH - 10, y + ty), 8)
        pygame.draw.circle(surface, WHITE, (x + 10, y + ty), 4)
        pygame.draw.circle(surface, WHITE, (x + CAR_WIDTH - 10, y + ty), 4)

def draw_car_police(surface, x, y, color, is_player=False):
    """Police car with markings"""
    pygame.draw.ellipse(surface, (0, 0, 0, 100), [x + 5, y + 10, CAR_WIDTH - 10, CAR_HEIGHT], 0)
    tire_color = (20, 20, 20)
    for ty in [10, CAR_HEIGHT - 25]:
        pygame.draw.rect(surface, tire_color, [x - 2, y + ty, 12, 18], border_radius=3)
        pygame.draw.rect(surface, tire_color, [x + CAR_WIDTH - 10, y + ty, 12, 18], border_radius=3)
    pygame.draw.rect(surface, BLACK, [x, y, CAR_WIDTH, CAR_HEIGHT], border_radius=15)
    pygame.draw.rect(surface, WHITE, [x, y + CAR_HEIGHT // 2 - 8, CAR_WIDTH, 16])
    pygame.draw.rect(surface, RED, [x + CAR_WIDTH // 2 - 15, y - 3, 12, 5], border_radius=2)
    pygame.draw.rect(surface, BLUE, [x + CAR_WIDTH // 2 + 3, y - 3, 12, 5], border_radius=2)
    pygame.draw.rect(surface, (100, 150, 200), [x + 10, y + 20, CAR_WIDTH - 20, 15])

def draw_car_superman(surface, x, y, color, is_player=False):
    """Superman figure - uses image if available, else fallback drawing"""
    if SUPERMAN_IMG:
        # Offset slightly for better visual alignment with hitboxes
        surface.blit(SUPERMAN_IMG, (x -5,y - 5))
        return

    # Fallback drawing (original manual drawing)
    # Cape flowing behind
    if is_player:
        cape_points = [
            (x + CAR_WIDTH//2 - 15, y + 20),
            (x - 20, y + CAR_HEIGHT + 20),
            (x + CAR_WIDTH//2 + 15, y + 20)
        ]
        pygame.draw.polygon(surface, RED, cape_points)
    
    # Body - Superman suit (blue)
    pygame.draw.ellipse(surface, BLUE, [x + CAR_WIDTH//2 - 20, y + 30, 40, 50])
    
    # ... (rest of fallback code) ...
    pygame.draw.rect(surface, RED, [x + CAR_WIDTH//2 - 20, y + 55, 40, 8])
    pygame.draw.rect(surface, GOLD, [x + CAR_WIDTH//2 - 5, y + 55, 10, 8])
    pygame.draw.rect(surface, BLUE, [x + CAR_WIDTH//2 - 15, y + 63, 12, 25], border_radius=3)
    pygame.draw.rect(surface, BLUE, [x + CAR_WIDTH//2 + 3, y + 63, 12, 25], border_radius=3)
    pygame.draw.rect(surface, (255, 220, 180), [x + CAR_WIDTH//2 - 25, y + 10, 10, 30], border_radius=3)
    pygame.draw.circle(surface, (255, 220, 180), (x + CAR_WIDTH//2 - 20, y + 5), 6)
    pygame.draw.rect(surface, (255, 220, 180), [x + CAR_WIDTH//2 + 15, y + 10, 10, 30], border_radius=3)
    pygame.draw.circle(surface, (255, 220, 180), (x + CAR_WIDTH//2 + 20, y + 5), 6)
    pygame.draw.circle(surface, (255, 220, 180), (x + CAR_WIDTH//2, y + 20), 15)
    pygame.draw.arc(surface, BLACK, [x + CAR_WIDTH//2 - 15, y + 5, 30, 20], 3.14, 0, 3)
    s_surf = font_logo.render("S", True, YELLOW)
    pygame.draw.polygon(surface, RED, [(x + CAR_WIDTH//2, y + 35), (x + CAR_WIDTH//2 - 8, y + 45), (x + CAR_WIDTH//2, y + 52), (x + CAR_WIDTH//2 + 8, y + 45)])
    surface.blit(s_surf, (x + CAR_WIDTH//2 - 5, y + 38))
    pygame.draw.rect(surface, RED, [x + CAR_WIDTH//2 - 15, y + 85, 12, 8], border_radius=2)
    pygame.draw.rect(surface, RED, [x + CAR_WIDTH//2 + 3, y + 85, 12, 8], border_radius=2)

def draw_car_by_model(surface, x, y, model_id, is_player=False):
    """Draw car based on model ID using image assets"""
    if model_id in CAR_IMAGES:
        img = CAR_IMAGES[model_id]
        surface.blit(img, (x, y))
    else:
        # Fallback to a simple rect if image is missing
        pygame.draw.rect(surface, RED, [x, y, CAR_WIDTH, CAR_HEIGHT], border_radius=10)

def draw_realistic_car(surface, x, y, color, is_player=False):
    draw_car_sedan(surface, x, y, color, is_player)

def draw_burger(surface, x, y):
    w, h = OBSTACLE_SIZE, OBSTACLE_SIZE - 10
    pygame.draw.ellipse(surface, (244, 164, 96), [x, y+h/2, w, h/2])
    pygame.draw.rect(surface, (139, 69, 19), [x+2, y+h/2-5, w-4, 10], border_radius=3)
    pygame.draw.rect(surface, (50, 205, 50), [x+2, y+h/2-8, w-4, 3])
    pygame.draw.ellipse(surface, (244, 164, 96), [x, y, w, h/2+5])
    for i in range(3):
        pygame.draw.circle(surface, (255, 250, 200), (x+15+i*15, y+10), 2)

def draw_hotdog(surface, x, y):
    w, h = 25, OBSTACLE_SIZE + 10
    pygame.draw.rect(surface, (244, 164, 96), [x, y, w, h], border_radius=10)
    pygame.draw.rect(surface, (200, 50, 50), [x+5, y-5, 15, h+10], border_radius=7)
    pygame.draw.line(surface, YELLOW, (x+12, y), (x+12, y+h), 3)

def draw_banana(surface, x, y):
    rect = [x, y, OBSTACLE_SIZE, OBSTACLE_SIZE]
    pygame.draw.arc(surface, YELLOW, rect, 0.5, 2.6, 15)

def draw_orange(surface, x, y):
    pygame.draw.circle(surface, ORANGE_COL, (x + OBSTACLE_SIZE//2, y + OBSTACLE_SIZE//2), OBSTACLE_SIZE//2)
    pygame.draw.ellipse(surface, GRASS_GREEN, [x + OBSTACLE_SIZE//2, y, 15, 10])

def draw_kitten(surface, x, y):
    w = OBSTACLE_SIZE
    pygame.draw.circle(surface, WHITE, (x + w//2, y + w//2), w//2)
    pygame.draw.polygon(surface, WHITE, [(x+10, y+10), (x+20, y-5), (x+30, y+10)])
    pygame.draw.polygon(surface, WHITE, [(x+w-10, y+10), (x+w-20, y-5), (x+w-30, y+10)])
    pygame.draw.circle(surface, BLACK, (x + w//2 - 10, y + w//2 - 5), 4)
    pygame.draw.circle(surface, BLACK, (x + w//2 + 10, y + w//2 - 5), 4)
    pygame.draw.circle(surface, (255, 192, 203), (x + w//2, y + w//2 + 5), 3)

def draw_bandit(surface, x, y):
    """Draw a bandit character"""
    w = OBSTACLE_SIZE
    # Body (black outfit)
    pygame.draw.rect(surface, BLACK, [x + w//2 - 15, y + 25, 30, 25], border_radius=3)
    # Head (skin tone)
    pygame.draw.circle(surface, (255, 220, 180), (x + w//2, y + 15), 12)
    # Mask (black)
    pygame.draw.rect(surface, BLACK, [x + w//2 - 12, y + 12, 24, 8])
    # Eyes (white angry eyes)
    pygame.draw.circle(surface, WHITE, (x + w//2 - 5, y + 15), 3)
    pygame.draw.circle(surface, WHITE, (x + w//2 + 5, y + 15), 3)
    pygame.draw.circle(surface, BLACK, (x + w//2 - 5, y + 15), 1)
    pygame.draw.circle(surface, BLACK, (x + w//2 + 5, y + 15), 1)
    # Hat
    pygame.draw.rect(surface, BLACK, [x + w//2 - 10, y + 2, 20, 5])
    pygame.draw.circle(surface, BLACK, (x + w//2, y + 5), 10)
    # Legs
    pygame.draw.rect(surface, BLACK, [x + w//2 - 12, y + 50, 9, 10], border_radius=2)
    pygame.draw.rect(surface, BLACK, [x + w//2 + 3, y + 50, 9, 10], border_radius=2)
    # Money bag
    pygame.draw.circle(surface, (100, 200, 100), (x + w//2 + 18, y + 35), 8)
    pygame.draw.line(surface, (50, 150, 50), (x + w//2 + 15, y + 30), (x + w//2 + 21, y + 30), 2)

def draw_wolf(surface, x, y):
    """Draw a wild wolf"""
    w = OBSTACLE_SIZE
    wolf_gray = (80, 80, 80)
    # Body
    pygame.draw.ellipse(surface, wolf_gray, [x + 5, y + 25, w - 10, 25])
    # Head
    pygame.draw.circle(surface, wolf_gray, (x + w//2, y + 20), 15)
    # Ears (pointed)
    pygame.draw.polygon(surface, wolf_gray, [(x + w//2 - 12, y + 10), (x + w//2 - 8, y + 2), (x + w//2 - 4, y + 10)])
    pygame.draw.polygon(surface, wolf_gray, [(x + w//2 + 12, y + 10), (x + w//2 + 8, y + 2), (x + w//2 + 4, y + 10)])
    # Snout
    pygame.draw.ellipse(surface, (160, 160, 160), [x + w//2 - 8, y + 22, 16, 10])
    # Nose
    pygame.draw.circle(surface, BLACK, (x + w//2, y + 24), 3)
    # Eyes (menacing red)
    pygame.draw.circle(surface, RED, (x + w//2 - 6, y + 16), 3)
    pygame.draw.circle(surface, RED, (x + w//2 + 6, y + 16), 3)
    # Legs
    for lx in [x + 12, x + 22, x + 32, x + 42]:
        pygame.draw.rect(surface, wolf_gray, [lx, y + 50, 6, 10], border_radius=2)
    # Tail
    pygame.draw.polygon(surface, wolf_gray, [(x + 5, y + 35), (x - 5, y + 50), (x + 10, y + 45)])

def draw_bear(surface, x, y):
    """Draw a large bear"""
    w = OBSTACLE_SIZE
    bear_brown = (139, 69, 19)
    # Body (large)
    pygame.draw.ellipse(surface, bear_brown, [x, y + 20, w, 35])
    # Head
    pygame.draw.circle(surface, bear_brown, (x + w//2, y + 15), 18)
    # Ears (round)
    pygame.draw.circle(surface, bear_brown, (x + w//2 - 12, y + 5), 8)
    pygame.draw.circle(surface, bear_brown, (x + w//2 + 12, y + 5), 8)
    # Snout
    pygame.draw.ellipse(surface, (200, 150, 100), [x + w//2 - 10, y + 18, 20, 12])
    # Nose
    pygame.draw.circle(surface, BLACK, (x + w//2, y + 22), 4)
    # Eyes (fierce)
    pygame.draw.circle(surface, BLACK, (x + w//2 - 8, y + 12), 4)
    pygame.draw.circle(surface, BLACK, (x + w//2 + 8, y + 12), 4)
    pygame.draw.circle(surface, RED, (x + w//2 - 8, y + 12), 2)
    pygame.draw.circle(surface, RED, (x + w//2 + 8, y + 12), 2)
    # Legs (thick)
    for lx in [x + 8, x + 38]:
        pygame.draw.rect(surface, bear_brown, [lx, y + 50, 14, 10], border_radius=3)
    # Claws
    for lx in [x + 8, x + 38]:
        for i in range(3):
            pygame.draw.line(surface, BLACK, (lx + 2 + i*4, y + 59), (lx + 2 + i*4, y + 63), 1)

def draw_snake(surface, x, y):
    """Draw a dangerous snake"""
    w = OBSTACLE_SIZE
    snake_green = (34, 139, 34)
    # Body (coiled)
    for i, cy in enumerate([y + 50, y + 40, y + 30, y + 20]):
        offset = (i % 2) * 10 - 5
        pygame.draw.circle(surface, snake_green, (x + w//2 + offset, cy), 12)
    # Head (triangular)
    pygame.draw.polygon(surface, snake_green, [
        (x + w//2 - 10, y + 15),
        (x + w//2 + 10, y + 15),
        (x + w//2, y + 5)
    ])
    # Eyes (yellow with slit pupils)
    pygame.draw.circle(surface, YELLOW, (x + w//2 - 4, y + 12), 3)
    pygame.draw.circle(surface, YELLOW, (x + w//2 + 4, y + 12), 3)
    pygame.draw.line(surface, BLACK, (x + w//2 - 4, y + 10), (x + w//2 - 4, y + 14), 1)
    pygame.draw.line(surface, BLACK, (x + w//2 + 4, y + 10), (x + w//2 + 4, y + 14), 1)
    # Forked tongue
    pygame.draw.line(surface, RED, (x + w//2, y + 5), (x + w//2 - 3, y), 2)
    pygame.draw.line(surface, RED, (x + w//2, y + 5), (x + w//2 + 3, y), 2)
    # Scales pattern
    for i in range(3):
        pygame.draw.circle(surface, (50, 180, 50), (x + w//2, y + 25 + i*10), 8)

# --- Obstacle Classes ---
class Obstacle:
    def __init__(self, x, y, type_id):
        self.x = x
        self.y = y
        self.type_id = type_id
        self.width = CAR_WIDTH if type_id == "car" else OBSTACLE_SIZE
        self.height = CAR_HEIGHT if type_id == "car" else OBSTACLE_SIZE
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.color = random.choice([RED, YELLOW, SILVER, ORANGE_COL]) if type_id == "car" else WHITE

    def move(self, speed):
        self.y += speed
        self.rect.y = int(self.y)
        self.rect.x = int(self.x)

    def draw(self, surface):
        if self.type_id in ["black", "blue", "orang", "red", "yellow"]:
            draw_car_by_model(surface, self.x, self.y, self.type_id, is_player=False)
        elif self.type_id == "car": # Fallback for old code
            draw_realistic_car(surface, self.x, self.y, self.color, is_player=False)
        elif self.type_id == "burger":
            draw_burger(surface, self.x, self.y)
        elif self.type_id == "hotdog":
            draw_hotdog(surface, self.x, self.y)
        elif self.type_id == "banana":
            draw_banana(surface, self.x, self.y)
        elif self.type_id == "orange":
            draw_orange(surface, self.x, self.y)
        elif self.type_id == "kitten":
            draw_kitten(surface, self.x, self.y)
        elif self.type_id == "diamond":
            draw_diamond(surface, self.x, self.y)
        elif self.type_id == "kryptonite":
            draw_diamond(surface, self.x, self.y)  # Same visual as diamond
        elif self.type_id == "bandit":
            draw_bandit(surface, self.x, self.y)
        elif self.type_id == "wolf":
            draw_wolf(surface, self.x, self.y)
        elif self.type_id == "bear":
            draw_bear(surface, self.x, self.y)
        elif self.type_id == "snake":
            draw_snake(surface, self.x, self.y)

    def get_message(self):
        if self.type_id in ["black", "blue", "orang", "red", "yellow"]:
            return f"CRASH! You hit the {self.type_id} car!"
        if self.type_id == "burger": return "You hit a funny burger!"
        if self.type_id == "hotdog": return "You hit a hotdog!"
        if self.type_id == "banana": return "You hit Ms Banana!"
        if self.type_id == "orange": return "You hit an orange!"
        if self.type_id == "kitten": return "You hit a Kitten! Oh no!"
        if self.type_id == "kryptonite": return "Ouch! Kryptonite!"
        if self.type_id == "diamond": return "Ouch! Kryptonite!"
        if self.type_id == "bandit": return "You caught a bandit!"
        if self.type_id == "wolf": return "A wild wolf attacked!"
        if self.type_id == "bear": return "A fierce bear!"
        if self.type_id == "snake": return "Snake bite!"
        return "CRASH! Watch out!"


def draw_tree(surface, x, y):
    """Draw a simple tree for roadside decoration"""
    # Trunk
    pygame.draw.rect(surface, (101, 67, 33), [x + 15, y + 30, 10, 20])
    # Leaves
    pygame.draw.circle(surface, DARK_GREEN, (x + 20, y + 20), 15)
    pygame.draw.circle(surface, DARK_GREEN, (x + 10, y + 25), 12)
    pygame.draw.circle(surface, DARK_GREEN, (x + 30, y + 25), 12)

def draw_billboard(surface, x, y, text):
    """Draw a village billboard"""
    # Posts
    pygame.draw.rect(surface, (100, 100, 100), [x + 5, y + 20, 5, 30])
    pygame.draw.rect(surface, (100, 100, 100), [x + 50, y + 20, 5, 30])
    # Board
    pygame.draw.rect(surface, WHITE, [x, y, 60, 30], border_radius=3)
    pygame.draw.rect(surface, BLACK, [x, y, 60, 30], 2, border_radius=3)
    # Text
    small_font = pygame.font.SysFont("Arial", 12, bold=True)
    txt_surf = small_font.render(text, True, DARK_BLUE)
    surface.blit(txt_surf, (x + 30 - txt_surf.get_width()//2, y + 15 - txt_surf.get_height()//2))

class Decoration:
    def __init__(self, x, y, type_id, text=""):
        self.x = x
        self.y = y
        self.type_id = type_id
        self.text = text

    def move(self, speed):
        self.y += speed

    def draw(self, surface):
        if self.type_id == "tree":
            draw_tree(surface, self.x, self.y)
        elif self.type_id == "billboard":
            draw_billboard(surface, self.x, self.y, self.text)

# --- UI Components ---
class Button:
    def __init__(self, text, x, y, w, h, color, hover_color, action=None):
        self.text = text
        self.rect = pygame.Rect(x, y, w, h)
        self.color = color
        self.hover_color = hover_color
        self.action = action

    def draw(self, surface, selected=False):
        mouse_pos = pygame.mouse.get_pos()
        is_hovered = self.rect.collidepoint(mouse_pos)
        col = self.hover_color if (is_hovered or selected) else self.color
        
        # Draw shadow
        pygame.draw.rect(surface, (0,0,0), (self.rect.x+3, self.rect.y+3, self.rect.w, self.rect.h), border_radius=8)
        # Draw button
        pygame.draw.rect(surface, col, self.rect, border_radius=8)
        
        # Selection border
        if selected:
            pygame.draw.rect(surface, YELLOW, self.rect.inflate(6, 6), 3, border_radius=10)
            
        txt_surf = font_md.render(self.text, True, WHITE)
        txt_rect = txt_surf.get_rect(center=self.rect.center)
        surface.blit(txt_surf, txt_rect)

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False

# --- Game States ---




def car_selection_screen(is_superman=False):
    """Let player choose their car with keyboard or mouse"""
    if is_superman:
        return "superman"  # Auto-select Superman car
    
    global win
    
    models_list = list(CAR_MODELS.keys())
    models_list.remove("superman")  # Hide superman from regular selection
    selected_idx = 0
    active = True
    
    while active:
        curr_w, curr_h = win.get_size()
        win.fill(DARK_BLUE)
        
        title = font_lg.render("Choose Your Ride!", True, YELLOW)
        win.blit(title, (curr_w//2 - title.get_width()//2, 50))
        
        inst = font_sm.render("Arrow Keys + Enter or Click to select", True, WHITE)
        win.blit(inst, (curr_w//2 - inst.get_width()//2, 120))
        
        start_x = curr_w // 2 - 210  # Roughly center the grid
        start_y = 180
        spacing_x = 150
        spacing_y = 180
        
        for i, model_id in enumerate(models_list):
            car_x = start_x + (i % 3) * spacing_x
            car_y = start_y + (i // 3) * spacing_y
            
            preview_rect = pygame.Rect(car_x, car_y, 120, 150)
            mouse_pos = pygame.mouse.get_pos()
            
            if i == selected_idx:
                pygame.draw.rect(win, YELLOW, preview_rect, 5, border_radius=10)
            elif preview_rect.collidepoint(mouse_pos):
                pygame.draw.rect(win, ORANGE_COL, preview_rect, 3, border_radius=10)
            else:
                pygame.draw.rect(win, GRAY, preview_rect, 2, border_radius=10)
            
            draw_car_by_model(win, car_x + 30, car_y + 10, model_id, is_player=True)
            
            label = font_sm.render(CAR_MODELS[model_id]["name"], True, WHITE)
            win.blit(label, (car_x + 60 - label.get_width()//2, car_y + 95))
        
        pygame.display.update()
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.VIDEORESIZE:
                win = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    selected_idx = (selected_idx - 1) % len(models_list)
                elif event.key == pygame.K_RIGHT:
                    selected_idx = (selected_idx + 1) % len(models_list)
                elif event.key == pygame.K_RETURN:
                    return models_list[selected_idx]
                elif event.key == pygame.K_ESCAPE:
                    return None
            if event.type == pygame.MOUSEBUTTONDOWN:
                for i, model_id in enumerate(models_list):
                    car_x = start_x + (i % 3) * spacing_x
                    car_y = start_y + (i // 3) * spacing_y
                    preview_rect = pygame.Rect(car_x, car_y, 120, 150)
                    if preview_rect.collidepoint(event.pos):
                        return model_id

def name_input_screen():
    global win
    name = ""
    active = True
    
    # Load background image
    bg_image = None
    bg_path = os.path.join(SCRIPT_DIR, "New_challenger.jpg")
    if os.path.exists(bg_path):
        try:
            bg_image = pygame.image.load(bg_path).convert()
        except:
            print("Could not load New_challenger.jpg")
            
    while active:
        curr_w, curr_h = win.get_size()
        
        if bg_image:
            # Scale background to current window size
            scaled_bg = pygame.transform.scale(bg_image, (curr_w, curr_h))
            win.blit(scaled_bg, (0, 0))
            # Optional: Add a dark overlay to make text more readable
            overlay = pygame.Surface((curr_w, curr_h), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 100))
            win.blit(overlay, (0, 0))
        else:
            win.fill(DARK_BLUE)
            
        title = font_lg.render("New Challenger!", True, YELLOW)
        win.blit(title, (curr_w//2 - title.get_width()//2, 100))
        prompt = font_md.render("Enter Your Name:", True, WHITE)
        win.blit(prompt, (curr_w//2 - prompt.get_width()//2, 200))
        pygame.draw.rect(win, WHITE, (curr_w//2 - 150, 260, 300, 50), border_radius=5)
        name_surf = font_md.render(name + "|", True, BLACK)
        win.blit(name_surf, (curr_w//2 - 140, 270))
        inst = font_sm.render("Press ENTER to Continue", True, SILVER)
        win.blit(inst, (curr_w//2 - inst.get_width()//2, 350))
        
        # Easter egg hint
        if len(name) == 0:
            hint = font_sm.render('Hint: Try "superman" for a surprise!', True, (100, 100, 100))
            win.blit(hint, (curr_w//2 - hint.get_width()//2, 400))
        
        pygame.display.update()
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.VIDEORESIZE:
                win = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if len(name.strip()) > 0:
                        return name.strip()
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                else:
                    if len(name) < 10:
                        name += event.unicode

def leaderboard_screen():
    global win
    active = True
    scores = score_manager.get_top_scores()
    back_btn = Button("Back", WIDTH//2 - 100, 500, 200, 50, BLUE, (50, 50, 200))

    while active:
        curr_w, curr_h = win.get_size()
        win.fill(GRAY)
        title = font_lg.render("Hall of Fame", True, YELLOW)
        win.blit(title, (curr_w//2 - title.get_width()//2, 50))
        
        hint = font_sm.render("Press ESC or click Back", True, SILVER)
        win.blit(hint, (curr_w//2 - hint.get_width()//2, 120))
        
        y = 170
        for i, entry in enumerate(scores):
            # Draw trophy
            if i < 3:
                draw_trophy(win, curr_w//2 - 180, y + 5, i + 1)
            
            color = GOLD if i == 0 else SILVER if i == 1 else BRONZE if i == 2 else WHITE
            text = f"{i+1}. {entry['name']} - {entry['score']}"
            surf = font_md.render(text, True, color)
            win.blit(surf, (curr_w//2 - surf.get_width()//2 + 20, y))
            y += 60
        if len(scores) == 0:
            msg = font_sm.render("No records yet!", True, WHITE)
            win.blit(msg, (curr_w//2 - msg.get_width()//2, 200))

        back_btn.rect.x = curr_w // 2 - 100
        back_btn.draw(win)
        pygame.display.update()
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.VIDEORESIZE:
                win = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                active = False
            if back_btn.is_clicked(event):
                active = False

def about_screen():
    global win
    active = True
    back_btn = Button("Back", WIDTH//2 - 100, 500, 200, 50, BLUE, (50, 50, 200))
    while active:
        curr_w, curr_h = win.get_size()
        win.fill(DARK_BLUE)
        lines = [
            ("NITRO RUSH", font_lg, YELLOW),
            ("Version 4.0", font_sm, WHITE),
            ("", font_sm, WHITE),
            ("Created by MinusDegree Ltd.", font_md, ORANGE_COL),
            ("", font_sm, WHITE),
            ("Choose your ride!", font_sm, WHITE),
            ("Dodge the wacky obstacles!", font_sm, SILVER),
            ("Use Left/Right Arrows", font_sm, SILVER)
        ]
        y = 100
        for text, font, color in lines:
            if text:
                surf = font.render(text, True, color)
                win.blit(surf, (curr_w//2 - surf.get_width()//2, y))
                y += surf.get_height() + 10
            else:
                y += 20
        back_btn.rect.x = curr_w // 2 - 100
        back_btn.draw(win)
        pygame.display.update()
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.VIDEORESIZE:
                win = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                active = False
            if back_btn.is_clicked(event):
                active = False

def pause_screen():
    """Display a pause menu with Continue and Exit options supporting keyboard and mouse"""
    global win
    paused = True
    selected_btn = 0  # 0 for Continue, 1 for Exit
    
    # Create surface for dimming background
    curr_w, curr_h = win.get_size()
    overlay = pygame.Surface((curr_w, curr_h), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    
    btn_cont = Button("Continue", curr_w // 2 - 100, curr_h // 2 - 60, 200, 50, GREEN, (50, 200, 50))
    btn_exit = Button("Exit Game", curr_w // 2 - 100, curr_h // 2 + 20, 200, 50, RED, (200, 50, 50))
    buttons = [btn_cont, btn_exit]
    
    while paused:
        win.blit(overlay, (0, 0))
        
        title = font_lg.render("PAUSED", True, WHITE)
        win.blit(title, (curr_w // 2 - title.get_width() // 2, curr_h // 2 - 150))
        
        # Draw buttons with selection highlighting
        for i, btn in enumerate(buttons):
            btn.draw(win, selected=(i == selected_btn))
        
        pygame.display.update()
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return QUIT_ACTION
            if event.type == pygame.VIDEORESIZE:
                win = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                    return PLAY_ACTION
                if event.key == pygame.K_UP or event.key == pygame.K_DOWN:
                    selected_btn = (selected_btn + 1) % 2
                if event.key == pygame.K_RETURN:
                    return PLAY_ACTION if selected_btn == 0 else QUIT_ACTION
            
            if btn_cont.is_clicked(event):
                return PLAY_ACTION
            if btn_exit.is_clicked(event):
                return QUIT_ACTION
            
            # Allow mouse hover to change selection
            mouse_pos = pygame.mouse.get_pos()
            for i, btn in enumerate(buttons):
                if btn.rect.collidepoint(mouse_pos):
                    selected_btn = i
                    
    return PLAY_ACTION

def main_menu():
    global win
    run = True
    # ### NEW CODE: LOAD THE IMAGE ###
    car_image = None
    image_path = os.path.join(SCRIPT_DIR, "car_race.png")
    if os.path.exists(image_path):  # Make sure the file exists
        try:
            car_image = pygame.image.load(image_path).convert_alpha()
            car_image.set_colorkey((255, 255, 255), pygame.RLEACCEL)
            car_image = pygame.transform.scale(car_image, (300, 150))
        except:
            print("Could not load car_race.png")
    # ################################
    
    PLAY, ABOUT, QUIT = "play", "about", "quit"
    selected_btn = 0
    buttons = [
        Button("Race Now!", WIDTH//2 - 100, 200, 200, 60, GRASS_GREEN, (0, 200, 0)),
        Button("About", WIDTH//2 - 100, 300, 200, 60, BLUE, (0, 0, 200)),
        Button("Quit", WIDTH//2 - 100, 400, 200, 60, RED, (200, 0, 0))
    ]



    while run:
        curr_w, curr_h = win.get_size()
        win.fill(GRAY)
        
        # Centered road background
        road_x = (curr_w - 600) // 2
        pygame.draw.rect(win, ROAD_GRAY, (road_x, 0, 600, curr_h))
        pygame.draw.line(win, WHITE, (road_x + 20, 0), (road_x + 20, curr_h), 5)
        pygame.draw.line(win, WHITE, (road_x + 580, 0), (road_x + 580, curr_h), 5)
        
        title = font_lg.render("NITRO RUSH", True, ORANGE_COL)
        win.blit(title, (curr_w//2 - title.get_width()//2, 80))
        
        for i, btn in enumerate(buttons):
            # Reposition buttons to center
            btn.rect.x = curr_w // 2 - 100
            if i == selected_btn:
                pygame.draw.rect(win, YELLOW, (btn.rect.x - 5, btn.rect.y - 5, btn.rect.w + 10, btn.rect.h + 10), 3, border_radius=12)
            btn.draw(win)
        
        hint = font_sm.render("Arrow Keys + Enter or Click", True, SILVER)
        win.blit(hint, (curr_w//2 - hint.get_width()//2, 150))
        
        if car_image:
            win.blit(car_image, (curr_w//2 - 150, curr_h - 200))

        pygame.display.update()
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return QUIT
            if event.type == pygame.VIDEORESIZE:
                win = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_btn = (selected_btn - 1) % 3
                elif event.key == pygame.K_DOWN:
                    selected_btn = (selected_btn + 1) % 3
                elif event.key == pygame.K_RETURN:
                    if selected_btn == 0:
                        return PLAY
                    elif selected_btn == 1:
                        about_screen()
                    elif selected_btn == 2:
                        return QUIT
                elif event.key == pygame.K_ESCAPE:
                    return QUIT
            for i, btn in enumerate(buttons):
                if btn.is_clicked(event):
                    if i == 0:
                        return PLAY
                    elif i == 1:
                        about_screen()
                        selected_btn = 1
                    elif i == 2:
                        return QUIT
    return QUIT

def game_loop(player_name, car_model):
    global win
    is_superman = player_name.lower() == "superman"
    
    x = WIDTH * 0.45
    y = HEIGHT * 0.8
    x_change = 0

    obstacles = []
    decorations = []  # List for trees and billboards
    bullets = []
    score = 0
    lives = 5
    game_over = False
    # Level system variables
    current_level = 1
    level_up_message = ""
    level_up_timer = 0
    
    # Get initial level config
    config = LEVEL_CONFIG[current_level]
    speed = config["speed"]
    spawn_interval = config["spawn_interval"]
    max_obstacles = config["max_obstacles"]
    
    stripe_y = 0
    message = ""
    message_timer = 0
    last_spawn_time = time.time()
    last_decoration_spawn = time.time()
    
    # Obstacle types based on mode
    if is_superman:
        # Superman faces bandits and wild animals, plus kryptonite
        types = ["bandit", "bandit", "wolf", "wolf", "bear", "snake", "kryptonite", "kryptonite"]
    else:
        # Normal mode: Car colors from our new images + foods/kitten
        car_types = ["black", "blue", "orang", "red", "yellow"]
        types = car_types * 2 + ["burger", "hotdog", "banana", "orange", "kitten"]

    while not game_over:
        dt = clock.tick(FPS) / 1000.0
        
        # Check for level up
        if current_level < MAX_LEVEL:
            next_level = current_level + 1
            if score >= LEVEL_CONFIG[next_level]["points_needed"]:
                current_level = next_level
                config = LEVEL_CONFIG[current_level]
                speed = config["speed"]
                spawn_interval = config["spawn_interval"]
                max_obstacles = config["max_obstacles"]
                level_up_message = f"LEVEL {current_level}!"
                level_up_timer = 2.0  # Show for 2 seconds
                # Clear some obstacles to make transition smoother
                if len(obstacles) > 3:
                    obstacles = obstacles[:3]

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 
            if event.type == pygame.VIDEORESIZE:
                win = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if pause_screen() == QUIT_ACTION:
                        return
                if event.key == pygame.K_LEFT:
                    x_change = -7
                if event.key == pygame.K_RIGHT:
                    x_change = 7
                if event.key == pygame.K_s and is_superman:
                    # Shoot bullet
                    bullets.append(Bullet(x + CAR_WIDTH//2, y))
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_LEFT or event.key == pygame.K_RIGHT:
                    x_change = 0

        x += x_change
        # Adjust x boundaries based on current window size and road position
        curr_width, curr_height = win.get_size()
        road_x = (curr_width - 560) // 2
        if x < road_x: x = road_x
        if x > road_x + 560 - CAR_WIDTH: x = road_x + 560 - CAR_WIDTH

        # Spawning based on level configuration
        if time.time() - last_spawn_time > spawn_interval and len(obstacles) < max_obstacles:
            spawn_x = random.randrange(road_x, road_x + 560 - 60) # Adjust spawn range to new road
            t = random.choice(types)
            obstacles.append(Obstacle(spawn_x, -100, t))
            last_spawn_time = time.time()

        # Roadside Decorations Spawning
        if time.time() - last_decoration_spawn > random.uniform(0.5, 1.5):
            side = random.choice(["left", "right"])
            if side == "left":
                dec_x = random.randrange(road_x - 100, road_x - 50)
            else:
                dec_x = random.randrange(road_x + 560 + 10, road_x + 560 + 60)
            
            dec_type = random.choice(["tree", "tree", "billboard"])
            dec_text = ""
            if dec_type == "billboard":
                dec_text = random.choice(["VILLAGE", "SLOW", "NITRO", "RUSH", "GO!"])
            
            decorations.append(Decoration(dec_x, -100, dec_type, dec_text))
            last_decoration_spawn = time.time()

        stripe_y += speed
        if stripe_y > 80: stripe_y = 0
        
        # Update level up timer
        if level_up_timer > 0:
            level_up_timer -= dt
        
        # Update bullets
        for bullet in bullets[:]:
            bullet.move()
            if bullet.y < 0:
                bullets.remove(bullet)
        
        # Move obstacles
        for ob in obstacles[:]:
            ob.move(speed)
            if ob.y > curr_height:
                obstacles.remove(ob)
                score += 10
        
        # Move decorations
        for dec in decorations[:]:
            dec.move(speed)
            if dec.y > curr_height:
                decorations.remove(dec)
        
        # Check bullet-obstacle collisions
        removed_bullets = set()
        removed_obstacles = set()
        for bullet in bullets:
            for ob in obstacles:
                if ob.type_id != "kryptonite" and bullet.rect.colliderect(ob.rect):
                    removed_bullets.add(bullet)
                    removed_obstacles.add(ob)
                    if is_superman and ob.type_id in ["bandit", "wolf", "bear", "snake"]:
                        score += 15
                    else:
                        score += 5
                    break # Bullet spent

        for bullet in removed_bullets:
            if bullet in bullets: bullets.remove(bullet)
        for ob in removed_obstacles:
            if ob in obstacles: obstacles.remove(ob)

        # Collisions
        player_rect = pygame.Rect(x, y, CAR_WIDTH, CAR_HEIGHT).inflate(-10, -10)
        
        for ob in obstacles[:]:
            if player_rect.colliderect(ob.rect):
                # Superman only takes damage from kryptonite
                if is_superman:
                    if ob.type_id == "kryptonite":
                        lives -= 1
                        message = ob.get_message()
                        message_timer = time.time() + 2
                        obstacles.remove(ob)
                        if lives <= 0:
                            game_over = True
                    else:
                        # Destroy non-kryptonite obstacles on contact
                        obstacles.remove(ob)
                        score += 3  # Small bonus for contact destruction
                else:
                    # Normal mode - all obstacles damage
                    lives -= 1
                    score = max(0, score - 1)
                    message = ob.get_message()
                    message_timer = time.time() + 2
                    obstacles.remove(ob)
                    if lives <= 0:
                        game_over = True

        # Draw
        win.fill(GRASS_GREEN)
        # Center the road if window is resized
        curr_width, curr_height = win.get_size()
        road_x = (curr_width - 560) // 2
        pygame.draw.rect(win, ROAD_GRAY, (road_x, 0, 560, curr_height))
        
        # Draw decorations
        for dec in decorations:
            dec.draw(win)
        
        for i in range(-50, curr_height, 80):
            pygame.draw.line(win, WHITE, (curr_width // 2, i + stripe_y), (curr_width // 2, i + 40 + stripe_y), 5)
        pygame.draw.line(win, WHITE, (road_x, 0), (road_x, curr_height), 5)
        pygame.draw.line(win, WHITE, (road_x + 560, 0), (road_x + 560, curr_height), 5)

        # Draw player car
        draw_car_by_model(win, x, y, car_model, is_player=True)

        # Draw bullets
        for bullet in bullets:
            bullet.draw(win)

        # Draw obstacles
        for ob in obstacles:
            ob.draw(win)

        # UI - Professional HUD
        draw_hud(win, score, current_level, speed, lives)
        
        # Superman mode indicator
        if is_superman:
            mode_surf = font_sm.render("SUPERMAN MODE - Press 'S' to shoot!", True, YELLOW)
            win.blit(mode_surf, (curr_width//2 - mode_surf.get_width()//2, 10))

        # Level up and Message overlay
        overlay_msg = ""
        if level_up_timer > 0:
            overlay_msg = level_up_message
        elif time.time() < message_timer:
            overlay_msg = message

        if overlay_msg:
            msg_surf = font_md.render(overlay_msg, True, YELLOW)
            bg_rect = msg_surf.get_rect(center=(curr_width//2, curr_height//2))
            bg_rect.inflate_ip(20, 20)
            pygame.draw.rect(win, (0,0,0), bg_rect, border_radius=10)
            win.blit(msg_surf, msg_surf.get_rect(center=(curr_width//2, curr_height//2)))

        pygame.display.update()

    # Game Over
    win.fill(BLACK)
    t1 = font_gameover.render("GAME OVER", True, RED)
    win.blit(t1, (WIDTH//2 - t1.get_width()//2, 200))
    

    top_scores = score_manager.get_top_scores()
    is_top_score = len(top_scores) == 0 or score >= top_scores[0]['score']
        
    if is_top_score:
        msg = "Good job. Super Score!!"
        color = GOLD
    else:
        msg = "Better luck next time!!!"
        color = RED
       
        t2 = font_md.render(msg, True, color)
        win.blit(t2, (WIDTH//2 - t2.get_width()//2, 300))
    
    pygame.display.update()
    time.sleep(4)

    score_manager.save_score(player_name, score)
    leaderboard_screen()

def main():
    #intro_animation()
    
    running = True
    while running:
        choice = main_menu()
        if choice == "quit":
            running = False
        elif choice == "play":
            name = name_input_screen()
            if name:
                is_superman = name.lower() == "superman"
                car = car_selection_screen(is_superman)
                if car:
                    game_loop(name, car)
    pygame.quit()

if __name__ == "__main__":
    main()
