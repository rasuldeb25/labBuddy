# Lab Buddy v2.0

Lab Buddy v2.0 is a Telegram bot designed to assist researchers and students with GROMACS molecular dynamics simulations and Linux system administration. It integrates a comprehensive GROMACS toolkit, a Linux command cheat sheet, and an AI-powered conversational interface using Google Gemini to answer complex queries and debug errors.

## Features

- **GROMACS Toolkit**: Provides command templates, descriptions, and examples for essential MD workflow steps including topology generation, solvation, ionization, energy minimization, and equilibration.
- **Linux Assistance**: Includes a curated list of Linux commands for system information, file management, permissions, and process monitoring.
- **AI Integration**: Features a context-aware AI mode utilizing Google Gemini 2.0 Flash to provide detailed answers to technical questions and analyze error logs.
- **Admin Tools**: Includes broadcasting capabilities for administrators to send messages to all bot users.
- **User Management**: Tracks user interactions using a lightweight SQLite database.

## Prerequisites

- Python 3.8 or higher
- A Telegram Bot Token (obtained from BotFather)
- A Google Gemini API Key (obtained from Google AI Studio)

## Installation

1. Clone the repository to your local machine.
2. Install the required Python dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Configuration

To configure the bot, open `labBuddy.py` and update the configuration section with your credentials:

- `TELEGRAM_TOKEN`: Insert your Telegram Bot API token.
- `GEMINI_KEY`: Insert your Google Gemini API key.
- `ADMIN_ID`: Set the integer ID of the Telegram user authorized to use admin commands.

## Usage

Start the bot application:

```bash
python labBuddy.py
```

Once running, interact with the bot on Telegram. Use the main menu to navigate between:
- **GROMACS Tools**: detailed guidance on simulation commands.
- **Linux Cheats**: quick reference for system operations.
- **Ask AI / Fix Error**: interactive mode for troubleshooting and advanced queries.

## Project Structure

- `labBuddy.py`: Main application entry point containing bot logic, event handlers, and AI integration.
- `library.py`: Data module containing the structured dictionaries for GROMACS commands and Linux cheat sheets.
- `requirements.txt`: List of Python dependencies.
- `lab_users.db`: SQLite database generated at runtime to store user IDs.

## License

This project is intended for educational and research purposes.
