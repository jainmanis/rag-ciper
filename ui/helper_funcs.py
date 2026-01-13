import json
import streamlit.components.v1 as components

def parse_response(response):
    """
    Ensures the response is a dict. If the LLM returned a JSON string, parse it.
    If parsing fails, return dict with 'text' key.
    """
    if isinstance(response, dict):
        return response
    if isinstance(response, str):
        # Remove leading/trailing triple quotes
        response = response.strip()
        if response.startswith("```") and response.endswith("```"):
            response = response[3:-3].strip()
       
        
        if response.startswith("json"):
               response = response[4:].strip()   
        try:
            parsed = json.loads(response)
            if isinstance(parsed, dict):
                return parsed
            else:
                return {"text": str(parsed)}
        except json.JSONDecodeError:
            return {"text": response}
    return {"text": str(response)}

def format_chat_history(messages: list[dict], max_turns: int = 6) -> str:
    """
    Formats Streamlit chat history for prompt usage.
    """
    recent = messages[-max_turns:]
    lines = []

    for m in recent:
        role = "User" if m["role"] == "user" else "Assistant"
        lines.append(f"{role}: {m['content']}")

    return "\n".join(lines)

def scroll_to_bottom():
    components.html(
        """
        <script>
        (function() {
          const parentDoc = window.parent.document;

          // Streamlit's scrollable container (varies a bit by version)
          const scroller =
            parentDoc.querySelector('[data-testid="stAppViewContainer"]') ||
            parentDoc.querySelector('section.main') ||
            parentDoc.documentElement;

          // Wait a tick so the new message is actually in the DOM
          requestAnimationFrame(() => {
            setTimeout(() => {
              scroller.scrollTo({ top: scroller.scrollHeight, behavior: "smooth" });
            }, 50);
          });
        })();
        </script>
        """,
        height=0,
    )