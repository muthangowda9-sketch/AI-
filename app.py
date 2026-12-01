from flask import Flask, render_template, request, jsonify
import uuid
import random
import math
import time

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

class TicTacToeGame:
    def __init__(self, ai_enabled=True, difficulty='medium'):
        self.board = [''] * 9
        self.current_player = 'X'
        self.ai_player = 'O'
        self.winner = None
        self.game_over = False
        self.moves = 0
        self.ai_enabled = ai_enabled
        self.difficulty = difficulty
        self.human_player = 'X'
        self.ai_thinking = False
        self.move_history = []

    def make_move(self, position):
        if self.game_over:
            return False, "Game is already over"
        if position < 0 or position > 8:
            return False, "Invalid position"
        if self.board[position] != '':
            return False, "Position already taken"
        
        self.board[position] = self.human_player
        self.moves += 1
        self.move_history.append({
            'player': self.human_player,
            'position': position
        })
        
        result = self.check_game_state()
        if result:
            return True, result
        
        if self.ai_enabled and not self.game_over:
            self.ai_thinking = True
            
            if self.difficulty == 'easy':
                delay = 0.3 + random.random() * 0.4
            elif self.difficulty == 'medium':
                delay = 0.6 + random.random() * 0.5
            else:
                delay = 0.8 + random.random() * 0.7
            
            time.sleep(delay)
            
            ai_move = self.get_ai_move()
            if ai_move is not None:
                self.board[ai_move] = self.ai_player
                self.moves += 1
                self.move_history.append({
                    'player': self.ai_player,
                    'position': ai_move
                })
                self.ai_thinking = False
                ai_result = self.check_game_state()
                if ai_result:
                    return True, ai_result
        
        self.ai_thinking = False
        return True, "Move made successfully"

    def check_game_state(self):
        if self.check_winner():
            if self.winner == self.human_player:
                self.game_over = True
                return "You win!"
            elif self.winner == self.ai_player:
                self.game_over = True
                return "AI wins!"
        
        if self.moves == 9:
            self.game_over = True
            self.winner = 'Draw'
            return "It's a draw!"
        
        return None

    def check_winner(self):
        win_combinations = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],
            [0, 3, 6], [1, 4, 7], [2, 5, 8],
            [0, 4, 8], [2, 4, 6]
        ]
        
        for combo in win_combinations:
            if (self.board[combo[0]] == self.board[combo[1]] == self.board[combo[2]] 
                and self.board[combo[0]] != ''):
                self.winner = self.board[combo[0]]
                self.game_over = True
                return True
        return False

    def get_ai_move(self):
        if self.difficulty == 'easy':
            return self.get_easy_move()
        elif self.difficulty == 'medium':
            return self.get_medium_move()
        else:
            return self.get_hard_move()

    def get_easy_move(self):
        if random.random() < 0.7:
            return self.get_random_move()
        else:
            return self.get_smart_move()

    def get_medium_move(self):
        if random.random() < 0.4:
            return self.get_random_move()
        else:
            return self.get_smart_move()

    def get_hard_move(self):
        return self.get_minimax_move()

    def get_random_move(self):
        available = [i for i in range(9) if self.board[i] == '']
        if available:
            return random.choice(available)
        return None

    def get_smart_move(self):
        # Check if AI can win
        for i in range(9):
            if self.board[i] == '':
                self.board[i] = self.ai_player
                if self.check_winner():
                    self.board[i] = ''
                    return i
                self.board[i] = ''
        
        # Check if need to block human
        for i in range(9):
            if self.board[i] == '':
                self.board[i] = self.human_player
                if self.check_winner():
                    self.board[i] = ''
                    return i
                self.board[i] = ''
        
        # Prefer center, corners, edges
        preferred_moves = [4, 0, 2, 6, 8, 1, 3, 5, 7]
        for move in preferred_moves:
            if self.board[move] == '':
                return move
        
        return self.get_random_move()

    def get_minimax_move(self):
        best_score = -math.inf
        best_move = None
        
        for i in range(9):
            if self.board[i] == '':
                self.board[i] = self.ai_player
                score = self.minimax(self.board, 0, False)
                self.board[i] = ''
                
                if score > best_score:
                    best_score = score
                    best_move = i
        
        return best_move

    def minimax(self, board, depth, is_maximizing):
        winner = self.check_winner_board(board)
        if winner == self.ai_player:
            return 10 - depth
        elif winner == self.human_player:
            return -10 + depth
        elif self.is_board_full(board):
            return 0
        
        if is_maximizing:
            best_score = -math.inf
            for i in range(9):
                if board[i] == '':
                    board[i] = self.ai_player
                    score = self.minimax(board, depth + 1, False)
                    board[i] = ''
                    best_score = max(score, best_score)
            return best_score
        else:
            best_score = math.inf
            for i in range(9):
                if board[i] == '':
                    board[i] = self.human_player
                    score = self.minimax(board, depth + 1, True)
                    board[i] = ''
                    best_score = min(score, best_score)
            return best_score

    def check_winner_board(self, board):
        win_combinations = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],
            [0, 3, 6], [1, 4, 7], [2, 5, 8],
            [0, 4, 8], [2, 4, 6]
        ]
        
        for combo in win_combinations:
            if (board[combo[0]] == board[combo[1]] == board[combo[2]] 
                and board[combo[0]] != ''):
                return board[combo[0]]
        return None

    def is_board_full(self, board):
        return all(cell != '' for cell in board)

    def evaluate_board(self):
        if self.game_over:
            if self.winner == self.ai_player:
                return 10
            elif self.winner == self.human_player:
                return -10
            elif self.winner == 'Draw':
                return 0
        return 0

    def reset(self):
        self.board = [''] * 9
        self.current_player = 'X'
        self.winner = None
        self.game_over = False
        self.moves = 0
        self.ai_thinking = False
        self.move_history = []

    def to_dict(self):
        return {
            'board': self.board,
            'current_player': self.current_player,
            'winner': self.winner,
            'game_over': self.game_over,
            'ai_enabled': self.ai_enabled,
            'ai_player': self.ai_player,
            'human_player': self.human_player,
            'ai_thinking': self.ai_thinking,
            'moves': self.moves,
            'evaluation': self.evaluate_board(),
            'available_moves': [i for i in range(9) if self.board[i] == ''],
            'move_history': self.move_history,
            'difficulty': self.difficulty
        }

games = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/new_game', methods=['POST'])
def new_game():
    try:
        # Get the raw data
        data = request.get_json(silent=True)
        
        # If no data or invalid JSON, use defaults
        if data is None:
            data = {}
        
        ai_enabled = data.get('ai_enabled', True)
        difficulty = data.get('difficulty', 'medium')
        
        # Validate difficulty
        if difficulty not in ['easy', 'medium', 'hard']:
            difficulty = 'medium'
        
        game_id = str(uuid.uuid4())
        games[game_id] = TicTacToeGame(ai_enabled=ai_enabled, difficulty=difficulty)
        
        return jsonify({
            'game_id': game_id,
            'game_state': games[game_id].to_dict()
        })
    except Exception as e:
        print(f"Error in new_game: {str(e)}")
        # Return a default game even on error
        game_id = str(uuid.uuid4())
        games[game_id] = TicTacToeGame(ai_enabled=True, difficulty='medium')
        return jsonify({
            'game_id': game_id,
            'game_state': games[game_id].to_dict()
        })

@app.route('/move', methods=['POST'])
def make_move():
    try:
        data = request.get_json(silent=True)
        if data is None:
            return jsonify({'error': 'No data provided'}), 400
            
        game_id = data.get('game_id')
        position = data.get('position')
        
        if not game_id:
            return jsonify({'error': 'Game ID required'}), 400
            
        if position is None:
            return jsonify({'error': 'Position required'}), 400
        
        if game_id not in games:
            return jsonify({'error': 'Game not found'}), 404
        
        game = games[game_id]
        success, message = game.make_move(position)
        
        return jsonify({
            'success': success,
            'message': message,
            'game_state': game.to_dict()
        })
    except Exception as e:
        print(f"Error in make_move: {str(e)}")
        return jsonify({'error': str(e)}), 400

@app.route('/reset', methods=['POST'])
def reset_game():
    try:
        data = request.get_json(silent=True)
        if data is None:
            return jsonify({'error': 'No data provided'}), 400
            
        game_id = data.get('game_id')
        
        if not game_id:
            return jsonify({'error': 'Game ID required'}), 400
            
        if game_id not in games:
            return jsonify({'error': 'Game not found'}), 404
        
        games[game_id].reset()
        return jsonify({
            'success': True,
            'game_state': games[game_id].to_dict()
        })
    except Exception as e:
        print(f"Error in reset_game: {str(e)}")
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5001)