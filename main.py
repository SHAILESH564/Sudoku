import pygame
import random
import copy
import time


pygame.init()
pygame.display.set_caption("SUDOKU")

WIDTH = 800
HEIGHT = 600
FPS = 60
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
font = pygame.font.Font(None, 32)
small_font = pygame.font.Font(None, 20)
font.set_bold(False)

# Size of a single cell
SQUARE_SIZE = 60

seed = time.time_ns() 
random.seed(seed)

selected = None
menu_flag = True
run = True
start = True
win = False
num = 0
mouse_pos = None
solution = False

create = False 

value = list(range(1, 10))
unfilled_cell = set()
hint_yes = set()

difficulty = "EASY"
hint = "NO"

TRANSPARENT_SCREEN = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

def create_board():
    # Create a 9x9 Sudoku board initialized with zeros
    return [[0 for _ in range(9)] for _ in range(9)]

board = create_board()
solved_board = None

# Sudoku Logic
def is_valid(board, row, col, num):
    #This function checks if a number is rightly placed without violating any sudoku rules
    # hint_yes stores the position of conflicting number already placed, if hint option selected "YES"
    global hint_yes
    hint_yes.clear()
    is_valid_bool = True

    # Check if num is not in the current row
    for i in range(9):
        if num == board[row][i]:
            hint_yes.add((row, i))
            is_valid_bool = False

     # Check if num is not in the current column    
    for i in range(9):
        if num == board[i][col]:
            hint_yes.add((i, col))
            is_valid_bool = False

    # Check if num is not in the current 3x3 subgrid 
    start_row = row - row % 3
    start_col = col - col % 3
    for i in range(3):
        for j in range(3):
            if board[i + start_row][j + start_col] == num:
                hint_yes.add((i + start_row, j + start_col))
                is_valid_bool = False   
    return is_valid_bool

def put_random_seed(board, cells, count = 12):
    # Randomly fill 12 positions in the board to get random puzzle every time
    random.shuffle(cells)
    nums = value[:]
    random.shuffle(nums)
    placed = 0
    for row, col in cells:
        for num in nums:
            if is_valid(board, row, col, num):
                board[row][col] = num
                placed += 1
                break
        if placed >= count:
            break
    return board

def solve_sudoku(board, randomize = False, cells = None):
    # Solve the sudoku which has 12 random position filled
    # randomize option is there because if it false then it can solve any sudoku,
    # if true, it still can solve but takes long time but it can be used as generator
    if cells is None:
        cells = [(r, c) for r in range(9) for c in range(9)]
        if randomize:
            board = put_random_seed(board, cells)

    row, col = -1, -1
    for i in range(81):
        row, col = divmod(i, 9)
        nums = value[:]
        if randomize:
            random.shuffle(nums)
        if board[row][col] == 0:
            for num in nums:
                if is_valid(board, row, col, num):
                    board[row][col] = num
                    if solve_sudoku(board, randomize, cells):
                        return True
                    board[row][col] = 0  # backtrack
            return False    
    return True

def has_empty_cell(board):
    # checks it board has any empty cell
    for i in range(81):
        row, col = divmod(i, 9)
        if board[row][col] == 0:
            return True
    return False

def is_unique_sol(board):
    # checks if the board has only one solution, if not the discard the number
    # it goes through every combination
    solution = 0
    copy_board = copy.deepcopy(board)

    def backtrack():
        nonlocal solution
        if solution > 1:
            return 

        for i in range(81):
            row, col = divmod(i, 9)
            if copy_board[row][col] == 0:
                for num in value:
                    if is_valid(copy_board, row, col, num):
                        copy_board[row][col] = num
                        # if copy_board is completely filled it has a solution
                        if not has_empty_cell(copy_board):
                            solution += 1
                        else:
                            backtrack()
                        copy_board[row][col] = 0
                return
    backtrack()
    return solution == 1

def dig_holes_board(board, holes):
    # Randomly remove cells based on the number of holes provided
    # to create a unique puzzle
    count = 0
    while count < holes:
        row = random.randint(0, 8)
        col = random.randint(0, 8)

        if board[row][col] != 0:
            backup = board[row][col]
            board[row][col] = 0
            # check if it has only one solution, otherwise dig some other cell
            if is_unique_sol(board):
                count += 1
            else:
                board[row][col] = backup

def start_sudoku(holes):
    global solved_board
    # Start creating a sudoku puzzle
    board = create_board()
    solve_sudoku(board, randomize = True)
    # save the solution to the solved board
    solved_board = copy.deepcopy(board)
    dig_holes_board(board, holes)
    hint_yes.clear()
    return board

