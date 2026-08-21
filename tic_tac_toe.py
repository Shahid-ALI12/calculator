"""
Tic Tac Toe AI - Unbeatable AI using Minimax Algorithm

Features:
  - Play against AI (Easy, Medium, Hard/Unbeatable)
  - Minimax algorithm with alpha-beta pruning
  - ASCII board rendering
  - Score tracking & game statistics
  - Interactive terminal gameplay

No external dependencies!
"""

import random


# ─── GAME STATE ────────────────────────────────────────────────────────────

EMPTY = ' '
X_PLAYER = 'X'
O_PLAYER = 'O'

WINNING_COMBOS = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # columns
    (0, 4, 8), (2, 4, 6),            # diagonals
]


class Board:
    """Represents a Tic Tac Toe board state."""
    
    def __init__(self):
        self.cells = [EMPTY] * 9
    
    def copy(self):
        """Create a deep copy of the board."""
        new_board = Board()
        new_board.cells = self.cells[:]
        return new_board
    
    def is_empty(self, pos):
        return self.cells[pos] == EMPTY
    
    def make_move(self, pos, player):
        """Place a player's mark at position. Returns True if successful."""
        if 0 <= pos < 9 and self.cells[pos] == EMPTY:
            self.cells[pos] = player
            return True
        return False
    
    def get_empty_positions(self):
        """Return list of empty positions."""
        return [i for i in range(9) if self.cells[i] == EMPTY]
    
    def check_winner(self):
        """Check if there's a winner.
        
        Returns:
            'X' or 'O' if winner found, 'draw' if board full, None otherwise
        """
        for combo in WINNING_COMBOS:
            a, b, c = combo
            if self.cells[a] != EMPTY and self.cells[a] == self.cells[b] == self.cells[c]:
                return self.cells[a]
        
        if EMPTY not in self.cells:
            return 'draw'
        
        return None
    
    def is_game_over(self):
        """Check if the game has ended."""
        return self.check_winner() is not None
    
    def evaluate(self, ai_player):
        """Evaluate board from AI's perspective.
        
        Returns +10 if AI wins, -10 if opponent wins, 0 otherwise.
        """
        winner = self.check_winner()
        if winner == ai_player:
            return 10
        elif winner is not None and winner != ai_player:
            return -10
        return 0


