from load_data import load_recipes, load_recipes_from_directory
from normalize import normalize_recipe, normalize_recipe_source_2
from chunking import create_semantic_chunks
from embeddings import create_chroma_vectorstore
import os
from dotenv import load_dotenv, find_dotenv
_ = load_dotenv(find_dotenv())

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

recipes_source_1 = load_recipes("data/recipes.json")
normalized_recipes_source_1 = [normalize_recipe(r) for r in recipes_source_1]

recipes_source_2 = load_recipes_from_directory("data/json")
normalized_recipes_source_2 = [normalize_recipe_source_2(r) for r in recipes_source_2]

# all recipes aggregated
all_recipes = normalized_recipes_source_1 + normalized_recipes_source_2

# creating documents and chunking
chunks = []
for recipe in all_recipes:
    chunks.extend(create_semantic_chunks(recipe))

# creating vectorstore
vectorstore = create_chroma_vectorstore(chunks, OPENAI_API_KEY)