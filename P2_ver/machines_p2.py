import numpy as np
import random
from itertools import product

import time

### my_code
import copy

from math import sqrt, log

BOARD_ROWS = 4
BOARD_COLS = 4
ITERATION = 20000

board = [[0] * 4 for _ in range(4)]
pieces = [(i, j, k, l) for i in range(2) for j in range(2) for k in range(2) for l in range(2)]  # All 16 pieces
available_pieces = pieces[:]
### my_code


class P2():
    def __init__(self, board, available_pieces):
        self.pieces = [(i, j, k, l) for i in range(2) for j in range(2) for k in range(2) for l in range(2)]  # All 16 pieces
        self.board = board # Include piece indices. 0:empty / 1~16:piece
        self.available_pieces = available_pieces # Currently available pieces in a tuple type (e.g. (1, 0, 1, 0))
    
    def select_piece(self):

        mcts = MCTS_P2(self.board)

        return mcts.best_piece(ITERATION)

    def place_piece(self, selected_piece):

        mcts = MCTS_P2(self.board)

        return mcts.best_place(selected_piece, ITERATION)
    


# my_code

def is_board_full(board):
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            if board[row][col] == 0:
                return False
    return True

def check_line(line):
    if 0 in line:
        return False  # Incomplete line
    characteristics = np.array([pieces[piece_idx - 1] for piece_idx in line])
    for i in range(4):  # Check each characteristic (I/E, N/S, T/F, P/J)
        if len(set(characteristics[:, i])) == 1:  # All share the same characteristic
            return True
    return False

def check_2x2_subgrid_win(board):
    for r in range(BOARD_ROWS - 1):
        for c in range(BOARD_COLS - 1):
            subgrid = [board[r][c], board[r][c+1], board[r+1][c], board[r+1][c+1]]
            if 0 not in subgrid:  # All cells must be filled
                characteristics = [pieces[idx - 1] for idx in subgrid]
                for i in range(4):  # Check each characteristic (I/E, N/S, T/F, P/J)
                    if len(set(char[i] for char in characteristics)) == 1:  # All share the same characteristic
                        return True
    return False

def check_win(board):
    # Check rows, columns, and diagonals
    for col in range(BOARD_COLS):
        if check_line([board[row][col] for row in range(BOARD_ROWS)]):
            return True
    
    for row in range(BOARD_ROWS):
        if check_line([board[row][col] for col in range(BOARD_COLS)]):
            return True
        
    if check_line([board[i][i] for i in range(BOARD_ROWS)]) or check_line([board[i][BOARD_ROWS - i - 1] for i in range(BOARD_ROWS)]):
        return True

    # Check 2x2 sub-grids
    if check_2x2_subgrid_win(board):
        return True
    
    return False

class Node_P2:
    def __init__(self, board):
        self.board = board
        self.value = 0
        self.simulations = 0
        self.children = []
        self.parent = None
        self.player = 2 # P2 player
    
    # 가능한 위치
    def available_locs(self):
        return [(row, col) for row, col in product(range(4), range(4)) if self.board[row][col]==0]
    
    # 모든 가능한 자식 노드가 확장되었는지 확인
    def is_fully_expanded(self):
        available_locs = self.available_locs()
        return len(self.children) == len(available_locs) * len(available_locs) # 가능한 말 * 가능한 자리
    
    # UCB1
    def ucb1(self):
        if self.simulations == 0:
            return float("inf")
        return (self.value / self.simulations) + sqrt(2) * sqrt(2 * log(self.parent.simulations) / self.simulations)

    #UCB1값을 기준으로 최적의 자식 노드를 반환
    def best_child(self):
        choices = [child.ucb1() for child in self.children]
        return self.children[choices.index(max(choices))]
    
    #UCB1값을 기준으로 최악의 자식 노드를 반환
    def worst_child(self):
        choices = [child.ucb1() for child in self.children]
        return self.children[choices.index(min(choices))]

    #노드가 leaf인지 확인
    def is_terminal(self):
        if self.simulations == 0:
            return True # 한 번도 방문하지 않았을 때
        if self.get_reward() != -1:
            return True # 게임이 끝났을 때
        return False

    #승점 계산
    def get_reward(self):
        if check_win(self.board):
            if self.player == 2:
                return 1  # 'P2' 승리
            elif self.player == 1:
                return 0 # 'P1' 승리
        elif is_board_full(self.board):
            return 0 # 무승부
        else:
            return -1 # 아직 게임이 진행 중


