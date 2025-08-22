import random
import time
import copy

seed = time.time_ns() 
random.seed(seed)

values = list(range(1, 10))

def create_board():
    # Create a 9x9 Sudoku board initialized with zeros
    return [[0 for _ in range(9)] for _ in range(9)]

def print_board(board):
    # Print the Sudoku board in a readable format
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                print('.', end=' ')
            else:
                print(board[row][col], end=' ')
            if (col + 1) % 3 == 0 and col < 8:
                print('|', end=' ')
        if (row + 1) % 3 == 0 and row < 8:
            print()
            print('-' * 21)
        else:
            print()
    print()

def is_valid(board, row, col, num):
    # Check if the number is valid to be placed at board[row][col]
    # Check if num is not in the current row
    for i in range(9):
        if board[row][i] == num:
            return False
        
    # Check if num is not in the current column
    for i in range(9):
        if board[i][col] == num:
            return False
        
    # Check if num is not in the current 3x3 subgrid
    start_row = row - row % 3
    start_col = col - col % 3 
    for i in range(3):
        for j in range(3):
            if board[i + start_row][j + start_col] == num:
                return False
    return True

def solve_sudoku_helper(board, row, col):
    # recursive function same as solve_soduku 
    # it takes the current row and column as parameters
    # Only for solving the Sudoku not for generating it

    # base case: if we reach the end of the board
    if row == 9:
        return True
    # if we reach the end of the row, move to the next row
    if col == 9:
        return solve_sudoku_helper(board, row + 1, 0)
    # if the cell is already filled, move to the next cell
    if board[row][col] != 0:
        return solve_sudoku_helper(board, row, col + 1)
    
    for num in range(1, 10):
        if is_valid(board, row, col, num):
            board[row][col] = num
            if solve_sudoku_helper(board, row, col + 1):
                return True
            board[row][col] = 0  # backtrack:
    return False

def random_put(board, count = 12):
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)
    random.shuffle(values)

    placed = 0
    for row, col in cells:
        for num in values:
            if is_valid(board, row, col, num):
                board[row][col] = num
                placed += 1
                break
        if placed >= count:
            break
    print_board(board)
    print(placed)
    return board

def solve_sudoku(board, randomize=False):
    # Solve the Sudoku board using backtracking
    # If randomize is True, shuffle the values to add randomness to the solution Useful for generating puzzles
    # if randomize is False, it will solve the given Sudoku puzzle
    
    row, col = -1, -1
    for i in range(81):
        row, col = divmod(i, 9)
        nums = values[:]
        if randomize:
            random.shuffle(nums)
        if board[row][col] == 0:
            for num in nums:
                if is_valid(board, row, col, num):
                    board[row][col] = num
                    if solve_sudoku(board, randomize):
                        return True
                    board[row][col] = 0  # backtrac k
            return False    
    return True

def has_empty_cell(board):
    # Check if there are any empty cells (0) in the board
    # Returns True if there is at least one empty cell, otherwise False
    for row in board:
        if 0 in row:
            return True
    return False

def is_unique_solution(board):
    # Check if the Sudoku board has a unique solution
    # only the unique solution is considered valid for a Sudoku puzzle
    solution = 0
    board_copy = copy.deepcopy(board)
    def backtrack():
        nonlocal solution
        if solution > 1:
            return
        
        for i in range(81):
            row, col = divmod(i, 9)
            if board_copy[row][col] == 0:
                for num in range(1, 10):
                    if is_valid(board_copy, row, col, num):
                        board_copy[row][col] = num
                        if not has_empty_cell(board_copy):
                            solution += 1
                        else:
                            backtrack()
                        board[row][col] = 0  # backtrack
                return 
    backtrack()
    return solution == 1

def dig_holes(board, holes = 8):
    # After creating a Sudoku board, this function removes a specified number of cells (holes) to create a puzzle
    # It ensures that the resulting puzzle has a unique solution
    global no_of_sol
    count = 0
    while count < holes:
        row = random.randint(0, 8)
        col = random.randint(0, 8)

        if board[row][col] != 0:
            backup = board[row][col]
            board[row][col] = 0

            if not is_unique_solution(board):
                board[row][col] = backup
            else:
                count += 1

def compare(board, solved_board):
    for i in range(81):
        row, col = divmod(i, 9)
        if board[row][col] == 0:
            return False
        if board[row][col] != solved_board[row][col]:
            return False
    return True

def create_sudoku(holes = 8):
    # Create a Sudoku puzzle by generating a filled board and then removing cells
    board = create_board()
    board = random_put(board)
    solve_sudoku(board, randomize=True)
    print_board(board)
    dig_holes(board, holes)  # Adjust the number of holes as needed
    return board

def get_unfilled_cell(board):
    unfilled_cell = set()
    for i in range(81):
        row, col = divmod(i, 9)
        if board[row][col] == 0:
            unfilled_cell.add((row, col))
    return unfilled_cell

if __name__ == "__main__":
    holes = 8  # Default number of holes
    print("Sudoko Puzzle")
    print("Please select difficult: 1.Easy 2.Medium 3.Hard: ", end="")
    difficulty = int(input())
    hint = int(input("Do you want hints? (1.yes 2.no): "))
    match difficulty:
        case 1:
            holes = 12
        case 2:
            holes = 25
        case 3:
            holes = 40
    board = create_sudoku(holes)
    print("Sudoku:")
    print_board(board)
    solved_puzzle = copy.deepcopy(board)
    solve_sudoku(solved_puzzle)
    unfilled_cell = get_unfilled_cell(board)
    while True:
        if not has_empty_cell(board) and compare(board, solved_puzzle):
            print("Congratulations! You solved the Sudoku puzzle!")
            break
        num = int(input("Enter the number: "))
        pos = (input("Enter row, col(1-9) in (row, col) format: ")).strip().split(',')
        row, col = int(pos[0]) - 1, int(pos[1]) - 1
        if not ((row, col) in unfilled_cell):
            print("Invalid position. That position is unchangable.")
            continue
        if not is_valid(board, row, col, num):
            print("Invalid num. Try again.")
            continue
        board[row][col] = num
        print_board(board)
    print_board(board)