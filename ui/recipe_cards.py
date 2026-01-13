import streamlit as st

def render_recipe_card(recipe: dict):
    st.subheader(recipe.get("name", "New Recipe"))

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"** Cook Time:** {recipe.get('cookTime', 'N/A')}")
        if recipe.get("source_url"):
            st.markdown(f"** Source:** [View recipe]({recipe['source_url']})")

    with col2:
        if recipe.get("video_url"):
            st.video(recipe["video_url"])

    st.markdown("### Ingredients")
    for ing in recipe.get("ingredients", []):
        st.markdown(f"- {ing}")

    st.markdown("### Instructions")
    instructions = recipe.get("instructions")
    if instructions:
        if isinstance(instructions, str):
            st.markdown({instructions.replace('{', '').replace('}', '')})
        else:
            for i, step in enumerate(recipe.get("instructions", []), start=1):
                st.markdown(f"{i}. {step}")
    else:
        st.markdown("See source link for Instructions.")

    if recipe.get("reason"):
        st.info(recipe["reason"])