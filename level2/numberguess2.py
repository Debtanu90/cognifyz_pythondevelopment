
import numpy as np
import random

i= int(input("Enter lower point\n:"))
j= int(input("Enter upper point\n:"))
num = random.randint(i,j)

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