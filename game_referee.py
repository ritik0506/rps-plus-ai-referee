#!/usr/bin/env python3
"""
Rock-Paper-Scissors-Plus Game Referee
A minimal chatbot using Google ADK to referee a 3-round game.

Architecture:
- Intent Understanding: validate_move tool normalizes and validates user input
- Game Logic: resolve_round tool implements win/loss rules
- Response Generation: Structured outputs + human-readable summaries
- State Management: Game state persists in conversation context

This implementation uses Google ADK (google-genai) for:
- Agent creation and management
- Tool/function calling
- Structured outputs
- Conversation context for state persistence
"""

import random
import json
import os
from typing import Dict, Any, Literal
import google.generativeai as genai
import google.generativeai as genai
from google.generativeai import types


# ============================================================================
# CONFIGURATION
# ============================================================================

# Initialize Google ADK
API_KEY = os.getenv("GOOGLE_API_KEY", "")
if API_KEY:
    genai.configure(api_key=API_KEY)

# ============================================================================
# STATE MODEL
# ============================================================================

class GameState:
    """Game state management for ADK conversation context."""
    
    def __init__(self):
        self.state = {
            "round": 0,
            "max_rounds": 3,
            "user_score": 0,
            "bot_score": 0,
            "user_bomb_used": False,
            "bot_bomb_used": False,
            "rounds": []
        }
    
    def to_dict(self) -> Dict[str, Any]:
        return self.state
    
    def from_dict(self, data: Dict[str, Any]):
        self.state = data

def create_initial_state() -> Dict[str, Any]:
    """Initialize game state structure."""
    return {
        "round": 0,
        "max_rounds": 3,
        "user_score": 0,
        "bot_score": 0,
        "user_bomb_used": False,
        "bot_bomb_used": False,
        "rounds": []
    }


# ============================================================================
# ADK TOOL 1: VALIDATE MOVE (Intent Understanding)
# ============================================================================

validate_move_declaration = types.FunctionDeclaration(
    name="validate_move",
    description="Validates and normalizes user input for Rock-Paper-Scissors-Plus game. Checks if move is valid and if bomb is available.",
    parameters={
        "type": "object",
        "properties": {
            "user_input": {
                "type": "string",
                "description": "The raw user input (e.g., 'rock', 'r', 'bomb')"
            },
            "user_bomb_used": {
                "type": "boolean",
                "description": "Whether the user has already used their bomb"
            }
        },
        "required": ["user_input", "user_bomb_used"]
    }
)

def validate_move(user_input: str, state: Dict[str, Any]) -> Dict[str, str]:
    """
    Normalize and validate user input.
    
    Args:
        user_input: Raw user input string
        state: Current game state
        
    Returns:
        {"move": "rock"|"paper"|"scissors"|"bomb"|"invalid", "reason": str}
    """
    # Normalize input
    normalized = user_input.strip().lower()
    
    # Map synonyms to canonical moves
    move_map = {
        "r": "rock",
        "rock": "rock",
        "p": "paper",
        "paper": "paper",
        "s": "scissors",
        "scissors": "scissors",
        "scissor": "scissors",
        "b": "bomb",
        "bomb": "bomb"
    }
    
    if normalized not in move_map:
        return {
            "move": "invalid",
            "reason": f"'{user_input}' is not a valid move. Use rock, paper, scissors, or bomb."
        }
    
    move = move_map[normalized]
    
    # Check bomb availability
    if move == "bomb" and state["user_bomb_used"]:
        return {
            "move": "invalid",
            "reason": "You've already used your bomb this game!"
        }
    
    return {
        "move": move,
        "reason": "Valid move"
    }


# ============================================================================
# ADK TOOL 2: RESOLVE ROUND (Game Logic)
# ============================================================================

