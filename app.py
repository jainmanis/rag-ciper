import streamlit as st
import json
import ast

from rag.rag_pipeline import answer_query, check_for_prompt_injection
from ui.recipe_cards import render_recipe_card
from ui.helper_funcs import parse_response, format_chat_history

def clear_session():
    st.session_state.clear()

# -----------------------------
# Page config
# -----------------------------
st.set_page_config(
    page_title="Recipe Assistant (using RAG)",
    layout="centered"
)

st.title("RAG-ciper")
st.caption("Your intelligent recipes and ingredients assistant")

if "thinking_steps" not in st.session_state:
    st.session_state.thinking_steps = []

with st.sidebar:
    st.markdown(
        """
        <style>
        /* Make sidebar a flex column */
        section[data-testid="stSidebar"] > div {
            display: flex;
            flex-direction: column;
            height: 100%;
        }

        /* This spacer grows and pushes content down */
        .sidebar-spacer {
            flex-grow: 1;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.header("Progressing steps")
    steps_box = st.empty()

    def render_steps():
        log_text = "\n".join(
            f"{i+1}. {s}" for i, s in enumerate(st.session_state.thinking_steps)
        )
        steps_box.text_area(
            "Progressing steps",
            value=log_text,
            height=250,
            disabled=True,
        )

    render_steps()
    
    st.markdown('<div class="sidebar-spacer"></div>', unsafe_allow_html=True)
    st.button(
        "Clear session",
        type="primary",
        on_click=clear_session,
        use_container_width=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

def on_step(step: str):
    st.session_state.thinking_steps.append(step)
    render_steps()

# -----------------------------
# Initialize chat history
# -----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

if "scroll" not in st.session_state:
    st.session_state.scroll = False

# --------------------------------------------------
# Replay chat history
# --------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        content = parse_response(msg["content"])

        if "recipes" in content:
            for recipe in content["recipes"]:
                with st.expander(recipe.get("name", "Recipe"), expanded=False):
                    render_recipe_card(recipe)
        else:
            st.markdown(content.get("text", str(content)))


# --------------------------------------------------
# User input
# --------------------------------------------------
user_input = st.chat_input("Ask a recipe / ingredient question...")

if user_input:
    st.session_state.thinking_steps = []
    steps_box.empty()
    if check_for_prompt_injection(user_input, on_step=on_step):
            st.warning("Please ask questions relevant to recipes.")
    else:
        # ---- Add User message ----
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        # ---- Assistant message ----
        not_supported_message = "I can't handle that type of requests right now."
        with st.chat_message("assistant"):
            with st.spinner("Cooking up an answer..."):
                response = answer_query(
                    query=user_input,
                    chat_history=format_chat_history(st.session_state.messages),
                    on_step = on_step
                )

                response = parse_response(response)
                add_in_histrory = True
                if "recipes" in response:
                    for recipe in response["recipes"]:
                        with st.expander(recipe.get("name", "Recipe"), expanded=False):
                            render_recipe_card(recipe)
                else:
                    ans = response.get("text", str(response))
                    if ans:
                        try:
                            parsed = json.loads(ans)
                            if isinstance(parsed, dict):
                                st.markdown(ans)
                            else:
                                st.markdown(not_supported_message)
                        except json.JSONDecodeError:
                            try:
                                data = ast.literal_eval(ans)
                                add_in_histrory = False
                                st.markdown(not_supported_message)
                            except:
                                st.markdown(ans)
                    else:
                        add_in_histrory = False
                        st.markdown(not_supported_message)

                # ---- Save assistant response ----
                if add_in_histrory:
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response
                    })
                else:
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": not_supported_message
                    })