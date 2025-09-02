import numpy as np
import random
from itertools import product

#선공의 이점을 강화한 공격중심 방법
class P1:
    def __init__(self, board, available_pieces):
        self.pieces = [(i, j, k, l) for i in range(2) for j in range(2) for k in range(2) for l in range(2)]  # 모든 말 정의
        self.board = board  # 현재 보드 상태
        self.available_pieces = available_pieces  # 사용 가능한 조각들

    def check_win(self, board):
        for col in range(4):
            if self._check_line([board[row][col] for row in range(4)]):
                return True

        for row in range(4):
            if self._check_line([board[row][col] for col in range(4)]):
                return True

        if self._check_line([board[i][i] for i in range(4)]) or self._check_line([board[i][3 - i] for i in range(4)]):
            return True

        return self._check_2x2_subgrid_win(board)

    def _check_line(self, line):
        if 0 in line:
            return False  # 완성되지 않은 줄
        characteristics = [self.pieces[idx - 1] for idx in line]
        for i in range(4):  # 동일한 특성을 체크
            if len(set(char[i] for char in characteristics)) == 1:
                return True
        return False

    def _check_2x2_subgrid_win(self, board):
        for r in range(3):
            for c in range(3):
                subgrid = [board[r][c], board[r][c + 1], board[r + 1][c], board[r + 1][c + 1]]
                if 0 not in subgrid:  # 서브그리드가 모두 채워졌는지 확인
                    characteristics = [self.pieces[idx - 1] for idx in subgrid]
                    for i in range(4):  # 동일한 특성을 체크
                        if len(set(char[i] for char in characteristics)) == 1:
                            return True
        return False

    def select_piece(self):
        if not self.available_pieces:
            # 사용 가능한 조각이 없는 경우
            print("No available pieces to select!")
            return random.choice(self.pieces)

        # 상대방(P2)의 승리 가능성을 최소화하는 조각 선택
        piece_scores = {}

        for piece in self.available_pieces:
            score = 0
            for row, col in product(range(4), range(4)):
                if self.board[row][col] == 0:
                    hypothetical_board = self.board.copy()
                    hypothetical_board[row][col] = self.pieces.index(piece) + 1
                    if self.check_win(hypothetical_board):  # P2가 승리하면 점수 증가
                        score += 1
            piece_scores[piece] = score

        # 점수가 가장 낮은 말을 선택
        return min(piece_scores, key=piece_scores.get)

    def place_piece(self, selected_piece):
        # P1이 승리할 수 있는 위치를 먼저 고려
        available_locs = [(row, col) for row, col in product(range(4), range(4)) if self.board[row][col] == 0]
        for row, col in available_locs:
            hypothetical_board = self.board.copy()
            hypothetical_board[row][col] = self.pieces.index(selected_piece) + 1
            if self.check_win(hypothetical_board):  # P1이 승리할 수 있는 위치
                return row, col

        # P2의 승리를 방어하는 위치
        for row, col in available_locs:
            hypothetical_board = self.board.copy()
            hypothetical_board[row][col] = self.pieces.index(selected_piece) + 1
            for piece in self.available_pieces:
                for r, c in available_locs:
                    hypothetical_board[r][c] = self.pieces.index(piece) + 1
                    if self.check_win(hypothetical_board):  # P2가 승리할 수 있는 위치 방어
                        return row, col

        # 기본적으로 랜덤 위치 선택
        return random.choice(available_locs)

#후공의 이점을 강화한 방어적인 방법
class P2:
    def __init__(self, board, available_pieces):
        self.pieces = [(i, j, k, l) for i in range(2) for j in range(2) for k in range(2) for l in range(2)]  # 모든 말 정의
        self.board = board  # 현재 보드 상태
        self.available_pieces = available_pieces  # 사용 가능한 조각들

    def check_win(self, board):
        for col in range(4):
            if self._check_line([board[row][col] for row in range(4)]):
                return True

        for row in range(4):
            if self._check_line([board[row][col] for col in range(4)]):
                return True

        if self._check_line([board[i][i] for i in range(4)]) or self._check_line([board[i][3 - i] for i in range(4)]):
            return True

        return self._check_2x2_subgrid_win(board)

    def _check_line(self, line):
        if 0 in line:
            return False  # 완성되지 않은 줄
        characteristics = [self.pieces[idx - 1] for idx in line]
        for i in range(4):  # 동일한 특성을 체크
            if len(set(char[i] for char in characteristics)) == 1:
                return True
        return False

    def _check_2x2_subgrid_win(self, board):
        for r in range(3):
            for c in range(3):
                subgrid = [board[r][c], board[r][c + 1], board[r + 1][c], board[r + 1][c + 1]]
                if 0 not in subgrid:  # 서브그리드가 모두 채워졌는지 확인
                    characteristics = [self.pieces[idx - 1] for idx in subgrid]
                    for i in range(4):  # 동일한 특성을 체크
                        if len(set(char[i] for char in characteristics)) == 1:
                            return True
        return False

    def select_piece(self):
        if not self.available_pieces:
            # 말이 없을 경우 기본 조치를 수행
            print("No available pieces to select!")
            return random.choice(self.pieces)  # 기본값 설정

        # 상대방이 승리하지 못하도록 조각 선택
        piece_scores = {}

        for piece in self.available_pieces:
            score = 0
            for row, col in product(range(4), range(4)):
                if self.board[row][col] == 0:
                    hypothetical_board = self.board.copy()
                    hypothetical_board[row][col] = self.pieces.index(piece) + 1
                    if self.check_win(hypothetical_board):  # 상대방(P1)이 승리하면 점수 증가
                        score += 1
            piece_scores[piece] = score

        # 점수가 가장 낮은 말을 선택 (P1의 승리 가능성을 줄임)
        return min(piece_scores, key=piece_scores.get)

    def place_piece(self, selected_piece):
        # P2가 승리할 수 있는 위치를 먼저 고려
        available_locs = [(row, col) for row, col in product(range(4), range(4)) if self.board[row][col] == 0]
        for row, col in available_locs:
            hypothetical_board = self.board.copy()
            hypothetical_board[row][col] = self.pieces.index(selected_piece) + 1
            if self.check_win(hypothetical_board):  # P2가 승리할 수 있는 위치
                return row, col

        # P1의 승리를 방어하는 위치
        for row, col in available_locs:
            hypothetical_board = self.board.copy()
            hypothetical_board[row][col] = self.pieces.index(selected_piece) + 1
            for piece in self.available_pieces:
                for r, c in available_locs:
                    hypothetical_board[r][c] = self.pieces.index(piece) + 1
                    if self.check_win(hypothetical_board):  # P1이 승리할 수 있는 위치 방어
                        return row, col

        # 기본적으로 랜덤 위치 선택
        return random.choice(available_locs)