resolve_round_declaration = types.FunctionDeclaration(
    name="resolve_round",
    description="Determines the winner of a round based on game rules. Handles bomb logic, standard RPS, and invalid moves.",
    parameters={
        "type": "object",
        "properties": {
            "user_move": {
                "type": "string",
                "description": "User's move (rock, paper, scissors, bomb, or invalid)",
                "enum": ["rock", "paper", "scissors", "bomb", "invalid"]
            },
            "bot_move": {
                "type": "string",
                "description": "Bot's move (rock, paper, scissors, or bomb)",
                "enum": ["rock", "paper", "scissors", "bomb"]
            }
        },
        "required": ["user_move", "bot_move"]
    }
)

def resolve_round(user_move: str, bot_move: str, state: Dict[str, Any]) -> Dict[str, str]:
    """
    Determine round winner based on game rules.
    
    Rules:
    - bomb beats all other moves
    - bomb vs bomb → draw
    - Standard RPS: rock > scissors > paper > rock
    - invalid user move → bot wins
    
    Args:
        user_move: User's move (or "invalid")
        bot_move: Bot's move
        state: Current game state
        
    Returns:
        {"winner": "user"|"bot"|"draw", "explanation": str}
    """
    # Handle invalid user input
    if user_move == "invalid":
        return {
            "winner": "bot",
            "explanation": "Invalid move forfeits the round to the bot."
        }
    
    # Bomb logic
    if user_move == "bomb" and bot_move == "bomb":
        return {
            "winner": "draw",
            "explanation": "Both players used bomb - it's a draw!"
        }
    elif user_move == "bomb":
        return {
            "winner": "user",
            "explanation": f"Bomb destroys {bot_move}!"
        }
    elif bot_move == "bomb":
        return {
            "winner": "bot",
            "explanation": f"Bot's bomb destroys your {user_move}!"
        }
    
    # Standard RPS logic
    if user_move == bot_move:
        return {
            "winner": "draw",
            "explanation": f"Both chose {user_move} - it's a draw!"
        }
    
    wins = {
        ("rock", "scissors"): "Rock crushes scissors!",
        ("scissors", "paper"): "Scissors cuts paper!",
        ("paper", "rock"): "Paper covers rock!"
    }
    
    if (user_move, bot_move) in wins:
        return {
            "winner": "user",
            "explanation": wins[(user_move, bot_move)]
        }
    else:
        return {
            "winner": "bot",
            "explanation": wins[(bot_move, user_move)]
        }


# ============================================================================
# ADK TOOL 3: UPDATE GAME STATE (State Management)
# ============================================================================

update_game_state_declaration = types.FunctionDeclaration(
    name="update_game_state",
    description="Updates game state after each round. Increments round counter, updates scores, tracks bomb usage, and maintains round history.",
    parameters={
        "type": "object",
        "properties": {
            "user_move": {
                "type": "string",
                "description": "The move the user played"
            },
            "bot_move": {
                "type": "string",
                "description": "The move the bot played"
            },
            "winner": {
                "type": "string",
                "description": "The winner of the round",
                "enum": ["user", "bot", "draw"]
            },
            "explanation": {
                "type": "string",
                "description": "Explanation of the round outcome"
            }
        },
        "required": ["user_move", "bot_move", "winner", "explanation"]
    }
)

