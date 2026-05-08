import numpy as np  # ضروري لو استخدمتم NumPy للمصفوفة 4x4x4
from board import Board
# from ai_agent import find_best_move   # عندما تكمل AI

def get_player_input(board):
    while True:
        try:
            user_input = input("Enter your move (z, y, x) separated by comma: ")
            z, y, x = map(int, user_input.split(',')) 
            if board.is_valid_move(z, y, x):
                return z, y, x
            else:
                print("!! Invalid move. Make sure the cell is empty and coordinates are correct (0-3).")
        except ValueError:
            print("!! Invalid input. Please enter three numbers separated by commas (e.g., 1,2,3).")
        except Exception:
            print("An unexpected error occurred during input.")

def main():
    game_board = Board()
    current_player = 1  # الإنسان يبدأ

    while not game_board.is_game_over():
        game_board.print_board()
        
        if current_player == 1:
            print("\n<<< Human Player's Turn (X) >>>")
            z, y, x = get_player_input(game_board)
            game_board.make_move(z, y, x, 1)
        else:
            print("\n<<< AI Player's Turn (O). Please wait... >>>")
            # z, y, x = find_best_move(game_board)
            # game_board.make_move(z, y, x, -1)
            print(f"Move selected at: {z},{y},{x}")
        
        current_player *= -1
    
    game_board.print_board()
    
    if game_board.check_win(game_board.board, 1):
        print("🎉 Congratulations! You won the game!")
    elif game_board.check_win(game_board.board, -1):
        print("🤖 AI wins! Better luck next time.")
    else:
        print("It's a Draw! Board is full.")

if __name__ == "__main__":
    main()
