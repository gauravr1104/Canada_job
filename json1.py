'''import json

# Load JSON
with open("seen_article_ids.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Check for duplicates
if len(data) != len(set(data)):
    print("Duplicates found!")
else:
    print("No duplicates.")'''

import pandas as pd

df = pd.read_csv("jobbank_jobs.csv")

# Count duplicates
duplicate_count = df.duplicated(subset=["Article_id"]).sum()

print(f"Total rows: {len(df)}")
print(f"Duplicate Article_id count: {duplicate_count}")