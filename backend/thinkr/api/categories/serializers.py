def serialize_category(category):
    """
    Serialize a single Category instance to a dictionary.
    Trims whitespace from fields.
    """
    return {
        "id": category.id,
        "name": category.name.strip() if category.name else "",
        "description": category.description.strip() if category.description else None,
        "created_at": category.created_at.isoformat(),
        "updated_at": category.updated_at.isoformat(),
    }


def serialize_categories(categories):
    """
    Serialize a list of Category instances.
    """
    return [serialize_category(cat) for cat in categories]
