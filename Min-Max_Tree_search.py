#게임 구현
PLAYER = 'X'
AI = 'O'
Empty = ' '

"""
board = [[Empty] * 3] * 3
print(board)
board[1][1] = 'X'
print(board)
""" # 안됨

board = [[Empty] * 3 for _ in range(3)]
print(board)
board[1][1] = 'X'
print(board)

#게임판 출력
def print_board(board):
    for row in board:
        print(' | '.join(row))
        print('-' * 9)

print_board(board)

#이긴사람 확인
def check_winner(board, player):
    #행 체크
    for row in board:
        if all([cell == player for cell in row]):
            return True

    #열 체크
    for col in range(3):
        if all(board[row][col] == player for row in range(3)):
            return True

    #대각선 체크
    if all(board[i][i] == player for i in range(3)) or all(board[i][2-i] == player for i in range(3)):
        return True

    return False

board = [[PLAYER, PLAYER, PLAYER],
         [Empty, Empty, AI],
         [AI, AI, Empty]]

print(check_winner(board, PLAYER))
print(check_winner(board, AI))

#게임판이 가득 차 있는지
def is_full(board):
    """
    if all(board[row][col] != Empty for row in range(3) for col in range(3)):
       return True
    return False
    """
    return all(cell != Empty for row in board for cell in row)

print(is_full(board))

#돌을 두기
def player_move(board, player):
    while True:
        row = int(input('행 번호를 입력하세요, (0, 1, 2):'))
        col = int(input('열 번호를 입력하세요, (0, 1, 2):'))
        if 0 <= row < 3 and 0 <= col < 3 and board[row][col] == Empty:
            board[row][col] = player
            break
        else:
            print('유효하지 않는 값입니다. 다시 입력하세요.')

player_move(board, PLAYER)
print_board(board)

#2인용 게임
def main_two_player():
    board = [[Empty] * 3 for _ in range(3)]
    print_board(board)

    while True:
        #Player1 move
        print('Player 1 move')
        player_move(board, 'X')
        print_board(board)
        if check_winner(board, 'X'):
            print('Player 1 win')
            break
        if is_full(board):
            print('Draw')
            break

        #Player2 move
        print('Player 2 move')
        player_move(board, 'O')
        print_board(board)
        if check_winner(board, 'O'):
            print('Player 2 win')
            break
        if is_full(board):
            print('Draw')
            break

main_two_player()

#min-max algorithm
def minimax(board, is_maximizing):
    if check_winner(board, AI):
        return 1
    if check_winner(board, PLAYER):
        return -1
    if is_full(board):
        return 0
    
    if is_maximizing:
        #max
        best_score = -1e9
        for row in range(3):
            for col in range(3):
                if board[row][col] == Empty:
                    board[row][col] = AI
                    score = minimax(board, False)
                    board[row][col] = Empty
                    best_score = max(score, best_score)
        return best_score
    else:
        #min
        best_score = 1e9
        for row in range(3):
            for col in range(3):
                if board[row][col] == Empty:
                    board[row][col] = PLAYER
                    score = minimax(board, True)
                    board[row][col] = Empty
                    best_score = min(score, best_score)
        return best_score

#AI    
def ai_move(board):
    best_score = -1e9
    move = None
    for row in range(3):
        for col in range(3):
            if board[row][col] == Empty:
                board[row][col] = AI
                score = minimax(board, False)
                board[row][col] = Empty
                if score > best_score:
                    best_score = score
                    move = (row, col)
    if move:
        board[move[0]][move[1]] = AI

#AI와 게임
def main_ai():
    board = [[Empty] * 3 for _ in range(3)]
    print_board(board)

    while True:
        #Player move
        print('Player 1 move')
        player_move(board, 'X')
        print_board(board)
        if check_winner(board, 'X'):
            print('Player 1 win')
            break
        if is_full(board):
            print('Draw')
            break

        #AI move
        print('AI move')
        ai_move(board)
        print_board(board)
        if check_winner(board, AI):
            print('AI win')
            break
        if is_full(board):
            print('Draw')
            break

