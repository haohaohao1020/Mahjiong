import pygame
import sys
import time
from game import Game

def main():
    pygame.init()
    pygame.font.init()
    
    screen = pygame.display.set_mode((1200, 800))
    pygame.display.set_caption("四川麻将 - 血战到底")
    clock = pygame.time.Clock()
    
    game = Game(screen)
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            game.handle_event(event)
        
        game.update()
        game.render()
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()
