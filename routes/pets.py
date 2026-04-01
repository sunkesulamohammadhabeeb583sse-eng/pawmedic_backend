import base64
from flask import Blueprint, request
from models.pet import Pet
from models.vaccination import Vaccination
from models.user import User
from utils.auth_middleware import token_required
from utils.helpers import format_response, validate_required_fields
from utils.vaccination_logic import calculate_vaccination_schedule
from utils.notifier import send_pet_welcome_email

pets_bp = Blueprint('pets', __name__, url_prefix='/api/pets')

# ─────────────────────────────────────────────
# GET /api/pets
# ─────────────────────────────────────────────
@pets_bp.route('', methods=['GET'])
@token_required
def get_pets(current_user_id):
    """Get all pets for the current user."""
    pets = Pet.find_by_user(current_user_id)
    return format_response('success', 'Pets retrieved successfully', pets)


# ─────────────────────────────────────────────
# GET /api/pets/<pet_id>
# ─────────────────────────────────────────────
@pets_bp.route('/<int:pet_id>', methods=['GET'])
@token_required
def get_pet(current_user_id, pet_id):
    """Get a specific pet's details."""
    pet = Pet.find_by_id(pet_id)
    if not pet or pet['user_id'] != current_user_id:
        return format_response('error', 'Pet not found', status_code=404)
    return format_response('success', 'Pet details retrieved', pet)


# ─────────────────────────────────────────────
# POST /api/pets
# ─────────────────────────────────────────────
@pets_bp.route('', methods=['POST'])
@token_required
def create_pet(current_user_id):
    """Create a new pet."""
    data = request.get_json()

    missing = validate_required_fields(data, ['name', 'breed'])
    if missing:
        return format_response('error', f'Missing fields: {", ".join(missing)}', status_code=400)

    name = data['name'].strip()
    breed = data['breed'].strip()
    age = str(data.get('age', '')).strip()
    weight = str(data.get('weight', '')).strip() if data.get('weight') else None
    gender = str(data.get('gender', '')).strip()
    dob = data.get('dob') # Format 'YYYY-MM-DD'
    
    pet_image = data.get('pet_image')
    if pet_image:
        try:
            if ',' in pet_image:
                pet_image = pet_image.split(',')[1]
            pet_image = base64.b64decode(pet_image)
        except Exception:
            pet_image = None

    pet_id = Pet.create(current_user_id, name, breed, age, weight, gender, pet_image, dob)
    
    # NEW: Automatically generate vaccination schedule if DOB is provided
    if dob:
        schedule = calculate_vaccination_schedule(dob)
        for entry in schedule:
            Vaccination.create(
                pet_id=pet_id,
                user_id=current_user_id,
                name=entry['name'],
                date=entry['due_date'],
                status='upcoming',
                clinic_vet='',
                pet_name=name,
                notes=entry['description']
            )
        
        # Send Email Notification
        user = User.find_by_id(current_user_id)
        if user and user.get('email'):
            send_pet_welcome_email(
                user_email=user['email'],
                user_name=user['full_name'],
                pet_name=name,
                breed=breed,
                schedule=schedule
            )

    pet = Pet.find_by_id(pet_id)
    return format_response('success', 'Pet added successfully with vaccination schedule', pet, 201)


# ─────────────────────────────────────────────
# PUT /api/pets/<pet_id>
# ─────────────────────────────────────────────
@pets_bp.route('/<int:pet_id>', methods=['PUT'])
@token_required
def update_pet(current_user_id, pet_id):
    """Update a pet's details."""
    pet = Pet.find_by_id(pet_id)
    if not pet or pet['user_id'] != current_user_id:
        return format_response('error', 'Pet not found', status_code=404)

    data = request.get_json()
    name = data.get('name', pet['name']).strip()
    breed = data.get('breed', pet['breed']).strip()
    age = str(data.get('age', pet['age'])).strip() if data.get('age') else pet['age']
    weight = str(data.get('weight', pet['weight'])).strip() if data.get('weight') else pet['weight']
    gender = str(data.get('gender', pet['gender'])).strip() if data.get('gender') else pet['gender']
    dob = data.get('dob', pet['dob'])

    Pet.update(pet_id, name, breed, age, weight, gender, dob)
    updated_pet = Pet.find_by_id(pet_id)

    return format_response('success', 'Pet updated successfully', updated_pet)


# ─────────────────────────────────────────────
# PATCH /api/pets/<pet_id>/approval
# ─────────────────────────────────────────────
@pets_bp.route('/<int:pet_id>/approval', methods=['PATCH'])
@token_required
def update_pet_approval(current_user_id, pet_id):
    """Update a pet's approval status."""
    pet = Pet.find_by_id(pet_id)
    if not pet or pet['user_id'] != current_user_id:
        return format_response('error', 'Pet not found', status_code=404)

    data = request.get_json()
    status = data.get('approval_status', '').strip()
    valid_statuses = ['Pending', 'Approved', 'Rejected', 'Under Review']

    if status not in valid_statuses:
        return format_response('error', f'Status must be one of: {", ".join(valid_statuses)}', status_code=400)

    Pet.update_approval_status(pet_id, status)
    updated_pet = Pet.find_by_id(pet_id)

    return format_response('success', 'Approval status updated', updated_pet)


# ─────────────────────────────────────────────
# DELETE /api/pets/<pet_id>
# ─────────────────────────────────────────────
@pets_bp.route('/<int:pet_id>', methods=['DELETE'])
@token_required
def delete_pet(current_user_id, pet_id):
    """Delete a specific pet."""
    pet = Pet.find_by_id(pet_id)
    if not pet or pet['user_id'] != current_user_id:
        return format_response('error', 'Pet not found', status_code=404)

    Pet.delete(pet_id)
    return format_response('success', 'Pet deleted successfully')


# ─────────────────────────────────────────────
# DELETE /api/pets  (Delete all)
# ─────────────────────────────────────────────
@pets_bp.route('/all', methods=['DELETE'])
@token_required
def delete_all_pets(current_user_id):
    """Delete all pets for the current user."""
    Pet.delete_all_by_user(current_user_id)
    return format_response('success', 'All pets deleted successfully')
