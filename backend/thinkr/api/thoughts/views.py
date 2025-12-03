"""
CRUD API views for Thought endpoints.
"""
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.exceptions import ObjectDoesNotExist

from thinkr.models import Thought, User
from .serializers import (
    validate_thought_data,
    clean_thought_data,
    serialize_thought,
    serialize_thoughts,
)


# New view wrappers for collection and detail endpoints
@csrf_exempt
def thoughts_collection(request):
    if request.method == 'GET':
        return list_thoughts(request)
    elif request.method == 'POST':
        return create_thought(request)
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def thoughts_detail(request, thought_id):
    if request.method == 'GET':
        return retrieve_thought(request, thought_id)
    elif request.method == 'PUT':
        return update_thought(request, thought_id)
    elif request.method == 'DELETE':
        return delete_thought(request, thought_id)
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def create_thought(request):
    """
    Create a new thought.
    POST /api/thoughts/

    Request body:
        {
            "user_id": 1,
            "title": "Optional title",
            "content": "Required content",
            "sentiment": "Optional sentiment",
            "clarity_score": 0.8
        }

    Response:
        {"success": true, "data": {...}}
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    # Clean and validate data
    cleaned_data = clean_thought_data(data)
    is_valid, errors = validate_thought_data(cleaned_data, is_update=False)

    if not is_valid:
        return JsonResponse(errors, status=400)

    # Verify user exists
    try:
        user = User.objects.get(id=cleaned_data['user_id'])
    except ObjectDoesNotExist:
        return JsonResponse({'error': 'User not found'}, status=404)

    # Create thought
    thought = Thought.objects.create(
        user=user,
        title=cleaned_data.get('title'),
        content=cleaned_data['content'],
        sentiment=cleaned_data.get('sentiment'),
        clarity_score=cleaned_data.get('clarity_score'),
    )

    # Handle category_ids (ManyToMany relationship)
    if 'category_ids' in cleaned_data:
        thought.categories.set(cleaned_data['category_ids'])

    # Attach AI-suggested categories (STORY_003)
    # This function is failure-safe and won't block thought creation
    from thinkr.services.thought_helpers import attach_ai_categories_to_thought
    attach_ai_categories_to_thought(thought)

    return JsonResponse(serialize_thought(thought), status=201)


@csrf_exempt
def list_thoughts(request):
    """
    List all thoughts for a user.
    GET /api/thoughts/?user_id=1

    Response:
        {"success": true, "data": [{...}, {...}]}
    """
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    user_id = request.GET.get('user_id')

    if not user_id:
        return JsonResponse({'error': 'user_id query parameter is required'}, status=400)

    try:
        user_id = int(user_id)
    except ValueError:
        return JsonResponse({'error': 'user_id must be a number'}, status=400)

    # Verify user exists
    try:
        user = User.objects.get(id=user_id)
    except ObjectDoesNotExist:
        return JsonResponse({'error': 'User not found'}, status=404)

    # Get all thoughts for user (ordered by created_at descending via model Meta)
    thoughts = Thought.objects.filter(user=user)

    return JsonResponse(serialize_thoughts(thoughts), safe=False)


@csrf_exempt
def retrieve_thought(request, thought_id):
    """
    Retrieve a single thought by ID.
    GET /api/thoughts/<id>/

    Response:
        {"success": true, "data": {...}}
    """
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        thought = Thought.objects.get(id=thought_id)
    except ObjectDoesNotExist:
        return JsonResponse({'error': 'Thought not found'}, status=404)

    return JsonResponse(serialize_thought(thought))


@csrf_exempt
def update_thought(request, thought_id):
    """
    Update an existing thought.
    PUT /api/thoughts/<id>/

    Request body:
        {
            "title": "Updated title",
            "content": "Updated content",
            ...
        }

    Response:
        {"success": true, "data": {...}}
    """
    if request.method != 'PUT':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        thought = Thought.objects.get(id=thought_id)
    except ObjectDoesNotExist:
        return JsonResponse({'error': 'Thought not found'}, status=404)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    # Clean and validate data
    cleaned_data = clean_thought_data(data)
    is_valid, errors = validate_thought_data(cleaned_data, is_update=True)

    if not is_valid:
        return JsonResponse(errors, status=400)

    # Update fields
    if 'title' in cleaned_data:
        thought.title = cleaned_data['title']
    if 'content' in cleaned_data:
        thought.content = cleaned_data['content']
    if 'sentiment' in cleaned_data:
        thought.sentiment = cleaned_data['sentiment']
    if 'clarity_score' in cleaned_data:
        thought.clarity_score = cleaned_data['clarity_score']

    thought.save()

    # Handle category_ids (ManyToMany relationship)
    if 'category_ids' in cleaned_data:
        thought.categories.set(cleaned_data['category_ids'])

    return JsonResponse(serialize_thought(thought))


@csrf_exempt
def delete_thought(request, thought_id):
    """
    Delete a thought.
    DELETE /api/thoughts/<id>/

    Response:
        {"success": true, "data": {"message": "Thought deleted"}}
    """
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        thought = Thought.objects.get(id=thought_id)
    except ObjectDoesNotExist:
        return JsonResponse({'error': 'Thought not found'}, status=404)

    thought.delete()
    from django.http import HttpResponse
    return HttpResponse(status=204)


@csrf_exempt
def add_thought_category(request, thought_id):
    """
    Append a category to a thought.
    POST /api/thoughts/<id>/categories/add/

    Request body:
        {"category_id": <int>}

    Response:
        Serialized thought with updated category_ids
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    # Verify thought exists
    try:
        thought = Thought.objects.get(id=thought_id)
    except ObjectDoesNotExist:
        return JsonResponse({'error': 'Thought not found'}, status=404)

    # Parse JSON
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    # Validate category_id is present
    if 'category_id' not in data:
        return JsonResponse({'category_id': 'This field is required'}, status=400)

    category_id = data['category_id']

    # Validate category_id is an integer
    if not isinstance(category_id, int):
        return JsonResponse({'category_id': 'Must be an integer'}, status=400)

    # Verify category exists
    from thinkr.models import Category
    try:
        category = Category.objects.get(id=category_id)
    except ObjectDoesNotExist:
        return JsonResponse({'category_id': 'Category not found'}, status=400)

    # Add category to thought
    thought.categories.add(category)

    return JsonResponse(serialize_thought(thought))


@csrf_exempt
def remove_thought_category(request, thought_id):
    """
    Remove a category from a thought.
    POST /api/thoughts/<id>/categories/remove/

    Request body:
        {"category_id": <int>}

    Response:
        Serialized thought with updated category_ids
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    # Verify thought exists
    try:
        thought = Thought.objects.get(id=thought_id)
    except ObjectDoesNotExist:
        return JsonResponse({'error': 'Thought not found'}, status=404)

    # Parse JSON
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    # Validate category_id is present
    if 'category_id' not in data:
        return JsonResponse({'category_id': 'This field is required'}, status=400)

    category_id = data['category_id']

    # Validate category_id is an integer
    if not isinstance(category_id, int):
        return JsonResponse({'category_id': 'Must be an integer'}, status=400)

    # Verify category exists
    from thinkr.models import Category
    try:
        category = Category.objects.get(id=category_id)
    except ObjectDoesNotExist:
        return JsonResponse({'category_id': 'Category not found'}, status=400)

    # Remove category from thought (idempotent - no error if not assigned)
    thought.categories.remove(category)

    return JsonResponse(serialize_thought(thought))
