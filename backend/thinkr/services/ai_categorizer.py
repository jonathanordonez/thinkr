"""
AI-powered categorization service for thoughts.

This module provides functions to categorize thought content using OpenAI's API.
All OpenAI-related logic is isolated here to enable easy mocking in tests and
potential future migration to async workflows.
"""
import os
import json
from typing import List


def categorize_thought_content(content: str) -> List[str]:
    """
    Categorize a thought's content using OpenAI API.

    Args:
        content: The thought content to categorize

    Returns:
        A list of 1-3 normalized category names (lowercase, trimmed)

    Raises:
        Exception: If the OpenAI API call fails for any reason

    Note:
        This function is designed to be easily mocked in tests.
        All normalization of category names happens here to keep
        the calling code simple.
    """
    from openai import OpenAI

    # Get API key from environment
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable not set")

    client = OpenAI(api_key=api_key)

    # Build the categorization prompt
    system_prompt = """You are a categorization engine for a thought journaling app. Given a single user thought, extract 1-3 high-level psychological or thematic categories that describe the thought.

Rules:
- Categories must be high-level, not overly specific.
- Categories should help with understanding mental state, habits, work/life themes, or self-reflection.
- Return only categories that are truly relevant (quality over quantity).
- Prefer one-word, lowercase category names where possible (e.g., 'anxiety', 'work', 'relationships', 'motivation').
- Avoid returning multiple categories with nearly identical meaning in a single response.
- Always respond as a JSON object with the following shape:
  { "categories": ["cat1", "cat2", "..."] }"""

    user_prompt = f"Categorize this thought:\n\n{content}"

    # Call OpenAI API
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
        max_tokens=100
    )

    # Parse the response
    response_text = response.choices[0].message.content
    try:
        response_data = json.loads(response_text)
        categories = response_data.get("categories", [])

        if not isinstance(categories, list):
            return []

        # Normalize: trim, lowercase, filter empty
        normalized = []
        for cat in categories:
            if isinstance(cat, str):
                normalized_cat = cat.strip().lower()
                if normalized_cat:
                    normalized.append(normalized_cat)

        # Limit to 3 categories
        return normalized[:3]

    except (json.JSONDecodeError, KeyError):
        # Invalid response format
        return []
