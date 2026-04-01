from flask import Blueprint, request
from models.weight import Weight
from models.pet import Pet
from utils.auth_middleware import token_required
from utils.helpers import format_response, validate_required_fields

weights_bp = Blueprint('weights', __name__, url_prefix='/api')


# ─────────────────────────────────────────────
# GET /api/pets/<pet_id>/weights
# ─────────────────────────────────────────────
@weights_bp.route('/pets/<int:pet_id>/weights', methods=['GET'])
@token_required
def get_weights(current_user_id, pet_id):
    """Get all weight entries for a pet."""
    pet = Pet.find_by_id(pet_id)
    if not pet or pet['user_id'] != current_user_id:
        return format_response('error', 'Pet not found', status_code=404)

    weights = Weight.find_by_pet(pet_id)
    return format_response('success', 'Weight history retrieved', weights)


# ─────────────────────────────────────────────
# POST /api/pets/<pet_id>/weights
# ─────────────────────────────────────────────
@weights_bp.route('/pets/<int:pet_id>/weights', methods=['POST'])
@token_required
def add_weight(current_user_id, pet_id):
    """Add a new weight entry for a pet."""
    pet = Pet.find_by_id(pet_id)
    if not pet or pet['user_id'] != current_user_id:
        return format_response('error', 'Pet not found', status_code=404)

    data = request.get_json()

    missing = validate_required_fields(data, ['weight', 'date'])
    if missing:
        return format_response('error', f'Missing fields: {", ".join(missing)}', status_code=400)

    weight = data['weight']
    date = data['date'].strip()

    try:
        weight = float(weight)
    except (ValueError, TypeError):
        return format_response('error', 'Weight must be a valid number', status_code=400)

    entry_id = Weight.create(pet_id, current_user_id, weight, date)
    entry = Weight.find_by_id(entry_id)

    return format_response('success', 'Weight entry added', entry, 201)


# ─────────────────────────────────────────────
# PUT /api/weights/<entry_id>
# ─────────────────────────────────────────────
@weights_bp.route('/weights/<int:entry_id>', methods=['PUT'])
@token_required
def update_weight(current_user_id, entry_id):
    """Update a weight entry."""
    entry = Weight.find_by_id(entry_id)
    if not entry or entry['user_id'] != current_user_id:
        return format_response('error', 'Weight entry not found', status_code=404)

    data = request.get_json()
    weight = data.get('weight', entry['weight'])
    date = data.get('date', entry['date']).strip()

    try:
        weight = float(weight)
    except (ValueError, TypeError):
        return format_response('error', 'Weight must be a valid number', status_code=400)

    Weight.update(entry_id, weight, date)
    updated = Weight.find_by_id(entry_id)

    return format_response('success', 'Weight entry updated', updated)


# ─────────────────────────────────────────────
# DELETE /api/weights/<entry_id>
# ─────────────────────────────────────────────
@weights_bp.route('/weights/<int:entry_id>', methods=['DELETE'])
@token_required
def delete_weight(current_user_id, entry_id):
    """Delete a weight entry."""
    entry = Weight.find_by_id(entry_id)
    if not entry or entry['user_id'] != current_user_id:
        return format_response('error', 'Weight entry not found', status_code=404)

    Weight.delete(entry_id)
    return format_response('success', 'Weight entry deleted')
