import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Game constants
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
GRAVITY = 0.25
FLAP_STRENGTH = -6
PIPE_SPEED = 3
PIPE_GAP = 150
PIPE_FREQUENCY = 1500  # milliseconds

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SKY_BLUE = (135, 206, 235)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)

# Set up the display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()

class Bird:
    def __init__(self):
        self.x = 50
        self.y = SCREEN_HEIGHT // 2
        self.velocity = 0
        self.radius = 15
        
    def flap(self):
        self.velocity = FLAP_STRENGTH
        
    def update(self):
        self.velocity += GRAVITY
        self.y += self.velocity
        
        # Keep bird within screen bounds
        if self.y < self.radius:
            self.y = self.radius
            self.velocity = 0
        if self.y > SCREEN_HEIGHT - self.radius:
            self.y = SCREEN_HEIGHT - self.radius
            self.velocity = 0
            
    def draw(self):
        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), self.radius)
        # Draw eye
        pygame.draw.circle(screen, BLACK, (int(self.x) + 5, int(self.y) - 5), 3)
        
    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, 
                          self.radius * 2, self.radius * 2)

class Pipe:
    def __init__(self):
        self.x = SCREEN_WIDTH
        self.width = 60
        self.gap_y = random.randint(150, SCREEN_HEIGHT - 150)
        self.passed = False
        
    def update(self):
        self.x -= PIPE_SPEED
        
    def draw(self):
        # Top pipe
        top_height = self.gap_y - PIPE_GAP // 2
        pygame.draw.rect(screen, GREEN, (self.x, 0, self.width, top_height))
        # Bottom pipe
        bottom_y = self.gap_y + PIPE_GAP // 2
        bottom_height = SCREEN_HEIGHT - bottom_y
        pygame.draw.rect(screen, GREEN, (self.x, bottom_y, self.width, bottom_height))
        
    def off_screen(self):
        return self.x + self.width < 0
        
    def collides_with(self, bird_rect):
        # Top pipe rect
        top_height = self.gap_y - PIPE_GAP // 2
        top_rect = pygame.Rect(self.x, 0, self.width, top_height)
        
        # Bottom pipe rect
        bottom_y = self.gap_y + PIPE_GAP // 2
        bottom_height = SCREEN_HEIGHT - bottom_y
        bottom_rect = pygame.Rect(self.x, bottom_y, self.width, bottom_height)
        
        return bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect)

def draw_score(score):
    font = pygame.font.Font(None, 48)
    text = font.render(str(score), True, WHITE)
    text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 50))
    screen.blit(text, text_rect)

def draw_game_over(score):
    font = pygame.font.Font(None, 48)
    game_over_text = font.render("Game Over!", True, WHITE)
    score_text = font.render(f"Score: {score}", True, WHITE)
    restart_text = font.render("Press SPACE to restart", True, WHITE)
    
    game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
    score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
    restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
    
    screen.blit(game_over_text, game_over_rect)
    screen.blit(score_text, score_rect)
    screen.blit(restart_text, restart_rect)

def main():
    bird = Bird()
    pipes = []
    score = 0
    last_pipe_time = pygame.time.get_ticks()
    game_over = False
    
    while True:
        current_time = pygame.time.get_ticks()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if game_over:
                        # Restart game
                        bird = Bird()
                        pipes = []
                        score = 0
                        last_pipe_time = current_time
                        game_over = False
                    else:
                        bird.flap()
                        
        if not game_over:
            # Update bird
            bird.update()
            
            # Generate new pipes
            if current_time - last_pipe_time > PIPE_FREQUENCY:
                pipes.append(Pipe())
                last_pipe_time = current_time
                
            # Update pipes
            for pipe in pipes[:]:
                pipe.update()
                
                # Check collision
                if pipe.collides_with(bird.get_rect()):
                    game_over = True
                    
                # Score point
                if not pipe.passed and pipe.x + pipe.width < bird.x:
                    score += 1
                    pipe.passed = True
                    
                # Remove off-screen pipes
                if pipe.off_screen():
                    pipes.remove(pipe)
                    
            # Check if bird hit the ground or ceiling
            if bird.y >= SCREEN_HEIGHT - bird.radius or bird.y <= bird.radius:
                game_over = True
        
        # Draw everything
        screen.fill(SKY_BLUE)
        
        # Draw pipes
        for pipe in pipes:
            pipe.draw()
            
        # Draw bird
        bird.draw()
        
        # Draw score
        draw_score(score)
        
        # Draw game over screen
        if game_over:
            draw_game_over(score)
            
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()
