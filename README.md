# Datheon_Internship
# Task_1 - Hangman Game
A command line Hangman game built in Python as part of the Datheon Internship(Task_1)

# Overview of Project
This project is a classic word guessing game in which players try to solve the hidden word puzzle by guessing one letter at a time before running out attempts. It features ASCII art visuals in the terminal to display the progress of Hangman with each incorrect attempt.

# Key Features
 1. Interactive Gameplay: It guesses letters one by one directly in terminal.
 2. ASCII Visuals: Dynamic hangman stages drawn in the console based on remaning lives.
 3. Input validation: Handles repeated guesses and valid characters smoothly.
 4. Win/Loss Detection: Tracks player attempts and announces victory or gamw over the hidden word.

# How to play:
 1. Run the script to start a new game.
 2. look at the blank spaces representing the hidden word.
 3. Type a single letter and press "Enter".
 4. Keep guessing until you complete the word or run out of tries.
 5. Then press 'y' to continue the game Or 'n' to exit the game

# Task_2

## 📌 Overview
This project provides a simple, fast way to manage and evaluate stock investments without relying on external libraries or paid APIs. By leveraging Python's built-in `csv` module and standard File I/O operations, it reads trade logs and current market prices from CSV files to generate an accurate summary of your portfolio's financial health.

## ✨ Key Features
* **Zero External Dependencies:** Built 100% with Python's standard library—no `pip install` required.
* **Automated P&L Calculations:** Computes total invested capital, current market value, absolute profit/loss, and percentage returns (ROI %) per stock and across the entire portfolio.
* **Portfolio Weightage:** Calculates the percentage allocation of each stock relative to the total portfolio value.
* **CSV Report Export:** Automatically writes calculated performance metrics to an output summary CSV file for easy viewing or archiving.

## 🛠️ Tech Stack
* **Language:** Python 3.x
* **Modules & Concepts:** `csv` module (`DictReader` / `DictWriter`), Standard File I/O (`open()`, context managers)

## 🚀 Getting Started

### Prerequisites
Ensure you have **Python 3** installed on your system:
```bash
python --version
```

### Setup & Execution
1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd stock-portfolio-tracker
   ```
2. **Prepare your input CSV:**
   Add your stock details to `data/portfolio.csv` following this format:
   ```csv
   Ticker,Quantity,Buy_Price,Current_Price
   TCS,10,3500.00,3850.00
   INFY,25,1400.00,1520.00
   HDFCBANK,15,1600.00,1580.00
   ```
3. **Run the tracker:**
   ```bash
   python tracker.py
   ```
4. **View results:**
   Check the console output for a quick breakdown or open `data/performance_summary.csv` for the exported report.

## 📊 Sample Output (`performance_summary.csv`)

| Ticker         | Shares     | Avg. buy    | Current   | Market value    | Gain/loss  | Gain/loss % |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| ABT            |    10 $ |   150.00 $  |  104.10 $  |   1,041.00 $ |  -459.00    |  -30.60% |
| MMM            |    15 $ |   120.00 $  |  186.55 $  |   2,798.25 $ |   998.25    |   55.46% |
| ALB            |    22 $ |   180.00 $  |   78.61 $  |   1,729.42 $ | -2,230.58   |  -56.33% |

## 🔮 Future Enhancements
* Add support for multiple buy/sell transactions per ticker to calculate weighted average buy prices.
* Include CLI menu options to interactively add or update holdings directly from the terminal.
* Implement basic error handling for missing files or malformed CSV rows.