class TicTacToe:
    """Main game controller with AI opponent."""
    
    DIFFICULTY_NAMES = ['easy', 'medium', 'hard']
    
    def __init__(self, difficulty='hard', human_player=X_PLAYER):
        """
        Args:
            difficulty: 'easy', 'medium', or 'hard'
            human_player: 'X' or 'O' (human's symbol)
        """
        self.difficulty = difficulty.lower()
        self.human = human_player
        self.ai = O_PLAYER if human_player == X_PLAYER else X_PLAYER
        self.board = Board()
        self.scores = {'human': 0, 'ai': 0, 'draws': 0, 'games': 0}
        self.history = []  # List of moves in current game
    
    def _minimax(self, board, depth, is_maximizing, alpha=-float('inf'), beta=float('inf')):
        """Minimax algorithm with alpha-beta pruning.
        
        Args:
            board: Current board state
            depth: Current search depth
            is_maximizing: True if it's AI's turn
            alpha: Alpha value for pruning
            beta: Beta value for pruning
        
        Returns:
            (score, best_move)
        """
        score = board.evaluate(self.ai)
        
        if score == 10:
            return score - depth, None  # Prefer faster wins
        if score == -10:
            return score + depth, None  # Prefer slower losses
        if board.is_game_over():
            return 0, None
        
        if is_maximizing:
            best_score = -float('inf')
            best_move = None
            for pos in board.get_empty_positions():
                new_board = board.copy()
                new_board.make_move(pos, self.ai)
                current_score, _ = self._minimax(new_board, depth + 1, False, alpha, beta)
                
                if current_score > best_score:
                    best_score = current_score
                    best_move = pos
                
                alpha = max(alpha, best_score)
                if beta <= alpha:
                    break  # Prune
            
            return best_score, best_move
        else:
            best_score = float('inf')
            best_move = None
            for pos in board.get_empty_positions():
                new_board = board.copy()
                new_board.make_move(pos, self.human)
                current_score, _ = self._minimax(new_board, depth + 1, True, alpha, beta)
                
                if current_score < best_score:
                    best_score = current_score
                    best_move = pos
                
                beta = min(beta, best_score)
                if beta <= alpha:
                    break  # Prune
            
            return best_score, best_move
    
    def get_ai_move(self):
        """Get the AI's move based on difficulty level.
        
        Returns:
            Position (0-8) for AI's move
        """
        empty = self.board.get_empty_positions()
        if not empty:
            return None
        
        if self.difficulty == 'easy':
            # 80% random, 20% smart
            if random.random() < 0.8:
                return random.choice(empty)
        
        elif self.difficulty == 'medium':
            # 40% random, 60% smart
            if random.random() < 0.4:
                return random.choice(empty)
        
        # Hard/unbeatable: always use minimax
        _, best_move = self._minimax(self.board, 0, True)
        return best_move
    
    def make_human_move(self, pos):
        """Make a human move. Returns True if valid."""
        if self.board.make_move(pos, self.human):
            self.history.append(('human', pos))
            return True
        return False
    
    def make_ai_move(self):
        """Make the AI move. Returns the position played."""
        pos = self.get_ai_move()
        if pos is not None:
            self.board.make_move(pos, self.ai)
            self.history.append(('ai', pos))
        return pos
    
    def get_status(self):
        """Get current game status.
        
        Returns dict with 'state', 'winner', 'message'.
        """
        winner = self.board.check_winner()
        if winner == 'draw':
            return {'state': 'draw', 'winner': None, 'message': "It's a draw!"}
        elif winner == self.human:
            return {'state': 'win', 'winner': self.human, 'message': 'You win!'}
        elif winner == self.ai:
            return {'state': 'win', 'winner': self.ai, 'message': 'AI wins!'}
        else:
            return {'state': 'ongoing', 'winner': None, 'message': 'Game continues...'}
    
    def reset(self):
        """Reset the board for a new game."""
        self.board = Board()
        self.history = []
    
    def update_scores(self, status):
        """Update score tracking."""
        self.scores['games'] += 1
        if status['winner'] == self.human:
            self.scores['human'] += 1
        elif status['winner'] == self.ai:
            self.scores['ai'] += 1
        else:
            self.scores['draws'] += 1


class BoardRenderer:
    """Renders the Tic Tac Toe board in various ASCII styles."""
    
    @staticmethod
    def render_standard(board, highlight_winner=None):
        """Render a standard ASCII tic-tac-toe board.
        
        Args:
            board: Board instance
            highlight_winner: Winning combo to highlight (optional)
        
        Returns list of strings.
        """
        cells = board.cells
        highlight = set(highlight_winner) if highlight_winner else set()
        
        lines = [
            "       |       |       ",
        ]
        
        for row in range(3):
            row_cells = []
            for col in range(3):
                idx = row * 3 + col
                cell = cells[idx]
                marker = f"  {cell}  " if cell != EMPTY else "     "
                row_cells.append(marker)
            lines.append(f"  {row_cells[0]}|{row_cells[1]}|{row_cells[2]}")
            lines.append("       |       |       ")
            if row < 2:
                lines.append("  -----+-----+-----")
        
        return lines
    
    @staticmethod
    def render_compact(board):
        """Render a compact single-line board.
        
        Returns a single string.
        """
        cells = board.cells
        rows = []
        for r in range(3):
            row_cells = [cells[r * 3 + c] if cells[r * 3 + c] != EMPTY else '.' for c in range(3)]
            rows.append(' '.join(row_cells))
        return ' | '.join(rows)
    
    @staticmethod
    def render_with_positions():
        """Render a board showing position numbers for reference.
        
        Returns list of strings.
        """
        lines = [
            "       |       |       ",
        ]
        for row in range(3):
            row_cells = []
            for col in range(3):
                pos = row * 3 + col
                row_cells.append(f"  {pos}  ")
            lines.append(f"  {row_cells[0]}|{row_cells[1]}|{row_cells[2]}")
            lines.append("       |       |       ")
            if row < 2:
                lines.append("  -----+-----+-----")
        
        lines.append("")
        lines.append("  Position numbers (0-8):")
        lines.append("  0 | 1 | 2")
        lines.append("  ---------")
        lines.append("  3 | 4 | 5")
        lines.append("  ---------")
        lines.append("  6 | 7 | 8")
        return lines


