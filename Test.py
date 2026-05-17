import random

colors = ["Red", "Green", "Blue", "Purple", "Yellow", "Orange"]
code_length = 4
max_attempts = 10

code = random.choices(colors, k=code_length)
attempts = 0

print(code)

while attempts < max_attempts:
    guess = input(f"Attempt {attempts + 1}/{max_attempts}. Enter your guess: ").strip().split()
    if len(guess) != code_length or not all(color in colors for color in guess):
        print("Invalid guess! Make sure to use the 4 colors in this game")
        continue

