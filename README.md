# Rock-Paper-Scissors-Plus AI Game Referee

An AI-powered game referee for Rock-Paper-Scissors-Plus built with **Google ADK (Agent Development Kit)**. The bot enforces rules, tracks game state, and provides intelligent responses using conversational AI.

## Overview

This implementation uses Google's Generative AI SDK to create an interactive game referee that:
- Validates player inputs and interprets intent
- Enforces game rules and determines round winners
- Tracks game state across a 3-round match
- Provides structured feedback with explanations

**Technology Stack:**
- Python 3.8+
- Google Generative AI SDK (google-generativeai)
- Gemini 2.0 Flash model with function calling

## Game Rules

- **Best of 3 rounds** - Winner is determined after exactly 3 rounds
- **Valid moves:** rock, paper, scissors, bomb
- **Standard rules:** Rock beats scissors, scissors beats paper, paper beats rock
- **Bomb special move:** 
  - Beats all other moves (rock, paper, scissors)
  - Each player can use bomb only **once** per game
  - Bomb vs bomb results in a draw
- **Invalid inputs:** Waste the round (bot wins by forfeit)

## Installation

### 1. Install Dependencies

```bash
pip install google-generativeai
```

### 2. Set Up API Key

Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey), then set the environment variable:

**Windows (PowerShell):**
```powershell
$env:GOOGLE_API_KEY="your-api-key-here"
```

**Linux/Mac:**
```bash
export GOOGLE_API_KEY="your-api-key-here"
```

### 3. Run the Game

```bash
python game_referee.py
```

## How It Works

### Architecture

The referee uses three AI-powered tools for clean separation of concerns:

1. **validate_move** - Intent Understanding
   - Normalizes user input (case-insensitive, accepts shortcuts like "r" for rock)
   - Validates move legality
   - Checks bomb availability

2. **resolve_round** - Game Logic
   - Implements win/loss/draw rules
   - Handles bomb special cases
   - Provides explanations

3. **update_game_state** - State Management
   - Tracks scores and round count
   - Monitors bomb usage
   - Maintains game history

### Google ADK Integration

The implementation leverages Google's Generative AI SDK with:
- **Function Declarations** - Three tools with structured parameter schemas
- **Agent Model** - Gemini 2.0 Flash with system instructions
- **Conversation Context** - Maintains state throughout the game
- **Structured Outputs** - JSON responses with type validation

### Game State

State is tracked in a dictionary structure:
- Current round number and max rounds (3)
- Player scores (user and bot)
- Bomb usage flags for both players
- Complete round history with moves and outcomes

## Example Gameplay

```
============================================================
🎮 ROCK-PAPER-SCISSORS-PLUS 🎮
============================================================
Best of 3 rounds. Moves: rock, paper, scissors, bomb.
Bomb beats all but can only be used ONCE per game.
Standard rules: rock>scissors, scissors>paper, paper>rock.
Invalid input wastes your round. Let's play!
============================================================

ROUND 1/3
💣 Your bomb is available!
Your move (rock/paper/scissors/bomb): rock

--- Round 1 Result ---
Your move: rock
Bot's move: scissors
Winner: user
Explanation: Rock crushes scissors!
Score - You: 1 | Bot: 0
```

## Input Options

- `rock` or `r` - Rock move
- `paper` or `p` - Paper move  
- `scissors` or `s` - Scissors move
- `bomb` or `b` - Bomb (once per game)

All inputs are case-insensitive.

## Error Handling

- Invalid moves forfeit the round to the bot
- Attempting to use bomb twice is rejected as invalid
- All errors display clear messages
- Game automatically ends after 3 rounds

## Features

✅ AI-powered referee with Google Gemini  
✅ Natural language understanding  
✅ Structured function calling  
✅ State management across conversation  
✅ Clear, informative feedback  
✅ Graceful error handling  
✅ Fallback mode (works without API key for testing)

## Project Structure

```
rps-plus-ai-referee/
├── game_referee.py      # Main implementation
├── README.md            # Documentation
├── requirements.txt     # Dependencies
└── sample_run.txt       # Example gameplay
```

## License

MIT License

---

**Built with Google ADK for conversational AI game development**