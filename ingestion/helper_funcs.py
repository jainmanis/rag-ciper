from typing import List, Dict, Optional
import re

def extract_cooking_methods(instructions: str) -> list[str]:
    methods = set()

    method_map = {
        'bake': 'bake',
        'baking': 'bake',
        'roast': 'roast',
        'roasting': 'roast',
        'fry': 'fry',
        'frying': 'fry',
        'sauté': 'sauté',
        'sautéing': 'sauté',
        'boil': 'boil',
        'boiling': 'boil',
        'simmer': 'simmer',
        'simmering': 'simmer',
        'grill': 'grill',
        'grilling': 'grill',
        'broil': 'broil',
        'steam': 'steam',
        'steaming': 'steam',
        'blend': 'blend',
        'blending': 'blend',
        'mix': 'mix',
        'mixing': 'mix',
        'stir-fry': 'stir-fry'
    }

    instructions_lower = instructions.lower()

    for keyword, base_method in method_map.items():
        if keyword in instructions_lower:
            methods.add(base_method)

    return list(methods)

def extract_time_minutes(time_str: str) -> Optional[int]:
    """Extract total minutes from time string."""
    if not time_str:
        return None
    
    time_str = time_str.lower()
    total_minutes = 0
    
    # Extract minutes
    minutes = re.search(r'(\d+)\s*(?:minute|min|m)', time_str)
    if minutes:
        total_minutes += int(minutes.group(1))
    
    return total_minutes if total_minutes > 0 else None


def get_dietary_info(ingredients: List[str], tags: List[str]) -> List[str]:
    """Determine dietary information."""
    dietary = []
    
    ingredients_text = ' '.join(ingredients).lower()
    tags_text = ' '.join(tags).lower()
    
    
    if 'vegetarian' in tags_text or 'vegan' in tags_text:
        dietary.append('vegetarian')
    
    meat_keywords = ['chicken', 'beef', 'pork', 'lamb', 'turkey', 'meat']
    has_meat = any(meat in ingredients_text for meat in meat_keywords)
    
    seafood_keywords = ['fish', 'shrimp', 'prawn', 'salmon', 'tuna', 'seafood']
    has_seafood = any(seafood in ingredients_text for seafood in seafood_keywords)
    
    if has_seafood:
        dietary.append('seafood')
    
    
    dairy_keywords = ['cheese', 'cream', 'milk', 'butter', 'yogurt']
    has_dairy = any(dairy in ingredients_text for dairy in dairy_keywords)
    
    if 'keto' in tags_text:
        dietary.append('keto-friendly')
    
    gluten_keywords = ['pasta', 'bread', 'flour', 'wheat']
    has_gluten = any(gluten in ingredients_text for gluten in gluten_keywords)
    
    if not has_gluten:
        dietary.append('gluten-free')
    
    return dietary

def get_occasion(tags: List[str], time_minutes: Optional[int]) -> str:
    """Determine suitable occasion."""
    occasions = []
    
    if time_minutes and time_minutes <= 20:
        occasions.append('quick weeknight meals')
    elif time_minutes and time_minutes <= 45:
        occasions.append('casual dining')
    
    tags_text = ' '.join(tags).lower()
    
    if 'italian' in tags_text or 'pasta' in tags_text:
        occasions.append('Italian night')
    
    if 'dessert' in tags_text:
        occasions.append('desserts and treats')
    
    if 'breakfast' in tags_text:
        occasions.append('breakfast and brunch')
    
    return ', '.join(occasions) if occasions else 'any occasion'


def extract_keywords(recipe: Dict) -> List[str]:
    """Extract searchable keywords from recipe."""
    keywords = set()
    
    # Add recipe name words
    name_words = recipe.get('recipe_name', '').lower().split()
    keywords.update([w for w in name_words if len(w) > 3])
    
    # Add tags
    tags = recipe.get('tags', '').split(',')
    keywords.update([t.strip().lower() for t in tags if t.strip()])
    
    # Add first 4 ingredients
    ingredients = recipe.get('ingredients', '').split(',')
    for ing in ingredients[:4]:
        main_ingredient = ing.split()[0] if ing.strip() else ''
        if len(main_ingredient) > 4:
            keywords.add(main_ingredient.lower())
    
    return list(keywords)

def infer_complexity(instructions: str) -> str:
    """Determine recipe complexity from instructions."""
    if not instructions:
        return 'unknown'
    
    step_count = len([s for s in instructions.split('.') if s.strip()])
    
    complex_words = ['fold', 'temper', 'reduce', 'deglaze', 'caramelize', 
                    'emulsify', 'blanch', 'braise', 'julienne']
    
    has_complex = any(word in instructions.lower() for word in complex_words)
    
    if step_count <= 3 and not has_complex:
        return 'easy'
    elif step_count <= 6 and not has_complex:
        return 'medium'
    else:
        return 'advanced'