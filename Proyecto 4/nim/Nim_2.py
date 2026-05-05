import random
from collections import defaultdict

class Nim:
    """Class representing a Nim game."""
    
    def __init__(self, initial=[1, 3, 5, 7]):
        """Initialize Nim game with given pile sizes."""
        self.piles = initial.copy()
        self.player = 0  # Player 0 starts
        self.winner = None
    
    @staticmethod
    def available_actions(state):
        """Return set of all available actions in given state."""
        actions = set()
        for i, pile in enumerate(state):
            if pile > 0:
                for j in range(1, pile + 1):
                    actions.add((i, j))
        return actions
    
    @staticmethod
    def other_player(player):
        """Return the other player."""
        return 1 - player
    
    def switch_player(self):
        """Switch to the other player."""
        self.player = Nim.other_player(self.player)
    
    def move(self, action):
        """Apply an action to the current state."""
        i, j = action
        if self.piles[i] < j:
            raise ValueError(f"Cannot take {j} from pile {i} (only {self.piles[i]} available)")
        
        self.piles[i] -= j
        
        if all(pile == 0 for pile in self.piles):
            self.winner = self.player
            self.player = None
        else:
            self.switch_player()

class NimAI:
    """AI that learns to play Nim using Q-learning."""
    
    def __init__(self, alpha=0.5, epsilon=0.1):
        """Initialize AI with learning rate alpha and exploration rate epsilon."""
        self.q = {}
        self.alpha = alpha
        self.epsilon = epsilon
    
    def get_q_value(self, state, action):
        """
        Returns the Q-value for the state (state, action) pair.
        If no Q-value exists yet, returns 0.
        """
        state_tuple = tuple(state)
        return self.q.get((state_tuple, action), 0)
    
    def update_q_value(self, state, action, old_q, reward, future_rewards):
        """
        Updates the Q-value for the (state, action) pair using the Q-learning formula:
        Q(s, a) <- old Q + alpha * (reward + future_rewards - old Q)
        """
        new_value_estimate = reward + future_rewards
        updated_q = old_q + self.alpha * (new_value_estimate - old_q)
        state_tuple = tuple(state)
        self.q[(state_tuple, action)] = updated_q
    
    def best_future_reward(self, state):
        """
        Given a state, returns the best possible reward for any available action
        in that state, according to the current Q-values.
        Returns 0 if no actions are available.
        """
        available_actions = Nim.available_actions(state)
        
        if not available_actions:
            return 0
        
        best_reward = float('-inf')
        for action in available_actions:
            q_value = self.get_q_value(state, action)
            if q_value > best_reward:
                best_reward = q_value
        
        return best_reward if best_reward != float('-inf') else 0
    
    def choose_action(self, state, epsilon=True):
        """
        Selects an action to take in the given state.
        If epsilon is False, acts greedily (chooses best action).
        If epsilon is True, uses epsilon-greedy algorithm:
        - With probability self.epsilon, choose a random action
        - With probability 1 - self.epsilon, choose the best action
        """
        available_actions = list(Nim.available_actions(state))
        
        if not available_actions:
            return None
        
        if epsilon and random.random() < self.epsilon:
            return random.choice(available_actions)
        
        best_actions = []
        best_value = float('-inf')
        
        for action in available_actions:
            q_value = self.get_q_value(state, action)
            if q_value > best_value:
                best_value = q_value
                best_actions = [action]
            elif q_value == best_value:
                best_actions.append(action)
        
        return random.choice(best_actions) if best_actions else None
    
    def update(self, old_state, action, new_state, reward):
        """Update Q-values after taking an action."""
        old_q = self.get_q_value(old_state, action)
        future_rewards = self.best_future_reward(new_state)
        self.update_q_value(old_state, action, old_q, reward, future_rewards)


def train(n):
    """Train an AI by playing n games against itself."""
    player = NimAI()
    
    for i in range(n):
        print(f"Playing training game {i + 1}")
        game = Nim()
        
        # Keep track of the last move for each player
        last_move = {0: {"state": None, "action": None}, 1: {"state": None, "action": None}}
        
        while True:
            # Get current state
            state = game.piles.copy()
            
            # AI chooses an action
            action = player.choose_action(state)
            
            # Record the move for the current player
            last_move[game.player]["state"] = state
            last_move[game.player]["action"] = action
            
            # Make the move
            game.move(action)
            new_state = game.piles.copy()
            
            # Check if the game is over
            if game.winner is not None:
                # The player who just moved lost (because they took the last object)
                player.update(state, action, new_state, -1)
                
                # The opponent (previous player) wins if they made a move
                opponent = 1 - game.winner
                if last_move[opponent]["state"] is not None:
                    player.update(
                        last_move[opponent]["state"],
                        last_move[opponent]["action"],
                        new_state,
                        1
                    )
                break
            
            # Update Q-value for the previous player's move (if it exists)
            opponent = Nim.other_player(game.player)
            if last_move[opponent]["state"] is not None:
                player.update(
                    last_move[opponent]["state"],
                    last_move[opponent]["action"],
                    new_state,
                    0
                )
    
    return player


def play(ai, human_player=None):
    """Play a game of Nim against a trained AI."""
    if human_player is None:
        human_player = random.randint(0, 1)
    
    game = Nim()
    
    while True:
        print()
        print("Piles:")
        for i, pile in enumerate(game.piles):
            print(f"Pile {i}: {pile}")
        print()
        
        if game.player == human_player:
            print("Human's Turn")
            
            while True:
                try:
                    pile = int(input("Choose pile: "))
                    take = int(input("Choose number to take: "))
                    action = (pile, take)
                    if action in Nim.available_actions(game.piles):
                        break
                    print("Invalid move. Try again.")
                except ValueError:
                    print("Please enter numbers only.")
        else:
            print("AI's Turn")
            action = ai.choose_action(game.piles, epsilon=False)
            print(f"AI chose to take {action[1]} from pile {action[0]}.")
        
        game.move(action)
        
        if game.winner is not None:
            print()
            print("Piles:")
            for i, pile in enumerate(game.piles):
                print(f"Pile {i}: {pile}")
            print()
            
            if game.winner == human_player:
                print("You win!")
            else:
                print("AI wins!")
            break


if __name__ == "__main__":
    # Train the AI
    trained_ai = train(10000)
    print("Done training")
    
    # Play against the trained AI
    play(trained_ai)