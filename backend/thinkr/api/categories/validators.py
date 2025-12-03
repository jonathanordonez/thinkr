def validate_category_payload(data):
    """
    Validate category creation/update payload.
    Returns (True, cleaned_data) on success or (False, errors) on failure.
    """
    errors = {}
    cleaned = {}

    # Validate name
    name = data.get("name")
    if name is None:
        errors["name"] = "Name is required"
    else:
        name = str(name).strip()
        if not name:
            errors["name"] = "Name cannot be empty"
        elif len(name) > 100:
            errors["name"] = "Name cannot exceed 100 characters"
        else:
            cleaned["name"] = name

    # Validate description (optional)
    description = data.get("description")
    if description is not None:
        cleaned["description"] = str(description).strip()

    if errors:
        return False, errors

    return True, cleaned
