import json
from pathlib import Path
from typing import List, Dict

def load_recipes(json_path: str):
    path = Path(json_path)

    if not path.exists():
        raise FileNotFoundError(f"{json_path} not found")

    recipes = []
    with open(path, 'r', encoding='utf-8-sig') as f:
        for line in f:
            line = line.strip()
            if line:
                recipes.append(json.loads(line))

    print(f"Loaded {len(recipes)} recipes")
    return recipes


def load_recipes_from_directory(directory_path: str) -> List[Dict]:
    all_recipes = []
    directory = Path(directory_path)
    json_files = list(directory.glob("meal*.json"))
    
    for json_file in json_files:
        try:
            with json_file.open('r', encoding='utf-8') as f:
                recipe_data = json.load(f)
                
                all_recipes.append(recipe_data)
        except Exception as e:
            print(f"Error loading {json_file.name}: {e}")
    
    print(f"Loaded: {len(all_recipes)} recipes")
    return all_recipes