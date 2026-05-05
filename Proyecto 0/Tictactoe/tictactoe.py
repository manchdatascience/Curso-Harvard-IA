"""
CS50 AI - Tic-Tac-Toe
SOLO LAS FUNCIONES - No poner código de juego aquí
"""

import math
import copy

X = "X"
O = "O"
EMPTY = None

def initial_state():
    """Devuelve el estado inicial del tablero."""
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]

def player(board):
    """Devuelve qué jugador tiene el turno (X o O)."""
    x_count = 0
    o_count = 0
    
    for row in board:
        for cell in row:
            if cell == X:
                x_count += 1
            elif cell == O:
                o_count += 1
    
    if x_count == o_count:
        return X
    else:
        return O

def actions(board):
    """Devuelve un conjunto de todos los movimientos posibles."""
    possible_actions = set()
    
    for i in range(3):
        for j in range(3):
            if board[i][j] == EMPTY:
                possible_actions.add((i, j))
    
    return possible_actions

def result(board, action):
    """Devuelve el nuevo tablero después de realizar el movimiento."""
    if action not in actions(board):
        raise Exception("Movimiento no válido")
    
    new_board = copy.deepcopy(board)
    i, j = action
    new_board[i][j] = player(board)
    
    return new_board

def winner(board):
    """Devuelve el ganador del tablero (X, O, o None)."""
    # Filas
    for i in range(3):
        if board[i][0] == board[i][1] == board[i][2] and board[i][0] is not None:
            return board[i][0]
    
    # Columnas
    for j in range(3):
        if board[0][j] == board[1][j] == board[2][j] and board[0][j] is not None:
            return board[0][j]
    
    # Diagonales
    if board[0][0] == board[1][1] == board[2][2] and board[0][0] is not None:
        return board[0][0]
    
    if board[0][2] == board[1][1] == board[2][0] and board[0][2] is not None:
        return board[0][2]
    
    return None

def terminal(board):
    """Devuelve True si el juego terminó."""
    if winner(board) is not None:
        return True
    
    for row in board:
        if EMPTY in row:
            return False
    
    return True

def utility(board):
    """Devuelve la utilidad del tablero."""
    win = winner(board)
    
    if win == X:
        return 1
    elif win == O:
        return -1
    else:
        return 0

def minimax(board):
    """Devuelve el movimiento óptimo para el jugador actual."""
    if terminal(board):
        return None
    
    current_player = player(board)
    
    if current_player == X:
        best_value = -math.inf
        best_move = None
        
        for action in actions(board):
            value = min_value(result(board, action))
            
            if value > best_value:
                best_value = value
                best_move = action
    else:
        best_value = math.inf
        best_move = None
        
        for action in actions(board):
            value = max_value(result(board, action))
            
            if value < best_value:
                best_value = value
                best_move = action
    
    return best_move

def max_value(board):
    """Función para el jugador MAX (X)."""
    if terminal(board):
        return utility(board)
    
    v = -math.inf
    for action in actions(board):
        v = max(v, min_value(result(board, action)))
    return v

def min_value(board):
    """Función para el jugador MIN (O)."""
    if terminal(board):
        return utility(board)
    
    v = math.inf
    for action in actions(board):
        v = min(v, max_value(result(board, action)))
    return v