import requests
from bs4 import BeautifulSoup
from pathlib import Path
import hashlib
import re
from pydantic import BaseModel
from typing import List, Dict, Optional

CACHE_DIR = Path("data/html_cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)

def get_cache_path(url: str) -> Path:
    url_hash = hashlib.md5(url.encode("utf-8")).hexdigest()
    return CACHE_DIR / f"{url_hash}.html"

def fetch_recipe_instructions(url: str) -> str:
    cache_path = get_cache_path(url)

    if cache_path.exists():
        html = cache_path.read_text(encoding="utf-8")
    else:
        try:
            print(f"Fetching {url}")
            response = requests.get(url, timeout=100)
            response.raise_for_status()
            html = response.text
            cache_path.write_text(html, encoding="utf-8")
        except Exception as e:
            print(f"Failed to fetch {url}: {e}")
            return "Preparation instructions not available."

    soup = BeautifulSoup(html, "html.parser")
    ul_tag = soup.find('ul', class_='directions')

    if not ul_tag:
        print(url)
        return "Preparation instructions not available."
    instructions = ul_tag.get_text(separator='\n', strip=True)
    
    return instructions[:3000]

def get_time_value(time_str: str) -> int:
    if not time_str:
        return 0
    match = re.search(r'\d+', str(time_str))
    return int(match.group()) if match else 0

def get_recipe_category(ingredients: str) -> str:
    ingredients_text = ingredients.lower()

    categories = {
        'meat': ['chicken', 'beef', 'pork', 'lamb', 'turkey', 'duck', 'veal', 'bacon', 'sausage', 'ham', 'steak', 'ground beef', 'mince'],
        'seafood': ['fish', 'salmon', 'tuna', 'shrimp', 'prawn', 'crab', 'lobster', 'cod', 'tilapia', 'anchovy', 'sardine', 'clam', 'mussel', 'oyster', 'scallop', 'calamari', 'squid'],
        'poultry': ['chicken', 'turkey', 'duck', 'quail', 'chicken breast', 'chicken thigh'],
        'vegetarian': ['tofu', 'tempeh', 'seitan', 'paneer', 'halloumi'],
        'legumes': ['beans', 'lentils', 'chickpeas', 'black beans', 'kidney beans', 'pinto beans', 'navy beans', 'split peas', 'edamame'],
        'pasta': ['pasta', 'spaghetti', 'penne', 'fettuccine', 'linguine', 'macaroni', 'rigatoni', 'lasagna', 'noodles', 'ramen', 'udon'],
        'rice': ['rice', 'basmati', 'jasmine rice', 'brown rice', 'wild rice', 'risotto', 'arborio'],
        'soup_stew': ['broth', 'stock', 'soup', 'stew', 'chowder', 'bouillon'],
        'salad': ['lettuce', 'arugula', 'spinach', 'mixed greens', 'romaine', 'kale', 'salad'],
        'breakfast': ['eggs', 'bacon', 'pancake', 'waffle', 'oatmeal', 'cereal', 'breakfast sausage', 'hash brown'],
        'dessert': ['cake', 'cookie', 'brownie', 'frosting', 'icing', 'vanilla extract'],
        'baked_goods': ['flour', 'yeast', 'baking powder', 'baking soda', 'dough', 'pastry'],
        'pizza': ['pizza dough', 'pizza sauce', 'mozzarella', 'pepperoni'],
        'mexican': ['tortilla', 'salsa', 'jalapeño', 'cilantro', 'cumin', 'chipotle', 'taco', 'enchilada', 'queso'],
        'asian': ['soy sauce', 'sesame oil', 'ginger', 'rice vinegar', 'mirin', 'fish sauce', 'hoisin', 'sriracha'],
        'italian': ['parmesan', 'mozzarella', 'basil', 'oregano', 'marinara', 'pesto', 'balsamic'],
        'indian': ['curry', 'turmeric', 'cumin', 'coriander', 'garam masala', 'cardamom', 'naan', 'basmati']
    }
    
    # Dietary tags
    dietary_keywords = {
        'vegan': ['tofu', 'tempeh', 'nutritional yeast', 'plant-based', 'vegan'],
        'dairy_free': ['coconut milk', 'almond milk', 'dairy-free'],
        'gluten_free': ['gluten-free', 'almond flour', 'coconut flour'],
        'low_carb': ['cauliflower rice', 'zucchini noodles', 'shirataki'],
        'keto': ['heavy cream', 'coconut oil', 'almond flour', 'cream cheese']
    }
    
    # Detect categories
    detected_categories = []
    for category, keywords in categories.items():
        if any(keyword in ingredients_text for keyword in keywords):
            detected_categories.append(category)
    
    # Detect dietary tags
    dietary_tags = []
    for tag, keywords in dietary_keywords.items():
        if any(keyword in ingredients_text for keyword in keywords):
            dietary_tags.append(tag)
    
    # Check for animal products to determine vegetarian/vegan
    animal_products = ['meat', 'seafood', 'poultry', 'eggs', 'chicken', 'beef', 'pork', 'fish', 'shrimp']
    has_animal = any(product in ingredients_text for product in animal_products)
    
    dairy_products = ['milk', 'cheese', 'butter', 'cream', 'yogurt', 'sour cream']
    has_dairy = any(dairy in ingredients_text for dairy in dairy_products)
    
    # Determine if vegetarian or vegan
    if not has_animal:
        if not has_dairy:
            dietary_tags.append('vegan')
        dietary_tags.append('vegetarian')
    
    # Determine primary category (priority order)
    primary_category = 'general'
    priority = ['dessert', 'breakfast', 'pizza', 'pasta', 'soup_stew', 'salad', 
                'seafood', 'poultry', 'meat', 'legumes', 'rice', 'baked_goods']
    
    for cat in priority:
        if cat in detected_categories:
            primary_category = cat
            break
    
    # Cuisine detection
    cuisines = []
    if 'mexican' in detected_categories:
        cuisines.append('Mexican')
    if 'asian' in detected_categories:
        cuisines.append('Asian')
    if 'italian' in detected_categories:
        cuisines.append('Italian')
    if 'indian' in detected_categories:
        cuisines.append('Indian')
    
    all_tags = [primary_category] + cuisines + dietary_tags
    return ', '.join(all_tags)

def get_unique_tags(tags: str) -> str:
    """
    Return unique tags from comma-separated string (case-insensitive).
    """
    if not tags:
        return ''
    
    # Split tags and clean them
    tag_list = [tag.strip() for tag in tags.split(',') if tag.strip()]
    
    seen = set()
    unique_tags = []
    
    for tag in tag_list:
        tag_lower = tag.lower()
        if tag_lower not in seen:
            unique_tags.append(tag)
            seen.add(tag_lower)
    
    return ', '.join(unique_tags)

def normalize_recipe(recipe: dict) -> dict:
    ingredients = recipe.get("ingredients", "").replace("\n", ", ")
    instructions = fetch_recipe_instructions(recipe.get("url", ""))
    recipe_id = hashlib.md5(recipe.get("url", "").encode("utf-8")).hexdigest()
    cooking_time = get_time_value(recipe.get("cookTime")) + get_time_value(recipe.get("prepTime"))
    if cooking_time > 0:
        cookTime = f"""{cooking_time} minutes"""
    else:   
        cookTime = ""
    category = get_recipe_category(ingredients)

    return {
            'recipe_id': recipe_id,
            'recipe_name': recipe.get('name').strip(),
            'ingredients': ingredients.strip(),
            'instructions': instructions.strip(),
            'source_url': recipe.get('url'),
            'video_url': "",
            'preparation_time': cookTime,
            'number_of_servings': recipe.get('recipeYield'),
            'tags': category
        }

def normalize_recipe_source_2(recipe: dict) -> dict:
    # Extract and combine ingredients with measurements

    meal = recipe.get('meals', [{}])[0]

    ingredients = []
    for i in range(1, 21):  # TheMealDB has up to 20 ingredients
        ingredient = meal.get(f'strIngredient{i}')
        measure = meal.get(f'strMeasure{i}')
        
        # Only add if ingredient exists and is not None/empty
        if ingredient and ingredient.strip():
            # Combine measure and ingredient if measure exists
            if measure and measure.strip():
                ingredients.append(f"{measure.strip()} {ingredient.strip()}")
            else:
                ingredients.append(ingredient.strip())
    
    # Join ingredients into a comma-separated string
    ingredients_str = ', '.join(ingredients)
    
    # Combine tags from Category, Area, and Tags
    all_tags = []
    if meal.get('strCategory'):
        all_tags.append(str(meal['strCategory']).strip())
    
    if meal.get('strArea'):
        all_tags.append(str(meal['strArea']).strip())
    
    if meal.get('strTags'):
        existing_tags = str(meal['strTags']).split(',')
        all_tags.extend([tag.strip() for tag in existing_tags if tag.strip()])
    
    tags = ', '.join(all_tags) if all_tags else ''
    
    category = get_recipe_category(ingredients_str)
    if category and category not in tags:
        if tags:
            tags += f", {category}"
        else:
            tags = category 

    tags = get_unique_tags(tags)

    recipe_id = hashlib.md5(meal.get('idMeal', '').encode("utf-8")).hexdigest()

    # Build normalized recipe
    normalized = {
        'recipe_id': recipe_id,
        'recipe_name': meal.get('strMeal', '').strip(),
        'ingredients': ingredients_str,
        'instructions': meal.get('strInstructions', '').strip(),
        'source_url': meal.get('strSource', '') or '',
        'video_url': meal.get('strYoutube', '') or '',
        'preparation_time': '',
        'number_of_servings': '',
        'tags': tags
    }
    
    # Remove empty values if needed
    normalized = {k: v for k, v in normalized.items() if v is not None}
    
    return normalized