import numpy as np
import random

num = random.randint(1,100)

print("============")
print("GAME STARTED")
print("============\n")

guess=int(input("Enter your guess:"))

while True:
  if num==guess:
    print("You guessed the right number!")
    break
  elif num>guess:
    print("your guess is too low!,Try Again!")
    guess = int(input("try:"))
  else:
    print("your guess is too high!,Try Again!")
    guess = int(input("try:"))