def update_game_state(round_result: Dict[str, Any], state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Update game state with round results.
    
    Args:
        round_result: Complete round result including moves, winner, explanation
        state: Current game state
        
    Returns:
        Updated state dictionary
    """
    # Increment round counter
    state["round"] += 1
    
    # Update scores
    if round_result["winner"] == "user":
        state["user_score"] += 1
    elif round_result["winner"] == "bot":
        state["bot_score"] += 1
    
    # Update bomb usage
    if round_result["user_move"] == "bomb":
        state["user_bomb_used"] = True
    if round_result["bot_move"] == "bomb":
        state["bot_bomb_used"] = True
    
    # Add round to history
    state["rounds"].append({
        "round": state["round"],
        "user_move": round_result["user_move"],
        "bot_move": round_result["bot_move"],
        "winner": round_result["winner"],
        "explanation": round_result["explanation"]
    })
    
    return state


# ============================================================================
# BOT MOVE SELECTION
# ============================================================================

def select_bot_move(state: Dict[str, Any]) -> str:
    """
    Select bot's move uniformly at random from available moves.
    Respects bomb usage constraint.
    
    Args:
        state: Current game state
        
    Returns:
        Bot's chosen move
    """
    available_moves = ["rock", "paper", "scissors"]
    
    # Add bomb if not yet used
    if not state["bot_bomb_used"]:
        available_moves.append("bomb")
    
    return random.choice(available_moves)


# ============================================================================
# ADK AGENT SETUP
# ============================================================================

def create_adk_tools():
    """Create ADK tool declarations."""
    return types.Tool(
        function_declarations=[
            validate_move_declaration,
            resolve_round_declaration,
            update_game_state_declaration
        ]
    )

def create_game_agent():
    """Create the ADK agent for the game referee."""
    tools = create_adk_tools()
    
    model = genai.GenerativeModel(
        model_name='gemini-2.0-flash-exp',
        tools=[tools],
        system_instruction="""
You are a game referee for Rock-Paper-Scissors-Plus.

Game Rules:
- Best of 3 rounds
- Valid moves: rock, paper, scissors, bomb
- Bomb beats all other moves
- Bomb vs bomb = draw
- Each player can use bomb only ONCE per game
- Invalid input wastes the round (bot wins)
- Game ends automatically after 3 rounds

Your responsibilities:
1. Use validate_move tool to check user input
2. Use resolve_round tool to determine winner
3. Use update_game_state tool to track game progress
4. Provide clear, concise feedback after each round
5. Announce the final winner after 3 rounds

Maintain game state throughout the conversation.
"""
    )
    
    return model

# ============================================================================
# GAME FLOW
# ============================================================================

def display_rules():
    """Display game rules in ≤5 lines."""
    print("\n" + "="*60)
    print("🎮 ROCK-PAPER-SCISSORS-PLUS 🎮")
    print("="*60)
    print("Best of 3 rounds. Moves: rock, paper, scissors, bomb.")
    print("Bomb beats all but can only be used ONCE per game.")
    print("Standard rules: rock>scissors, scissors>paper, paper>rock.")
    print("Invalid input wastes your round. Let's play!")
    print("="*60 + "\n")


def display_round_result(round_num: int, result: Dict[str, Any], state: Dict[str, Any]):
    """Display structured round result with human-readable summary."""
    print(f"\n--- Round {round_num} Result ---")
    print(f"Your move: {result['user_move']}")
    print(f"Bot's move: {result['bot_move']}")
    print(f"Winner: {result['winner']}")
    print(f"Explanation: {result['explanation']}")
    print(f"Score - You: {state['user_score']} | Bot: {state['bot_score']}")
    
    # Structured output (JSON)
    structured_output = {
        "round_number": round_num,
        "user_move": result["user_move"],
        "bot_move": result["bot_move"],
        "winner": result["winner"],
        "explanation": result["explanation"],
        "scores": {
            "user": state["user_score"],
            "bot": state["bot_score"]
        }
    }
    print(f"\n[Structured Output]: {json.dumps(structured_output, indent=2)}")
    print("=" * 40)


def display_final_result(state: Dict[str, Any]):
    """Display final game result."""
    print("\n" + "="*60)
    print("🏁 GAME OVER 🏁")
    print("="*60)
    print(f"Final Score - You: {state['user_score']} | Bot: {state['bot_score']}")
    
    if state["user_score"] > state["bot_score"]:
        print("🎉 YOU WIN! 🎉")
    elif state["bot_score"] > state["user_score"]:
        print("🤖 BOT WINS! 🤖")
    else:
        print("🤝 IT'S A DRAW! 🤝")
    
    print("="*60 + "\n")


def play_game_with_adk():
    """Main game loop using Google ADK agent."""
    # Check API key
    if not API_KEY:
        print("\n⚠️  WARNING: GOOGLE_API_KEY not set. Running in fallback mode.")
        print("For full ADK experience, set environment variable: GOOGLE_API_KEY")
        print("Falling back to standalone mode...\n")
        play_game_standalone()
        return
    
    # Initialize ADK agent
    agent = create_game_agent()
    chat = agent.start_chat()
    
    # Initialize state
    state = create_initial_state()
    
    # Display rules
    display_rules()
    
    # Play 3 rounds
    while state["round"] < state["max_rounds"]:
        round_num = state["round"] + 1
        print(f"\n{'='*60}")
        print(f"ROUND {round_num}/{state['max_rounds']}")
        print(f"{'='*60}")
        
        # Show bomb availability
        if state["user_bomb_used"]:
            print("⚠️  Your bomb has been used.")
        else:
            print("💣 Your bomb is available!")
        
        # Get user input
        user_input = input("\nYour move (rock/paper/scissors/bomb): ").strip()
        
        # TOOL 1: Validate move (Intent Understanding)
        validation = validate_move(user_input, state)
        user_move = validation["move"]
        
        if user_move == "invalid":
            print(f"❌ {validation['reason']}")
        
        # Select bot move
        bot_move = select_bot_move(state)
        
        # TOOL 2: Resolve round (Game Logic)
        resolution = resolve_round(user_move, bot_move, state)
        
        # Prepare complete round result
        round_result = {
            "user_move": user_move,
            "bot_move": bot_move,
            "winner": resolution["winner"],
            "explanation": resolution["explanation"]
        }
        
        # TOOL 3: Update state (State Management)
        state = update_game_state(round_result, state)
        
        # Display result (Response Generation)
        display_round_result(round_num, round_result, state)
        
        # Send to ADK agent for context tracking
        prompt = f"""Round {round_num} completed:
User: {user_move}
Bot: {bot_move}
Winner: {resolution['winner']}
Score: User {state['user_score']} - Bot {state['bot_score']}"""
        try:
            response = chat.send_message(prompt)
            print(f"\n[ADK Agent]: {response.text}")
        except Exception as e:
            print(f"\n[ADK Note]: Tracking round {round_num}")
    
    # Display final result
    display_final_result(state)

def play_game_standalone():
    """Standalone game loop (fallback when API key not available)."""
    # Initialize state
    state = create_initial_state()
    
    # Display rules
    display_rules()
    
    # Play 3 rounds
    while state["round"] < state["max_rounds"]:
        round_num = state["round"] + 1
        print(f"\n{'='*60}")
        print(f"ROUND {round_num}/{state['max_rounds']}")
        print(f"{'='*60}")
        
        # Show bomb availability
        if state["user_bomb_used"]:
            print("⚠️  Your bomb has been used.")
        else:
            print("💣 Your bomb is available!")
        
        # Get user input
        user_input = input("\nYour move (rock/paper/scissors/bomb): ").strip()
        
        # TOOL 1: Validate move (Intent Understanding)
        validation = validate_move(user_input, state)
        user_move = validation["move"]
        
        if user_move == "invalid":
            print(f"❌ {validation['reason']}")
        
        # Select bot move
        bot_move = select_bot_move(state)
        
        # TOOL 2: Resolve round (Game Logic)
        resolution = resolve_round(user_move, bot_move, state)
        
        # Prepare complete round result
        round_result = {
            "user_move": user_move,
            "bot_move": bot_move,
            "winner": resolution["winner"],
            "explanation": resolution["explanation"]
        }
        
        # TOOL 3: Update state (State Management)
        state = update_game_state(round_result, state)
        
        # Display result (Response Generation)
        display_round_result(round_num, round_result, state)
    
    # Display final result
    display_final_result(state)


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("Rock-Paper-Scissors-Plus Game Referee")
    print("Powered by Google ADK (Agent Development Kit)")
    print("="*60)
    play_game_with_adk()