class MCTS_P2:
    def __init__(self, board):
        self.board = board
    
    # best_piece
    def best_piece(self, simulations_number):
        tree = Node_P2(self.board)

        # partial tree(1다리만 확장) 
        selected_pieces = [tree.board[row][col] for row, col in product(range(4), range(4)) if tree.board[row][col]!=0]
        available_pieces = [(i+1) for i in range(16) if (i+1) not in selected_pieces]
        disable_pieces = []

        # 바로 지는 경우 제외
        for piece in available_pieces:
            for (x,y) in tree.available_locs():
                temp_board = copy.deepcopy(tree.board)
                temp_board[x][y] = piece
                temp_node = Node_P2(temp_board)
                temp_node.player = 3 - tree.player # change player
                if not is_board_full(temp_node.board): # 무승부가 아니고
                    if temp_node.get_reward() == 0:
                        if piece not in disable_pieces: # disable_pieces에 없으면 추가
                            disable_pieces.append(piece)
        # 패배
        if len(available_pieces) == len(disable_pieces):
            return pieces[random.choice(available_pieces) - 1]

        for piece in disable_pieces:
            available_pieces.pop(available_pieces.index(piece))

        for piece in available_pieces:
            for (x,y) in tree.available_locs():
                child_board = copy.deepcopy(tree.board)
                child_board[x][y] = piece
                child_node = Node_P2(child_board)
                child_node.parent = tree # parent 연결
                tree.children.append(child_node) # child 연결
                child_node.player = 3 - child_node.parent.player # change turn

        for _ in range(simulations_number):
            random_first_children = random.choice(tree.children) # 자식들 중에서 랜덤 선택
            node = self.selection(random_first_children)
            reward = self.simulation(node)
            self.backpropagation(node, reward)         

        min = float("inf")
        min_index = 16
        for i in range(len(tree.children)):
            if min > tree.children[i].value:
                min = tree.children[i].value
                min_index = i
            next_board = tree.children[min_index].board

        for row, col in product(range(4), range(4)):
            if self.board[row][col] != next_board[row][col]:
                best_piece_num = next_board[row][col]            

        result = pieces[best_piece_num - 1]

        return result  # 가장 많이 방문된 자식을 선택

    # best_place
    def best_place(self, piece, simulations_number):
        tree = Node_P2(self.board)
        # partial tree(1다리만 확장) 
        for (x,y) in tree.available_locs():
            child_board = copy.deepcopy(self.board)
            child_board[x][y] = pieces.index(piece) + 1
            child_node = Node_P2(child_board)
            child_node.parent = tree # parent 연결
            tree.children.append(child_node) # child 연결

        for child_node in tree.children:
            if child_node.get_reward() == 1:
                for row, col in product(range(4), range(4)):
                    if self.board[row][col] != child_node.board[row][col]:
                        result = (row, col)
                return result # 바로 이기는 방법

        for _ in range(simulations_number):
            best_first_children = tree.best_child()
            node = self.selection(best_first_children)
            reward = self.simulation(node)
            self.backpropagation(node, reward)
        
        max = 0
        max_index = 0
        for i in range(len(tree.children)):
            if max < tree.children[i].value:
                max = tree.children[i].value
                max_index = i
            next_board = tree.children[max_index].board

        for row, col in product(range(4), range(4)):
            if self.board[row][col] != next_board[row][col]:
                result = (row, col)

        return result  # 가장 많이 방문된 자식을 선택 

    #selection
    def selection(self, node):
        while not node.is_terminal():
            if not node.is_fully_expanded():
                return self.expansion(node)
            else:
                if node.get_reward() == -1: # 게임 진행중
                    node = node.best_child()
        
        return node
    
    #expansion
    def expansion(self, node):
        board = node.board
        selected_pieces = [board[row][col] for row, col in product(range(4), range(4)) if board[row][col]!=0]
        available_pieces = [(i+1) for i in range(16) if (i+1) not in selected_pieces]
        for piece in available_pieces:
            for (x,y) in node.available_locs():
                child_board = copy.deepcopy(board)
                child_board[x][y] = piece
                child_node = Node_P2(child_board)
                child_node.parent = node # parent 연결
                node.children.append(child_node) # child 연결
                child_node.player = 3 - child_node.parent.player # change turn
        return node.children[0]
    
    #simulation
    def simulation(self, node):
            if node.get_reward() != -1: # 게임이 끝났을 때
                reward = node.get_reward()
                #return reward

            turn = node.player
            board = copy.deepcopy(node.board)
            selected_pieces = [board[row][col] for row, col in product(range(4), range(4)) if board[row][col]!=0]
            available_pieces = [(i+1) for i in range(16) if (i+1) not in selected_pieces]
            available_locs = [(row, col) for row, col in product(range(4), range(4)) if board[row][col]==0]

            while True:
                if not available_pieces:
                    return 0 # 빈칸, 둘 말이 없을 때
                else:
                    rand_piece = random.choice(available_pieces)
                    available_pieces.pop(available_pieces.index(rand_piece))
                    (rand_row, rand_col) = random.choice(available_locs)
                    available_locs.pop(available_locs.index((rand_row, rand_col)))
                    board[rand_row][rand_col] = rand_piece
                    turn = 3 - turn

                if check_win(board):
                    if turn == 2:
                        reward = 1  # 'P2' 승리
                        break
                    elif turn == 1:
                        reward = 0  # 'P1' 승리
                        break

            return reward

    #backpropagation
    def backpropagation(self, node, reward):
        switch = 1
        while node is not None:
            node.simulations += 1
            if switch == 1:
                node.value += reward
            else:
                node.value += 1 - reward
            switch *= -1
            node = node.parent