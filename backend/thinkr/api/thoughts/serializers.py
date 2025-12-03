"""
Serializers for Thought API endpoints.
Handles validation and serialization of Thought objects.
"""


def validate_thought_data(data, is_update=False):
    """
    Validate thought data from request.

    Args:
        data: Dictionary of thought data
        is_update: Boolean indicating if this is an update operation

    Returns:
        tuple: (is_valid, errors_dict)
    """
    errors = {}

    # Content validation (required for create, optional for update)
    if not is_update:
        if 'content' not in data:
            errors['content'] = 'Content is required'
        elif not data.get('content', '').strip():
            errors['content'] = 'Content cannot be empty'
    else:
        # For updates, if content is provided, it must not be empty
        if 'content' in data and not data['content'].strip():
            errors['content'] = 'Content cannot be empty'

    # Title validation (max length)
    if 'title' in data and data['title']:
        if len(data['title']) > 150:
            errors['title'] = 'Title cannot exceed 150 characters'

    # Category validation (max length)
    if 'category' in data and data['category']:
        if len(data['category']) > 50:
            errors['category'] = 'Category cannot exceed 50 characters'

    # Clarity score validation (numeric, 0.0-1.0)
    if 'clarity_score' in data and data['clarity_score'] is not None:
        try:
            score = float(data['clarity_score'])
            if score < 0.0 or score > 1.0:
                errors['clarity_score'] = 'Clarity score must be between 0.0 and 1.0'
        except (ValueError, TypeError):
            errors['clarity_score'] = 'Clarity score must be a number'

    # User validation (required for create)
    if not is_update and 'user_id' not in data:
        errors['user_id'] = 'User ID is required'

    # Reject unknown fields
    allowed_fields = {'title', 'content', 'category', 'sentiment', 'clarity_score', 'user_id'}
    unknown_fields = set(data.keys()) - allowed_fields
    if unknown_fields:
        errors['unknown_fields'] = f'Unknown fields: {", ".join(unknown_fields)}'

    is_valid = len(errors) == 0
    return is_valid, errors


def clean_thought_data(data):
    """
    Clean and sanitize thought data.
    Strips whitespace from text fields.

    Args:
        data: Dictionary of thought data

    Returns:
        dict: Cleaned data
    """
    cleaned = {}

    # Strip whitespace from text fields
    for field in ['title', 'content', 'category', 'sentiment']:
        if field in data and data[field]:
            cleaned[field] = data[field].strip()
        elif field in data:
            cleaned[field] = data[field]

    # Pass through numeric fields
    if 'clarity_score' in data:
        cleaned['clarity_score'] = data['clarity_score']

    # Pass through user_id
    if 'user_id' in data:
        cleaned['user_id'] = data['user_id']

    return cleaned


def serialize_thought(thought):
    """
    Serialize a Thought model instance to dictionary.

    Args:
        thought: Thought model instance

    Returns:
        dict: Serialized thought data
    """
    return {
        'id': thought.id,
        'user_id': thought.user_id,
        'title': thought.title,
        'content': thought.content,
        'category': thought.category,
        'sentiment': thought.sentiment,
        'clarity_score': thought.clarity_score,
        'created_at': thought.created_at.isoformat(),
        'updated_at': thought.updated_at.isoformat(),
    }


def serialize_thoughts(thoughts):
    """
    Serialize a list of Thought model instances.

    Args:
        thoughts: QuerySet or list of Thought instances

    Returns:
        list: List of serialized thought dictionaries
    """
    return [serialize_thought(thought) for thought in thoughts]
