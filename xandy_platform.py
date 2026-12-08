import pygame

pygame.init()
screen = pygame.display.set_mode((1400, 800))
pygame.display.set_caption("iprio")
clock = pygame.time.Clock()

# Character
player_x = 60
player_y = 515
player_w = 25
player_h = 40
speed = 2


# แรงโน้มถ่วงการกระโดด
velocity_y = 0
gravity = 0.8
jump_power = -15
on_ground = False
jump_count = 0
GROUND_Y = 600
MAX_JUMPS = 2

platforms_x = [
    # pygame.Rect(400, 400,174 , 32),
    pygame.Rect(137, 456,174 , 32),
    pygame.Rect(411, 380,174 , 32), 
    pygame.Rect(138, 248,174 , 32), 
    pygame.Rect(800, 110,158 , 490), 
]
platforms_y = [
    pygame.Rect(100, 400, 200, 30), 
]
platforms_speeds_x = [3,3,3,3]
platforms_ranges_x = [(137,800),(411,591),(138,800),(800,1200)]
# platforms_ranges_x = [(137,800), (0,0), (0,0), (0,0)]

platforms_speeds_y = [0]
# platforms_ranges_y = [0]
platforms_ranges_y = [(0,0)]

all_platforms = platforms_x + platforms_y

### Function ###
def drawplayer(x, y, w, h):
    """เขียนตัวละคร"""
    pygame.draw.rect(screen, (35, 161, 81), (x, y, w, h))
    
def keep_in_screen(x, w, screen_width):
    """กันตัวละครหลุดขอบจอ"""
    if x < 0:
        x = 0
    if x > screen_width - w:
        x = screen_width - w
    return x

def draw_ground():
    pygame.draw.rect(screen, (139, 69, 19), (0, GROUND_Y + player_h, 1400, 200))

def draw_platforms(plat_list):
    for plat in plat_list:
        pygame.draw.rect(screen, (0, 255, 100), plat)

def move_platforms_x(plat_list, speeds, ranges):
    for i in range(len(plat_list)):
        plat_list[i].x += speeds[i]
        left_limit, right_limit = ranges[i]
        if plat_list[i].left < left_limit:
            plat_list[i].left = left_limit
            speeds[i] = -speeds[i]
        if plat_list[i].right > right_limit:
            plat_list[i].right = right_limit
            speeds[i] = -speeds[i]
    return speeds

def move_platforms_y(plat_list, speeds, ranges):
    for i in range(len(plat_list)):
        plat_list[i].y += speeds[i]
        top_limit, bottom_limit = ranges[i]
        if plat_list[i].top < top_limit:
            plat_list[i].top = top_limit
            speeds[i] = -speeds[i]
        if plat_list[i].bottom > bottom_limit:
            plat_list[i].bottom = bottom_limit
            speeds[i] = -speeds[i]
    return speeds

def push_by_platforms_x(x, y, w, h, plat_list, plat_dx, standing_on):
    for i in range(len(plat_list)):
        plat = plat_list[i]
        if i == standing_on or plat_dx[i] == 0:
            continue
        if pygame.Rect(x, y, w, h).colliderect(plat):
            if plat_dx[i] > 0:
                x = plat.right
            else:
                x = plat.left - w
    return x

def move_x_and_collide(x, y, w, h, keys, plat_list):
    spd = 10 if keys[pygame.K_LSHIFT] else 5
    dx = 0
    if keys[pygame.K_d]:
        dx += spd
    if keys[pygame.K_a]:
        dx -= spd
    # ------------------------
    if dx == 0:
        return x

    old_rect = pygame.Rect(x, y, w, h)
    # ------------------------

    x += dx
    player_rect = pygame.Rect(x, y, w, h)
    for plat in plat_list:
        # ------------------------
        if old_rect.colliderect(plat):
            continue
        # ------------------------
        if player_rect.colliderect(plat):
            if dx > 0:
                x = plat.left - w
            else:
                x= plat.right

            # elif dx < 0:
            #     x= plat.right

            # else:
            #     if player_rect.centerx < plat.centerx:
            #         x = plat.left - w
            #     else:
            #         x = plat.right
    return x


def move_y_and_collide(x, y, w, h, velocity_y, jump_count, on_ground, plat_list, plat_dy):
    old_top = y
    old_bottom = y + h
    
    velocity_y += gravity
    y += velocity_y

    on_ground = False
    standing_on = -1
    
    for i in range(len(plat_list)):
        plat = plat_list[i]
        overlap_x = x + w > plat.left and x < plat.right
        if not overlap_x:
            continue

        old_plat_top = plat.top - plat_dy[i]
        old_plat_bottom = plat.bottom - plat_dy[i]

        # if velocity_y >= 0 and old_bottom <= plat.top and y + h >= plat.top :
        #     y = plat.top - h 
        #     velocity_y = 0
        #     on_ground = True
        #     jump_count = 0
        #     standing_on = i
        # elif velocity_y < 0 and old_top >= plat.bottom and y <= plat.bottom:
        #     y = plat.bottom
        #     velocity_y = 0
        if old_bottom <= max(plat.top, old_plat_top) and y + h >= plat.top:
            y = plat.top - h 
            velocity_y = 0
            on_ground = True
            jump_count = 0
            standing_on = i
        elif old_top >= min(plat.bottom, old_plat_bottom) and y < plat.bottom:
            y = plat.bottom
            velocity_y = max(0, plat_dy[i])
    if y >= GROUND_Y:
        y = GROUND_Y
        velocity_y = 0
        on_ground = True
        jump_count = 0
    return y, velocity_y, jump_count, on_ground, standing_on

def jump(velocity_y, jump_count, on_ground):
    if jump_count < MAX_JUMPS:
        velocity_y = jump_power
        jump_count += 1
        on_ground = False
    return velocity_y, jump_count, on_ground

standing_on = -1 
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
      # กระโดด
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                velocity_y, jump_count, on_ground = jump(velocity_y, jump_count, on_ground)
              
    keys = pygame.key.get_pressed()
        
    old_plat_y = [plat.y for plat in platforms_y]
    old_plat_x = [plat.x for plat in platforms_x]
    move_platforms_y(platforms_y, platforms_speeds_y, platforms_ranges_y)
    move_platforms_x(platforms_x, platforms_speeds_x, platforms_ranges_x)
   
    # ------------------------
    plat_dx = ([platforms_x[i].x - old_plat_x[i] for i in range(len(platforms_x))] + [0] * len(platforms_y))
    plat_dy = ([0] * len(platforms_x) + [platforms_y[i].y - old_plat_y[i] for i in range(len(platforms_y))])
    # ------------------------
    if standing_on != -1:
        # player_y += platforms[standing_on].y - old_plat_y[standing_on]
        player_x += plat_dx[standing_on]
        player_y += plat_dy[standing_on]


    player_x = push_by_platforms_x(player_x, player_y, player_w, player_h, all_platforms, plat_dx, standing_on)
    player_x = move_x_and_collide(player_x, player_y, player_w, player_h, keys, all_platforms)
    player_y, velocity_y, jump_count, on_ground, standing_on  = move_y_and_collide(player_x, player_y, player_w, player_h, velocity_y, jump_count, on_ground, all_platforms, plat_dy)

    #######################
   

    
    
    player_x = keep_in_screen(player_x, player_w, 1400)
    screen.fill((201, 255, 255))
    draw_ground()
    draw_platforms(platforms_x)
    draw_platforms(platforms_y)
    drawplayer(player_x, player_y, player_w, player_h)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
