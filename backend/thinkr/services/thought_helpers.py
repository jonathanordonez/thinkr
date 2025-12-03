"""
Helper functions for thought-related operations.

This module contains reusable business logic for thoughts,
including AI categorization workflows.
"""
from typing import List
from thinkr.models import Thought, Category


def normalize_category_name(name: str) -> str:
    """
    Normalize a category name for consistent storage.

    Args:
        name: The raw category name

    Returns:
        Normalized name (lowercase, trimmed)
    """
    if not isinstance(name, str):
        return ""
    return name.strip().lower()


def attach_ai_categories_to_thought(thought: Thought) -> None:
    """
    Attach AI-suggested categories to a thought.

    This function:
    1. Calls the AI categorizer with the thought's content
    2. Normalizes the returned category names
    3. Creates Category objects if they don't exist
    4. Attaches them to the thought (merging with existing categories)

    Args:
        thought: The Thought object to categorize

    Note:
        This function is designed to be failure-safe. If the AI call fails,
        the function logs the error but does not raise an exception, ensuring
        that thought creation is not blocked by AI failures.

        This function is structured to be easily convertible to an async
        task in the future without changing the public API.
    """
    from thinkr.services.ai_categorizer import categorize_thought_content

    try:
        # Call AI categorizer service
        ai_category_names = categorize_thought_content(thought.content)

        # Filter out invalid/empty names
        valid_names = []
        for name in ai_category_names:
            normalized = normalize_category_name(name)
            if normalized:
                valid_names.append(normalized)

        # Create or retrieve Category objects
        for name in valid_names:
            # Use get_or_create with case-insensitive lookup
            category, created = Category.objects.get_or_create(
                name__iexact=name,
                defaults={'name': name}
            )
            # Add to thought (idempotent - won't create duplicates)
            thought.categories.add(category)

    except Exception as e:
        # Log the error but don't raise - AI failure should not block thought creation
        # In the future, this could be logged to a proper logging service
        import sys
        print(f"AI categorization failed for thought {thought.id}: {e}", file=sys.stderr)