main_ai()

#알파-베타 가지치기
def minimax_ab(board, is_maximizing, alpha, beta):
    if check_winner(board, AI):
        return 1
    if check_winner(board, PLAYER):
        return -1
    if is_full(board):
        return 0
    
    if is_maximizing:
        #max
        best_score = -1e9
        for row in range(3):
            for col in range(3):
                if board[row][col] == Empty:
                    board[row][col] = AI
                    score = minimax_ab(board, False, alpha, beta)
                    board[row][col] = Empty
                    best_score = max(score, best_score)
                    alpha = max(alpha, best_score)
                    if beta <= alpha:
                        break
        return best_score
    else:
        #min
        best_score = 1e9
        for row in range(3):
            for col in range(3):
                if board[row][col] == Empty:
                    board[row][col] = PLAYER
                    score = minimax_ab(board, True, alpha, beta)
                    board[row][col] = Empty
                    best_score = min(score, best_score)
                    beta = min(beta, best_score)
                    if beta <= alpha:
                        break
        return best_score
    
def ai_move_ab(board):
    best_score = -1e9
    move = None
    for row in range(3):
        for col in range(3):
            if board[row][col] == Empty:
                board[row][col] = AI
                score = minimax_ab(board, False, -1e9, 1e9)
                board[row][col] = Empty
                if score > best_score:
                    best_score = score
                    move = (row, col)
    if move:
        board[move[0]][move[1]] = AI

def main_ai_ab():
    board = [[Empty] * 3 for _ in range(3)]
    print_board(board)

    while True:
        #Player move
        print('Player 1 move')
        player_move(board, 'X')
        print_board(board)
        if check_winner(board, 'X'):
            print('Player 1 win')
            break
        if is_full(board):
            print('Draw')
            break

        #AI move
        print('AI move')
        ai_move_ab(board)
        print_board(board)
        if check_winner(board, AI):
            print('AI win')
            break
        if is_full(board):
            print('Draw')
            break

main_ai_ab()

### two ai game
#AI 1 algorithm
def minimax_ab_rev(board, is_maximizing, alpha, beta):
    if check_winner(board, AI):
        return -1
    if check_winner(board, PLAYER):
        return 1
    if is_full(board):
        return 0
    
    if is_maximizing:
        #max
        best_score = -1e9
        for row in range(3):
            for col in range(3):
                if board[row][col] == Empty:
                    board[row][col] = AI
                    score = minimax_ab_rev(board, False, alpha, beta)
                    board[row][col] = Empty
                    best_score = max(score, best_score)
                    alpha = max(alpha, best_score)
                    if beta <= alpha:
                        break
        return best_score
    else:
        #min
        best_score = 1e9
        for row in range(3):
            for col in range(3):
                if board[row][col] == Empty:
                    board[row][col] = PLAYER
                    score = minimax_ab_rev(board, True, alpha, beta)
                    board[row][col] = Empty
                    best_score = min(score, best_score)
                    beta = min(beta, best_score)
                    if beta <= alpha:
                        break
        return best_score

def ai_move_ab_rev(board):
    best_score = -1e9
    move = None
    for row in range(3):
        for col in range(3):
            if board[row][col] == Empty:
                board[row][col] = 'X'
                score = minimax_ab_rev(board, False, -1e9, 1e9)
                board[row][col] = Empty
                if score > best_score:
                    best_score = score
                    move = (row, col)
    if move:
        board[move[0]][move[1]] = 'X'

#two ai game
def main_two_ai_ab():
    board = [[Empty] * 3 for _ in range(3)]
    print_board(board)

    while True:
        #AI 1 move
        print('AI 1 move')
        ai_move_ab_rev(board)
        print_board(board)
        if check_winner(board, 'X'):
            print('AI 1 win')
            break
        if is_full(board):
            print('Draw')
            break

        #AI 2 move
        print('AI 2 move')
        ai_move_ab(board)
        print_board(board)
        if check_winner(board, AI):
            print('AI 2 win')
            break
        if is_full(board):
            print('Draw')
            break

main_two_ai_ab()