import requests
from bs4 import BeautifulSoup
import pandas as pd

# Website URL
url = "https://quotes.toscrape.com/"

# Send GET request
response = requests.get(url)

# Check request status
if response.status_code == 200:
    print("Website accessed successfully!")
else:
    print("Failed to access website")
    exit()

# Parse HTML
soup = BeautifulSoup(response.text, "html.parser")

# Find all quote blocks
quotes = soup.find_all("div", class_= "quote")

# Store extracted data
data = []

# Extract quote and author
for quote in quotes:
    text = quote.find("span", class_="text").text
    author = quote.find("small", class_="author").text

    data.append({
        "Quote": text,
        "Author": author
    })

# Convert to DataFrame
df = pd.DataFrame(data)

# Save to CSV
df.to_csv("data/data.csv", index=False)

print("\nData scraped successfully!")
print(df)