from pydantic import BaseModel, Field
from typing import List, Literal

class IntentOutput(BaseModel):
    intents: List[
        Literal[
            "overview",
            "ingredient",
            "instruction",
            "quick_facts",
            "keywords"
        ]
    ] = Field(
        ...,
        description="List of relevant intents for the user query"
    )