#Open and read the file
with open("sample.txt", "r") as file:
    text = file.read()

# Convert text to lowercase
text = text.lower()

# Remove the punctuation
for char in ".,!?;:\"'()[]{}":
    text = text.replace(char, "")

# Split text into words
words = text.split()

# Dictionary for storing word counts
word_count = {}

# Count occurrences
for word in words:
    if word in word_count:
        word_count[word] += 1
    else:
        word_count[word] = 1


# Display results in alphabetical order
print("Word Conunts:\n")

for word in sorted(word_count):
    print(f"{word} : {word_count[word]}")