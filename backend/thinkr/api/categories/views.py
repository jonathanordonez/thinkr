"""
CRUD API views for Category endpoints.
"""
import json
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.exceptions import ObjectDoesNotExist
from django.db import IntegrityError

from thinkr.models import Category
from .serializers import serialize_category, serialize_categories
from .validators import validate_category_payload


@csrf_exempt
def categories_collection(request):
    """
    Collection endpoint for categories.
    GET  /api/categories/  -> list_categories()
    POST /api/categories/  -> create_category()
    """
    if request.method == 'GET':
        return list_categories(request)
    elif request.method == 'POST':
        return create_category(request)
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def categories_detail(request, category_id):
    """
    Detail endpoint for a single category.
    GET    /api/categories/<id>/  -> retrieve_category()
    PUT    /api/categories/<id>/  -> update_category()
    DELETE /api/categories/<id>/  -> delete_category()
    """
    if request.method == 'GET':
        return retrieve_category(request, category_id)
    elif request.method == 'PUT':
        return update_category(request, category_id)
    elif request.method == 'DELETE':
        return delete_category(request, category_id)
    return JsonResponse({'error': 'Method not allowed'}, status=405)


def list_categories(request):
    """
    List all categories (ordered alphabetically by name).
    GET /api/categories/
    """
    categories = Category.objects.all()
    return JsonResponse(serialize_categories(categories), safe=False)


def create_category(request):
    """
    Create a new category.
    POST /api/categories/
    """
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    # Validate payload
    valid, result = validate_category_payload(data)
    if not valid:
        return JsonResponse(result, status=400)

    cleaned_data = result

    # Create category
    try:
        category = Category.objects.create(
            name=cleaned_data['name'],
            description=cleaned_data.get('description')
        )
    except IntegrityError:
        return JsonResponse({'name': 'Category with this name already exists'}, status=400)

    return JsonResponse(serialize_category(category), status=201)


def retrieve_category(request, category_id):
    """
    Retrieve a single category by ID.
    GET /api/categories/<id>/
    """
    try:
        category = Category.objects.get(id=category_id)
    except ObjectDoesNotExist:
        return JsonResponse({'error': 'Category not found'}, status=404)

    return JsonResponse(serialize_category(category))


def update_category(request, category_id):
    """
    Update an existing category.
    PUT /api/categories/<id>/
    """
    try:
        category = Category.objects.get(id=category_id)
    except ObjectDoesNotExist:
        return JsonResponse({'error': 'Category not found'}, status=404)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    # Validate payload
    valid, result = validate_category_payload(data)
    if not valid:
        return JsonResponse(result, status=400)

    cleaned_data = result

    # Update fields
    category.name = cleaned_data['name']
    if 'description' in cleaned_data:
        category.description = cleaned_data['description']

    try:
        category.save()
    except IntegrityError:
        return JsonResponse({'name': 'Category with this name already exists'}, status=400)

    return JsonResponse(serialize_category(category))


def delete_category(request, category_id):
    """
    Delete a category.
    DELETE /api/categories/<id>/
    """
    try:
        category = Category.objects.get(id=category_id)
    except ObjectDoesNotExist:
        return JsonResponse({'error': 'Category not found'}, status=404)

    category.delete()
    return HttpResponse(status=204)
