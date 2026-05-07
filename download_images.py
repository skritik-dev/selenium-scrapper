from pathlib import Path
import requests
import pandas as pd

df = pd.read_csv("data.csv")
photos_dir = Path("photos")
photos_dir.mkdir(exist_ok=True)

for idx, row in df.iterrows():
    image_url = row["image_url"]

    try:
        response = requests.get(image_url, timeout=10)
        response.raise_for_status()
        ext = image_url.split(".")[-1].split("?")[0]
        if len(ext) > 5:
            ext = "jpg"

        filename = f"{idx}_{row['target']}.{ext}"
        filepath = photos_dir / filename

        with open(filepath, "wb") as f:
            f.write(response.content)

        print(f"Downloaded: {filepath}")

    except Exception as e:
        print(f"Failed for row {idx}: {e}")