def auto_play(game, verbose=True):
    """Run an automated game between AI and a simulated opponent.
    
    The simulated opponent uses random moves.
    
    Returns the game status at the end.
    """
    game.reset()
    current = X_PLAYER
    
    if verbose:
        print(f"\n  AI: {game.ai} | Difficulty: {game.difficulty.upper()}")
        print(f"  Human (simulated): {game.human}")
        print()
    
    move_num = 0
    while not game.board.is_game_over():
        move_num += 1
        
        if current == game.ai:
            pos = game.make_ai_move()
            player_str = f"AI ({game.ai})"
        else:
            # Simulated human: random valid move
            empty = game.board.get_empty_positions()
            pos = random.choice(empty)
            game.make_human_move(pos)
            player_str = f"Sim ({game.human})"
        
        if verbose:
            row, col = pos // 3, pos % 3
            print(f"  Move {move_num}: {player_str} -> position {pos} (row {row}, col {col})")
            for line in BoardRenderer.render_standard(game.board):
                print(line)
            print()
        
        current = O_PLAYER if current == X_PLAYER else X_PLAYER
    
    status = game.get_status()
    game.update_scores(status)
    
    if verbose:
        print(f"  Result: {status['message']}")
    
    return status


def simulate_tournament(n_games=100, difficulty='hard'):
    """Simulate a tournament of n games.
    
    Returns score statistics.
    """
    game = TicTacToe(difficulty=difficulty)
    
    for _ in range(n_games):
        auto_play(game, verbose=False)
        game.reset()
    
    total = game.scores['games']
    ai_wins = game.scores['ai']
    human_wins = game.scores['human']
    draws = game.scores['draws']
    
    return {
        'total': total,
        'ai_wins': ai_wins,
        'human_wins': human_wins,
        'draws': draws,
        'ai_win_pct': ai_wins / total * 100 if total else 0,
        'human_win_pct': human_wins / total * 100 if total else 0,
        'draw_pct': draws / total * 100 if total else 0,
    }


def demo():
    """Run all Tic Tac Toe demonstrations."""
    print("=" * 50)
    print("  TIC TAC TOE AI - Minimax with Alpha-Beta Pruning")
    print("=" * 50)
    print()
    print("  Features:")
    print("    - 3 difficulty levels: Easy, Medium, Hard")
    print("    - Minimax algorithm (unbeatable on Hard)")
    print("    - Alpha-beta pruning for efficiency")
    print("    - Tournament simulation")
    print()
    
    # 1. Show position reference
    print("[1] BOARD POSITIONS")
    for line in BoardRenderer.render_with_positions():
        print(line)
    print()
    
    # 2. Demo game on Hard
    print("[2] DEMO GAME (HARD difficulty - AI vs Random)")
    random.seed(42)
    game = TicTacToe(difficulty='hard')
    status = auto_play(game, verbose=True)
    print(f"  Final: {status['message']}")
    print()
    
    # 3. Demo game on Easy
    print("[3] DEMO GAME (EASY difficulty - AI vs Random)")
    random.seed(99)
    game_easy = TicTacToe(difficulty='easy')
    status_easy = auto_play(game_easy, verbose=True)
    print(f"  Final: {status_easy['message']}")
    print()
    
    # 4. Tournament simulation
    print("[4] TOURNAMENT SIMULATION (100 games each)")
    print(f"  {'Difficulty':>10} | {'AI Wins':>8} | {'Human Wins':>10} | {'Draws':>6} | {'AI Win %':>8}")
    print(f"  {'-'*10} | {'-'*8} | {'-'*10} | {'-'*6} | {'-'*8}")
    
    for diff in ['easy', 'medium', 'hard']:
        random.seed(None)  # Use truly random for tournament
        result = simulate_tournament(100, difficulty=diff)
        print(f"  {diff.capitalize():>10} | {result['ai_wins']:>8} | {result['human_wins']:>10} | {result['draws']:>6} | {result['ai_win_pct']:>7.1f}%")
    
    print()
    print("  Note: On HARD difficulty, the AI is unbeatable.")
    print("  The minimax algorithm ensures it never loses.")
    print("  Best possible outcome against Hard AI: a draw.")
    
    print("\n" + "=" * 50)
    print("  All Tic Tac Toe demos completed!")
    print("=" * 50)


if __name__ == "__main__":
    demo()