def get_unfilled_cell():
    global unfilled_cell
    # Store all the unfilled cell 
    # can also store in dig_holes_board func if unique_soln is found
    for i in range(81):
        row, col = divmod(i, 9)
        if board[row][col] == 0:
            unfilled_cell.add((row, col))

def check_win():
    # Check for win
    for row, num_row in enumerate(board):
        for col, num in enumerate(num_row):
            if solved_board[row][col] != num:
                return False   
    return True


# Graphics
def draw_solution_board():
    # Draw solution on the side (small)
    starting_x = SQUARE_SIZE * 9 + 20
    starting_y = SQUARE_SIZE * 3 
    cell_size = 20
    grid_size = cell_size * 9
    for i in range(10):
        x = i * cell_size + starting_x
        y = i * cell_size + starting_y
        pygame.draw.line(SCREEN, (0, 0, 0), (x, starting_y), (x, grid_size + starting_y), 2 if i%3 else 4)
        pygame.draw.line(SCREEN, (0, 0, 0), (starting_x, y), (grid_size + starting_x, y), 2 if i%3 else 4)

    for i in range(81):
            row, col = divmod(i, 9)
            num = solved_board[row][col]
            num_color = (0, 0, 0)

            num_text = small_font.render(str(num), True, num_color)
            text_rect = num_text.get_rect(center=(col * cell_size + cell_size // 2 + starting_x, row * cell_size + cell_size // 2 + starting_y))
            SCREEN.blit(num_text, text_rect)
pygame.display.update()

def draw_board(board):
    global menu_flag, mouse_pos, difficulty, hint, TRANSPARENT_SCREEN, start, run, unfilled_cell, win, solution
    SCREEN.fill((255, 255, 255))
    # Empty sudoku
    for i in range(10):
        x = i * SQUARE_SIZE
        y = 9 * SQUARE_SIZE
        pygame.draw.line(SCREEN, (0, 0, 0), (x, 0), (x, y), 2 if i%3 else 4)
        pygame.draw.line(SCREEN, (0, 0, 0), (0, x), (y, x), 2 if i%3 else 4)
    # Menu Option
    if menu_flag:
        TRANSPARENT_SCREEN.fill((0,0,0,220))
        # Start screen on top of transpaernt screen
        start_screen = pygame.Surface((SQUARE_SIZE * 5, SQUARE_SIZE * 7), pygame.SRCALPHA)
        start_screen.fill((255, 192, 203, 180))
        button_colors = {
                "EASY": {"default": (0, 0, 0), "clicked": "cadetblue1"}, 
                "MEDIUM": {"default": (0, 0, 0), "clicked": "cadetblue1"}, 
                "HARD": {"default": (0, 0, 0), "clicked": "cadetblue1"},   
            }
        hint_colors = {
            "NO": {"default": (0, 0, 0), "clicked": "cadetblue1"},
            "YES": {"default": (0, 0, 0), "clicked": "cadetblue1"},        
        }
        if not start: # Game started inside menu
            # Restart game
            restart_render = font.render("Restart", True, "blanchedalmond")
            restart_rect = restart_render.get_rect(center=(SQUARE_SIZE * 3 - SQUARE_SIZE // 2 , SQUARE_SIZE ))
            start_screen.blit(restart_render, restart_rect)
            # go Back
            back_render = font.render("Back (ESC)", True, "blanchedalmond")
            back_rect = back_render.get_rect(center=(SQUARE_SIZE * 3 - SQUARE_SIZE // 2, SQUARE_SIZE * 2 ))
            back_rect = back_rect.inflate(20, 20)
            start_screen.blit(back_render, back_rect)
            # Get solution
            get_solved_puzzle_render = font.render("Solution", True, "blanchedalmond")
            get_solved_puzzle_rect = get_solved_puzzle_render.get_rect(center=(SQUARE_SIZE * 3 - SQUARE_SIZE // 2, SQUARE_SIZE * 3))
            get_solved_puzzle_rect = get_solved_puzzle_rect.inflate(20, 20)
            start_screen.blit(get_solved_puzzle_render, get_solved_puzzle_rect)
            # Quit
            quit_render = font.render("QUIT", True, "red")
            quit_rect = quit_render.get_rect(center=(SQUARE_SIZE * 3 - SQUARE_SIZE // 2, SQUARE_SIZE * 4))
            quit_rect = quit_rect.inflate(20, 20)
            start_screen.blit(quit_render, quit_rect)

            if mouse_pos: # Check Collisions
                if restart_rect.collidepoint(mouse_pos):
                    start = True
                    win = False
                    solution = False
                elif back_rect.collidepoint(mouse_pos):
                    menu_flag = False
                elif quit_rect.collidepoint(mouse_pos):
                    menu_flag = False
                    run = False   
                elif get_solved_puzzle_rect.collidepoint(mouse_pos):
                    solution = True
                    menu_flag = False
        else:
            # Select difficulty
            difficuly_render = font.render("Select Difficulty", True, "blanchedalmond")
            difficuly_rect = difficuly_render.get_rect(center=(SQUARE_SIZE * 3 - SQUARE_SIZE // 2 , SQUARE_SIZE // 2))
            start_screen.blit(difficuly_render, difficuly_rect)

            easy_color = (
                button_colors["EASY"]["clicked"] if difficulty == "EASY" 
                else button_colors["EASY"]["default"]
            )
            # Easy
            difficuly_render_opt_esy = font.render("EASY", True, easy_color)
            difficuly_rect_opt_esy = difficuly_render_opt_esy.get_rect(center=(SQUARE_SIZE * 3 - SQUARE_SIZE // 2, SQUARE_SIZE + SQUARE_SIZE // 2))
            start_screen.blit(difficuly_render_opt_esy, difficuly_rect_opt_esy)

            medium_color = (
                button_colors["MEDIUM"]["clicked"] if difficulty == "MEDIUM" 
                else button_colors["MEDIUM"]["default"]
            )
            # Medium
            difficuly_render_opt_med = font.render("MEDIUM", True, medium_color)
            difficuly_rect_opt_med = difficuly_render_opt_med.get_rect(center=(SQUARE_SIZE * 3 - SQUARE_SIZE // 2, SQUARE_SIZE * 2 ))
            start_screen.blit(difficuly_render_opt_med, difficuly_rect_opt_med)

            hard_color = (
                button_colors["HARD"]["clicked"] if difficulty == "HARD" 
                else button_colors["HARD"]["default"]
            )
            # Hard
            difficuly_render_opt_hrd = font.render("HARD", True, hard_color)
            difficuly_rect_opt_hrd = difficuly_render_opt_hrd.get_rect(center=(SQUARE_SIZE * 3 - SQUARE_SIZE // 2, SQUARE_SIZE * 2 + SQUARE_SIZE // 2))
            start_screen.blit(difficuly_render_opt_hrd, difficuly_rect_opt_hrd)
            # Get hint
            hint_render = font.render("Want Hints?", True, "blanchedalmond")
            hint_rect = hint_render.get_rect(center=(SQUARE_SIZE * 3 - SQUARE_SIZE // 2, SQUARE_SIZE * 3 + SQUARE_SIZE // 2))
            start_screen.blit(hint_render, hint_rect)

            hint_colors_yes = (hint_colors["YES"]["clicked"] if hint == "YES" else hint_colors["YES"]["default"])

            hint_render_yes = font.render("YES", True, hint_colors_yes)
            hint_rect_yes = hint_render_yes.get_rect(center=(SQUARE_SIZE * 2 - SQUARE_SIZE // 2, SQUARE_SIZE * 4 + SQUARE_SIZE // 2))
            hint_rect_yes = hint_rect_yes.inflate(20, 20)
            start_screen.blit(hint_render_yes, hint_rect_yes)

            hint_colors_no = (hint_colors["NO"]["clicked"] if hint == "NO" else hint_colors["NO"]["default"])
            hint_render_no = font.render("NO", True, hint_colors_no)
            hint_rect_no = hint_render_no.get_rect(center=(SQUARE_SIZE * 4 - SQUARE_SIZE // 2, SQUARE_SIZE * 4 + SQUARE_SIZE // 2))
            hint_rect_no = hint_rect_no.inflate(20, 20)
            start_screen.blit(hint_render_no, hint_rect_no)
            # Start the game
            start_render = font.render("Start", True, "blanchedalmond")
            start_rect = start_render.get_rect(center=(SQUARE_SIZE * 3 - SQUARE_SIZE // 2, SQUARE_SIZE * 5 + SQUARE_SIZE // 2))
            start_rect = start_rect.inflate(20, 20)
            start_screen.blit(start_render, start_rect)

            # Quit
            quit_render = font.render("QUIT", True, "red")
            quit_rect = quit_render.get_rect(center=(SQUARE_SIZE * 3 - SQUARE_SIZE // 2, SQUARE_SIZE * 6 + SQUARE_SIZE // 2))
            quit_rect = quit_rect.inflate(20, 20)
            start_screen.blit(quit_render, quit_rect)

            if mouse_pos: # check collision
                if difficuly_rect_opt_esy.collidepoint(mouse_pos):
                    difficulty = "EASY"
                elif difficuly_rect_opt_med.collidepoint(mouse_pos):
                    difficulty = "MEDIUM"
                elif difficuly_rect_opt_hrd.collidepoint(mouse_pos):
                    difficulty = "HARD"
                elif hint_rect_no.collidepoint(mouse_pos):
                    hint = "NO"
                elif hint_rect_yes.collidepoint(mouse_pos):
                    hint = "YES"
                elif start_rect.collidepoint(mouse_pos):
                    if difficulty is not None:
                        start = False
                        menu_flag = False
                        mouse_pos = None
                        unfilled_cell.clear()
                        create_sudoku()
                        
                elif quit_rect.collidepoint(mouse_pos):
                    menu_flag = False
                    run = False   

        TRANSPARENT_SCREEN.blit(start_screen, (SQUARE_SIZE * 4, SQUARE_SIZE * 2))

        SCREEN.blit(TRANSPARENT_SCREEN, (0,0))   
    else: # Inside game
    # Draw the numbers in the Sudoku grid
        for i in range(81):
            row, col = divmod(i, 9)
            num = board[row][col]
            num_color = (0, 0, 0)
            if num != 0:
                if hint == "YES":
                    if (row, col) in hint_yes:
                        num_color = "red" # Highlight red the conflicting nums
                if (row, col) in unfilled_cell:
                    num_color = "darkorange2" # The ones we fill

                num_text = font.render(str(num), True, num_color)
                text_rect = num_text.get_rect(center=(col * SQUARE_SIZE + SQUARE_SIZE // 2, row * SQUARE_SIZE + SQUARE_SIZE // 2))
                SCREEN.blit(num_text, text_rect)
        
        if selected: # any cell we click
            pygame.draw.rect(SCREEN, (255, 215, 0), (selected[1] * SQUARE_SIZE, selected[0] * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE), 2)

        SCREEN.blit(font.render("Difficuly: "+ difficulty, True, (0,0,0)), (SQUARE_SIZE * 9 + 20, SQUARE_SIZE // 2))
        SCREEN.blit(font.render("Hint: " + hint, True, (0,0,0)), (SQUARE_SIZE * 9 + 20,SQUARE_SIZE + SQUARE_SIZE // 2))
        if win: # Print win
            SCREEN.blit(font.render("You Won!!!", True, (0,0,0)), (SQUARE_SIZE * 9 + 50,SQUARE_SIZE * 2 + SQUARE_SIZE // 2))
        if solution: # print solution
            draw_solution_board()
    pygame.display.update()

def create_sudoku():
    # Create the board 
    global board
    holes = {
        "EASY" : 12,
        "MEDIUM" : 28,
        "HARD" : 40
    }
    board = start_sudoku(holes.get(difficulty, 12))
    get_unfilled_cell()

def handel_menu_pos(pos):
    # Handle the menu co-ordinates on the board
    offset_x = pos[0] - SQUARE_SIZE * 4
    offset_y = pos[1] - SQUARE_SIZE * 2
    if offset_x < 0:
        offset_x = 0
    if offset_y < 0:
        offset_y = 0
    return (offset_x, offset_y)
    
def handle_pos(pos):
    global selected
    # Return the row and col from the mouse pos
    x, y = pos
    if x > 9 * SQUARE_SIZE or y > 9 * SQUARE_SIZE:
        return
    row = y // SQUARE_SIZE
    col = x // SQUARE_SIZE
    pre_select = (row, col)
    # click once select a cell, click twice same cell it is unselected
    if selected and selected == pre_select:
        selected = None
    else:
    # click another cell select it
        selected = (row, col)

def menu():
    global menu_flag, board, mouse_pos, run
    while menu_flag: # run menu loop
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                menu_flag = False
                run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if not start: # if not the start of game
                        menu_flag = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = handel_menu_pos(event.pos)
                # mouse_pos = event.pos
        draw_board(board)
        mouse_pos = None

def main():
    # Starting of the game
    global num, menu_flag, board, run, difficulty, win
    clock = pygame.time.Clock()
    SCREEN.fill((255, 255, 255))  # Clear the screen with white
    
    run = True
    # main loop
    while run:
        clock.tick(FPS)
        
        if menu_flag: # The start menu 
            menu()
            continue

        draw_board(board) # Draw the Sudoku board
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: # if left mouse button clicked
                handle_pos(event.pos)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: # Escape
                    menu_flag = True
                    continue
                if selected != None and event.unicode.isdigit(): # Numbers
                    if selected in unfilled_cell: # only those which are left 
                        num = int(event.unicode)
                        board[selected[0]][selected[1]] = num # Place in the board
                        is_valid(board, selected[0], selected[1], num) # Check to store hint_yes
                        if not has_empty_cell(board):
                            if check_win():
                                win = True
        pygame.display.flip()  # Update the display
    pygame.quit()

main()