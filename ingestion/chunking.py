from langchain_core.documents import Document
from typing import List, Dict
from helper_funcs import extract_cooking_methods, extract_time_minutes, get_dietary_info, get_occasion, extract_keywords, infer_complexity

def create_semantic_chunks(recipe: Dict) -> List[Document]:
        """
        Create multiple specialized chunks per recipe for optimal retrieval.
        
        Strategy:
        1. Overview chunk - For general recipe queries
        2. Ingredient-focused chunk - For ingredient-based searches
        3. Instruction chunk - For cooking method queries
        4. Quick-facts chunk - For time/serving/dietary filtering
        5. Keyword chunk - For enhancing semantic search with key terms
        """
        chunks = []
        recipe_name = recipe.get('recipe_name', 'Unknown Recipe')
        recipe_id = recipe.get('recipe_id', '')
        
        # ingredients
        ingredients = recipe.get('ingredients', '')
        ingredients_list = [ing.strip() for ing in ingredients.split(',') if ing.strip()]
        
        # tags
        tags = recipe.get('tags', '')
        tags_list = [tag.strip() for tag in tags.split(',') if tag.strip()]
        
        # ============================================
        # CHUNK 1: RECIPE OVERVIEW
        # ============================================
        instructions = recipe.get('instructions', '')
        overview_content = f"""Recipe: {recipe_name}

Main Ingredients: {', '.join(ingredients_list[:8])}
{'...' if len(ingredients_list) > 8 else ''}

Cuisine & Style: {tags}

Cooking Instructions:
{instructions}

Preparation Time: {recipe.get('preparation_time', 'Not specified')}
Servings: {recipe.get('number_of_servings', 'Not specified')}

This is a {tags.split(',')[0] if tags else 'delicious'} recipe that uses {ingredients_list[0] if ingredients_list else 'various ingredients'}."""

        chunks.append(Document(
            page_content=overview_content,
            metadata={
                'recipe_id': recipe_id,
                'recipe_name': recipe_name,
                'chunk_type': 'overview',
                'tags': ", ".join(tags_list),
                'source_url': recipe.get('source_url', ''),
                'video_url': recipe.get('video_url', ''),
                'preparation_time': recipe.get('preparation_time', ''),
                'servings': recipe.get('number_of_servings', '')
            }
        ))
        
        # ============================================
        # CHUNK 2: INGREDIENT-FOCUSED
        # ============================================
        ingredient_content = f"""Recipe: {recipe_name}

Complete Ingredient List:
{ingredients}

Total Ingredients: {len(ingredients_list)}
Key Ingredients: {', '.join(ingredients_list[:5])}

Recipe Category: {', '.join(tags_list[:2]) if tags_list else 'general'}"""

        chunks.append(Document(
            page_content=ingredient_content,
            metadata={
                'recipe_id': recipe_id,
                'recipe_name': recipe_name,
                'chunk_type': 'ingredients',
                'ingredients_list': ", ".join(ingredients_list),
                'ingredient_count': len(ingredients_list),
                'tags': ", ".join(tags_list),
                'source_url': recipe.get('source_url', ''),
                'video_url': recipe.get('video_url', '')
            }
        ))
        
        # ============================================
        # CHUNK 3: COOKING INSTRUCTIONS
        # ============================================
        instructions = recipe.get('instructions', '')
        
        # Infer cooking complexity
        complexity = infer_complexity(instructions)
        cooking_methods = extract_cooking_methods(instructions)
        
        instruction_content = f"""Recipe: {recipe_name}

Cooking Instructions:
{instructions}

Cooking Methods: {', '.join(cooking_methods) if cooking_methods else 'standard cooking'}
Complexity: {complexity}"""

        chunks.append(Document(
            page_content=instruction_content,
            metadata={
                'recipe_id': recipe_id,
                'recipe_name': recipe_name,
                'chunk_type': 'instructions',
                'complexity': complexity,
                'cooking_methods': ", ".join(cooking_methods),
                'source_url': recipe.get('source_url', ''),
                'video_url': recipe.get('video_url', '')
            }
        ))
        
        # ============================================
        # CHUNK 4: QUICK FACTS
        # ============================================
        prep_time = recipe.get('preparation_time', '')
        servings = recipe.get('number_of_servings', '')
        
        # Extract time in minutes for filtering
        time_minutes = extract_time_minutes(prep_time)
        
        # Determine dietary tags
        dietary_info = get_dietary_info(ingredients_list, tags_list)
        
        quick_facts_content = f"""Recipe: {recipe_name}

Preparation Time: {prep_time if prep_time else 'Not specified'}
Servings: {servings if servings else 'Not specified'}
Categories: {tags}

Dietary Information: {', '.join(dietary_info) if dietary_info else 'Standard'}

Suitable for: {get_occasion(tags_list, time_minutes)}"""

        chunks.append(Document(
            page_content=quick_facts_content,
            metadata={
                'recipe_id': recipe_id,
                'recipe_name': recipe_name,
                'chunk_type': 'quick_facts',
                'preparation_time': prep_time,
                'time_minutes': time_minutes,
                'servings': servings,
                'tags': ", ".join(tags_list),
                'dietary_tags': ", ".join(dietary_info),
                'source_url': recipe.get('source_url', ''),
                'video_url': recipe.get('video_url', '')
            }
        ))
        
        # ============================================
        # CHUNK 5: KEYWORDS
        # ============================================
        keywords = extract_keywords(recipe)
        
        keyword_content = f"""Recipe: {recipe_name}

Searchable Terms: {', '.join(keywords)}

Main Dish Type: {tags_list[0] if tags_list else 'general'}
Primary Ingredient: {ingredients_list[0] if ingredients_list else 'various'}"""

        chunks.append(Document(
            page_content=keyword_content,
            metadata={
                'recipe_id': recipe_id,
                'recipe_name': recipe_name,
                'chunk_type': 'keywords',
                'keywords': ", ".join(keywords),
                'tags': ", ".join(tags_list),
                'source_url': recipe.get('source_url', ''),
                'video_url': recipe.get('video_url', '')
            }
        ))
        
        return chunks