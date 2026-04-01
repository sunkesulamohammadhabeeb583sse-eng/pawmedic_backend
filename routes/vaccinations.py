from flask import Blueprint, request
from models.vaccination import Vaccination
from models.pet import Pet
from utils.auth_middleware import token_required
from utils.helpers import format_response, validate_required_fields

vaccinations_bp = Blueprint('vaccinations', __name__, url_prefix='/api')


# ─────────────────────────────────────────────
# GET /api/pets/<pet_id>/vaccinations
# ─────────────────────────────────────────────
@vaccinations_bp.route('/pets/<int:pet_id>/vaccinations', methods=['GET'])
@token_required
def get_vaccinations(current_user_id, pet_id):
    """Get all vaccination entries for a pet."""
    pet = Pet.find_by_id(pet_id)
    if not pet or pet['user_id'] != current_user_id:
        return format_response('error', 'Pet not found', status_code=404)

    vaccinations = Vaccination.find_by_pet(pet_id)

    # Optional: filter by status query param
    status_filter = request.args.get('status')
    if status_filter:
        vaccinations = [v for v in vaccinations if v['status'] == status_filter.lower()]

    return format_response('success', 'Vaccinations retrieved', vaccinations)


# ─────────────────────────────────────────────
# GET /api/notifications
# ─────────────────────────────────────────────
@vaccinations_bp.route('/notifications', methods=['GET'])
@token_required
def get_notifications(current_user_id):
    """Get all notification alerts for the current user."""
    alerts = Vaccination.find_alerts(current_user_id)
    return format_response('success', 'Notifications retrieved', alerts)


# ─────────────────────────────────────────────
# POST /api/pets/<pet_id>/vaccinations
# ─────────────────────────────────────────────
@vaccinations_bp.route('/pets/<int:pet_id>/vaccinations', methods=['POST'])
@token_required
def add_vaccination(current_user_id, pet_id):
    """Add a new vaccination entry for a pet."""
    pet = Pet.find_by_id(pet_id)
    if not pet or pet['user_id'] != current_user_id:
        return format_response('error', 'Pet not found', status_code=404)

    data = request.get_json()

    # Allow both 'name' (backend style) and 'vaccine_name' (frontend style)
    name = data.get('name') or data.get('vaccine_name')
    date = data.get('date') or data.get('date_administered')

    if not name or not date:
        missing = []
        if not name: missing.append('name')
        if not date: missing.append('date')
        return format_response('error', f'Missing fields: {", ".join(missing)}', status_code=400)

    status = data.get('status', 'completed').lower()
    clinic_vet = data.get('clinic_vet', '').strip()
    pet_name = data.get('pet_name', pet['name']).strip()
    overdue_days = data.get('overdue_days', 0)
    
    veterinarian = data.get('veterinarian', '').strip()
    clinic = data.get('clinic', '').strip()
    batch_number = data.get('batch_number', '').strip()
    notes = data.get('notes', '').strip()
    next_due_date = data.get('next_due_date', '').strip()

    if status not in ['upcoming', 'completed']:
        status = 'completed'

    entry_id = Vaccination.create(
        pet_id, current_user_id, name, date, status, clinic_vet, pet_name, overdue_days,
        veterinarian, clinic, batch_number, notes, next_due_date
    )
    entry = Vaccination.find_by_id(entry_id)

    return format_response('success', 'Vaccination added', entry, 201)


# ─────────────────────────────────────────────
# PUT /api/vaccinations/<entry_id>
# ─────────────────────────────────────────────
@vaccinations_bp.route('/vaccinations/<int:entry_id>', methods=['PUT'])
@token_required
def update_vaccination(current_user_id, entry_id):
    """Update a vaccination entry."""
    entry = Vaccination.find_by_id(entry_id)
    if not entry or entry['user_id'] != current_user_id:
        return format_response('error', 'Vaccination entry not found', status_code=404)

    data = request.get_json()
    
    name = data.get('name') or data.get('vaccine_name') or entry['name']
    date = data.get('date') or data.get('date_administered') or entry['date']
    status = data.get('status', entry['status']).lower()
    clinic_vet = data.get('clinic_vet', entry['clinic_vet'])
    pet_name = data.get('pet_name', entry['pet_name'])
    overdue_days = data.get('overdue_days', entry['overdue_days'])
    
    veterinarian = data.get('veterinarian', entry.get('veterinarian', ''))
    clinic = data.get('clinic', entry.get('clinic', ''))
    batch_number = data.get('batch_number', entry.get('batch_number', ''))
    notes = data.get('notes', entry.get('notes', ''))
    next_due_date = data.get('next_due_date', entry.get('next_due_date', ''))

    if status not in ['upcoming', 'completed']:
        status = entry['status']

    Vaccination.update(
        entry_id, name, date, status, clinic_vet, pet_name, overdue_days,
        veterinarian, clinic, batch_number, notes, next_due_date
    )
    updated = Vaccination.find_by_id(entry_id)

    return format_response('success', 'Vaccination updated', updated)


# ─────────────────────────────────────────────
# DELETE /api/vaccinations/<entry_id>
# ─────────────────────────────────────────────
@vaccinations_bp.route('/vaccinations/<int:entry_id>', methods=['DELETE'])
@token_required
def delete_vaccination(current_user_id, entry_id):
    """Delete a vaccination entry."""
    entry = Vaccination.find_by_id(entry_id)
    if not entry or entry['user_id'] != current_user_id:
        return format_response('error', 'Vaccination entry not found', status_code=404)

    Vaccination.delete(entry_id)
    return format_response('success', 'Vaccination deleted')
