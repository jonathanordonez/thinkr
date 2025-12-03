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
    return JsonResponse({'success': False, 'error': 'Method not allowed'}, status=405)


@csrf_exempt
def thoughts_detail(request, thought_id):
    if request.method == 'GET':
        return retrieve_thought(request, thought_id)
    elif request.method == 'PUT':
        return update_thought(request, thought_id)
    elif request.method == 'DELETE':
        return delete_thought(request, thought_id)
    return JsonResponse({'success': False, 'error': 'Method not allowed'}, status=405)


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
            "category": "Optional category",
            "sentiment": "Optional sentiment",
            "clarity_score": 0.8
        }

    Response:
        {"success": true, "data": {...}}
    """
    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'error': 'Method not allowed'
        }, status=405)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON'
        }, status=400)

    # Clean and validate data
    cleaned_data = clean_thought_data(data)
    is_valid, errors = validate_thought_data(cleaned_data, is_update=False)

    if not is_valid:
        return JsonResponse({
            'success': False,
            'error': errors
        }, status=400)

    # Verify user exists
    try:
        user = User.objects.get(id=cleaned_data['user_id'])
    except ObjectDoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'User not found'
        }, status=404)

    # Create thought
    thought = Thought.objects.create(
        user=user,
        title=cleaned_data.get('title'),
        content=cleaned_data['content'],
        category=cleaned_data.get('category'),
        sentiment=cleaned_data.get('sentiment'),
        clarity_score=cleaned_data.get('clarity_score'),
    )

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
        return JsonResponse({
            'success': False,
            'error': 'Method not allowed'
        }, status=405)

    user_id = request.GET.get('user_id')

    if not user_id:
        return JsonResponse({
            'success': False,
            'error': 'user_id query parameter is required'
        }, status=400)

    try:
        user_id = int(user_id)
    except ValueError:
        return JsonResponse({
            'success': False,
            'error': 'user_id must be a number'
        }, status=400)

    # Verify user exists
    try:
        user = User.objects.get(id=user_id)
    except ObjectDoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'User not found'
        }, status=404)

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
        return JsonResponse({
            'success': False,
            'error': 'Method not allowed'
        }, status=405)

    try:
        thought = Thought.objects.get(id=thought_id)
    except ObjectDoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Thought not found'
        }, status=404)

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
        return JsonResponse({
            'success': False,
            'error': 'Method not allowed'
        }, status=405)

    try:
        thought = Thought.objects.get(id=thought_id)
    except ObjectDoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Thought not found'
        }, status=404)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON'
        }, status=400)

    # Clean and validate data
    cleaned_data = clean_thought_data(data)
    is_valid, errors = validate_thought_data(cleaned_data, is_update=True)

    if not is_valid:
        return JsonResponse({
            'success': False,
            'error': errors
        }, status=400)

    # Update fields
    if 'title' in cleaned_data:
        thought.title = cleaned_data['title']
    if 'content' in cleaned_data:
        thought.content = cleaned_data['content']
    if 'category' in cleaned_data:
        thought.category = cleaned_data['category']
    if 'sentiment' in cleaned_data:
        thought.sentiment = cleaned_data['sentiment']
    if 'clarity_score' in cleaned_data:
        thought.clarity_score = cleaned_data['clarity_score']

    thought.save()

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
        return JsonResponse({
            'success': False,
            'error': 'Method not allowed'
        }, status=405)

    try:
        thought = Thought.objects.get(id=thought_id)
    except ObjectDoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Thought not found'
        }, status=404)

    thought.delete()
    from django.http import HttpResponse
    return HttpResponse(status=204)
