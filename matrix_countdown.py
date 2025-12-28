import pygame
import random
import datetime
import sys
import math
import psutil

# --- CONFIGURATION ---
TARGET_DATE = datetime.datetime(2026, 1, 1, 0, 0, 0)

# COLORS
BG_COLOR = (0, 0, 0)             # Pure Black
MATRIX_COLOR = (255, 0, 0)       # Neon Red
TIMER_COLOR = (255, 255, 255)    # White
HUD_COLOR = (180, 0, 0)          # Dim Red
SCANLINE_COLOR = (20, 0, 0)      # Very dark red (almost black) for texture

FPS = 60
FONT_SIZE = 18

# --- SETUP ---
pygame.init()
info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("RED PROTOCOL MOVIE ED.")
clock = pygame.time.Clock()
pygame.mouse.set_visible(False) # Hide the normal windows mouse cursor

# Fonts
font_names = ["consolas", "courier new", "monaco"]
font = pygame.font.SysFont(font_names, FONT_SIZE, bold=True)
timer_font = pygame.font.SysFont(font_names, 130, bold=True)
small_font = pygame.font.SysFont(font_names, 24)
log_font = pygame.font.SysFont(font_names, 16)
target_font = pygame.font.SysFont(font_names, 12)

# Matrix Rain Setup
columns = WIDTH // FONT_SIZE
drops = [random.randint(-50, HEIGHT//FONT_SIZE) for _ in range(columns)]
chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ<>/[]{}"

# Logs & Cursor
log_messages = []
possible_logs = [
    "BREACH DETECTED: Sector 7G",
    "ENCRYPTING: 2025 Archives...",
    "WARNING: CPU Temp Rising",
    "PROTOCOL: 'New Year' Sequence Initiated",
    "SEARCHING: Local Network...",
    "BYPASSING: Firewall Security Layer 4",
    "UPLOAD COMPLETE: 98%",
    "SYSTEM: Reality Check Failed",
    "CONNECTING TO GLOBAL SERVER..."
    "Almost 2026"
]
last_log_time = pygame.time.get_ticks()
cursor_blink = True
last_blink = 0

# Hardware Stats
last_stat_update = 0
cpu_usage = 0
ram_usage = 0
rotation_angle = 0

# --- FUNCTIONS ---

def draw_matrix_rain():
    fade_surface = pygame.Surface((WIDTH, HEIGHT))
    fade_surface.set_alpha(40) 
    fade_surface.fill(BG_COLOR)
    screen.blit(fade_surface, (0, 0))

    for i in range(len(drops)):
        char = random.choice(chars)
        color = (255, 255, 255) if random.random() > 0.98 else MATRIX_COLOR
        
        char_render = font.render(char, True, color)
        pos_x = i * FONT_SIZE
        pos_y = drops[i] * FONT_SIZE
        screen.blit(char_render, (pos_x, pos_y))
        
        if drops[i] * FONT_SIZE > HEIGHT and random.random() > 0.98:
            drops[i] = 0
        drops[i] += 1

def draw_scanlines():
    # Draws thin lines to mimic a screen texture
    for y in range(0, HEIGHT, 4):
        pygame.draw.line(screen, SCANLINE_COLOR, (0, y), (WIDTH, y), 1)

def draw_mouse_target():
    # Gets mouse position
    mx, my = pygame.mouse.get_pos()
    
    # Draw Crosshair
    size = 20
    # Horizontal line
    pygame.draw.line(screen, TIMER_COLOR, (mx - size, my), (mx + size, my), 1)
    # Vertical line
    pygame.draw.line(screen, TIMER_COLOR, (mx, my - size), (mx, my + size), 1)
    # Circle
    pygame.draw.circle(screen, MATRIX_COLOR, (mx, my), 15, 1)
    
    # Draw Coordinates text next to mouse
    coord_text = f"TGT: {mx}x{my}"
    screen.blit(target_font.render(coord_text, True, MATRIX_COLOR), (mx + 10, my + 10))

def draw_hud():
    length = 100
    thick = 4
    gap = 30
    
    # Corners
    c = HUD_COLOR
    # Top Left
    pygame.draw.line(screen, c, (gap, gap), (gap+length, gap), thick)
    pygame.draw.line(screen, c, (gap, gap), (gap, gap+length), thick)
    # Top Right
    pygame.draw.line(screen, c, (WIDTH-gap-length, gap), (WIDTH-gap, gap), thick)
    pygame.draw.line(screen, c, (WIDTH-gap, gap), (WIDTH-gap, gap+length), thick)
    # Bottom Left
    pygame.draw.line(screen, c, (gap, HEIGHT-gap-length), (gap, HEIGHT-gap), thick)
    pygame.draw.line(screen, c, (gap, HEIGHT-gap), (gap+length, HEIGHT-gap), thick)
    # Bottom Right
    pygame.draw.line(screen, c, (WIDTH-gap-length, HEIGHT-gap), (WIDTH-gap, HEIGHT-gap), thick)
    pygame.draw.line(screen, c, (WIDTH-gap, HEIGHT-gap-length), (WIDTH-gap, HEIGHT-gap), thick)

    # Header
    header = small_font.render("/// RED PROTOCOL ACTIVATED ///", True, MATRIX_COLOR)
    header_rect = header.get_rect(center=(WIDTH//2, 50))
    screen.blit(header, header_rect)

def update_and_draw_log():
    global last_log_time, cursor_blink, last_blink
    current_time = pygame.time.get_ticks()
    
    # Add new message
    if current_time - last_log_time > random.randint(200, 1500):
        msg = f"> {random.choice(possible_logs)}"
        log_messages.append(msg)
        if len(log_messages) > 6: 
            log_messages.pop(0)
        last_log_time = current_time
    
    # Blink logic
    if current_time - last_blink > 500: # Blink every 0.5s
        cursor_blink = not cursor_blink
        last_blink = current_time

    start_y = HEIGHT - 60 - (len(log_messages) * 20)
    for i, msg in enumerate(log_messages):
        # Last message gets the blinking cursor
        text_to_render = msg
        if i == len(log_messages) - 1 and cursor_blink:
            text_to_render += "_"
            
        alpha = 255 if i == len(log_messages)-1 else 100
        log_render = log_font.render(text_to_render, True, MATRIX_COLOR)
        log_render.set_alpha(alpha)
        screen.blit(log_render, (50, start_y + (i * 20)))

def draw_ring(center_x, center_y):
    global rotation_angle
    rotation_angle += 0.5
    radius = 320
    
    for i in range(0, 360, 45):
        rad = math.radians(i + rotation_angle)
        end_rad = math.radians(i + 30 + rotation_angle)
        start_pos = (center_x + radius * math.cos(rad), center_y + radius * math.sin(rad))
        end_pos = (center_x + radius * math.cos(end_rad), center_y + radius * math.sin(end_rad))
        pygame.draw.line(screen, HUD_COLOR, start_pos, end_pos, 3)

def draw_stats():
    bar_w = 150
    x = WIDTH - bar_w - 50
    y = HEIGHT // 2
    
    # CPU
    pygame.draw.rect(screen, HUD_COLOR, (x, y-30, bar_w, 10), 1)
    pygame.draw.rect(screen, MATRIX_COLOR, (x, y-30, (cpu_usage/100)*bar_w, 10))
    screen.blit(log_font.render(f"CPU: {cpu_usage}%", True, MATRIX_COLOR), (x, y-50))
    
    # RAM
    pygame.draw.rect(screen, HUD_COLOR, (x, y+30, bar_w, 10), 1)
    pygame.draw.rect(screen, MATRIX_COLOR, (x, y+30, (ram_usage/100)*bar_w, 10))
    screen.blit(log_font.render(f"RAM: {ram_usage}%", True, MATRIX_COLOR), (x, y+10))

def get_time_left():
    now = datetime.datetime.now()
    remaining = TARGET_DATE - now
    if remaining.total_seconds() <= 0: return "00:00:00:00"
    days = remaining.days
    hours, remainder = divmod(remaining.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    ms = int(remaining.microseconds / 10000)
    return f"{days:02}:{hours:02}:{minutes:02}:{seconds:02}:{ms:02}"

def glitch_text(text, center_pos):
    render = timer_font.render(text, True, TIMER_COLOR)
    rect = render.get_rect(center=center_pos)
    screen.blit(render, rect)
    
    if random.random() > 0.7:
        off_x = random.randint(-10, 10)
        off_y = random.randint(-5, 5)
        glitch = timer_font.render(text, True, MATRIX_COLOR)
        glitch.set_alpha(150)
        screen.blit(glitch, (rect.x + off_x, rect.y + off_y))

# --- MAIN LOOP ---
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT: running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE: running = False

    if pygame.time.get_ticks() - last_stat_update > 1000:
        cpu_usage = psutil.cpu_percent()
        ram_usage = psutil.virtual_memory().percent
        last_stat_update = pygame.time.get_ticks()

    # 1. Background Layers
    draw_matrix_rain()
    
    # 2. Main UI
    draw_hud()
    update_and_draw_log()
    center_x, center_y = WIDTH // 2, HEIGHT // 2
    draw_ring(center_x, center_y)
    draw_stats()
    glitch_text(get_time_left(), (center_x, center_y))

    # 3. Top Layers (Texture & Mouse)
    draw_scanlines()
    draw_mouse_target()

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()