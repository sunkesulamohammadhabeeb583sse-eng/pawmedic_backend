import datetime
from flask import Blueprint, request
from models.record import DailyCareRecord, ActivityRecord
from utils.auth_middleware import token_required
from utils.helpers import format_response, validate_required_fields

records_bp = Blueprint('records', __name__, url_prefix='/api/records')


# ─────────────────────────────────────────────
# GET /api/records
# (Returns ALL records: daily care + activity + scan reports)
# ─────────────────────────────────────────────
@records_bp.route('', methods=['GET'])
@token_required
def get_all_records(current_user_id):
    """Get all records (daily care + activity) for the current user."""
    daily_care = DailyCareRecord.find_by_user(current_user_id)
    activities = ActivityRecord.find_by_user(current_user_id)

    # Normalize into a common format matching the frontend PetRecord model
    records = []

    for dc in daily_care:
        records.append({
            'id': dc['id'],
            'type': 'daily_care',
            'name': 'Daily Log',
            'date': dc['record_date'],
            'feeding_time': dc['feeding_time'],
            'water_given': dc['water_given'],
            'cleaning_done': dc['cleaning_done'],
            'medicine_given': dc['medicine_given'],
            'activity_level': '',
            'walking_time': '',
            'resting_time': '',
            'behaviour_status': '',
            'notes': '',
            'scan_title': '',
            'confidence': '',
            'severity': 0,
            'symptoms': '',
            'created_at': dc['created_at']
        })

    for act in activities:
        records.append({
            'id': act['id'],
            'type': 'activity',
            'name': 'Activity & Behaviour',
            'date': act['record_date'],
            'feeding_time': '',
            'water_given': False,
            'cleaning_done': False,
            'medicine_given': False,
            'activity_level': act['activity_level'],
            'walking_time': act['walking_time'],
            'resting_time': act['resting_time'],
            'behaviour_status': act['behaviour_status'],
            'notes': act['notes'],
            'scan_title': '',
            'confidence': '',
            'severity': 0,
            'symptoms': '',
            'created_at': act['created_at']
        })

    # Sort by created_at descending
    records.sort(key=lambda x: x.get('created_at', ''), reverse=True)

    return format_response('success', 'Records retrieved', records)


# ─────────────────────────────────────────────
# POST /api/records/daily-care
# ─────────────────────────────────────────────
@records_bp.route('/daily-care', methods=['POST'])
@token_required
def create_daily_care(current_user_id):
    """Create a new daily care record."""
    data = request.get_json()

    feeding_time = data.get('feeding_time', '08:00 AM')
    water_given = data.get('water_given', False)
    cleaning_done = data.get('cleaning_done', False)
    medicine_given = data.get('medicine_given', False)
    pet_id = data.get('pet_id')
    record_date = data.get('record_date', datetime.date.today().isoformat())

    record_id = DailyCareRecord.create(
        current_user_id, pet_id, feeding_time,
        water_given, cleaning_done, medicine_given, record_date
    )
    record = DailyCareRecord.find_by_id(record_id)

    return format_response('success', 'Daily care record saved', record, 201)


# ─────────────────────────────────────────────
# POST /api/records/activity
# ─────────────────────────────────────────────
@records_bp.route('/activity', methods=['POST'])
@token_required
def create_activity(current_user_id):
    """Create a new activity & behaviour record."""
    data = request.get_json()

    activity_level = data.get('activity_level', 'Medium')
    walking_time = data.get('walking_time', '')
    resting_time = data.get('resting_time', '')
    behaviour_status = data.get('behaviour_status', 'Normal')
    notes = data.get('notes', '')
    pet_id = data.get('pet_id')
    record_date = data.get('record_date', datetime.date.today().isoformat())

    record_id = ActivityRecord.create(
        current_user_id, pet_id, activity_level,
        walking_time, resting_time, behaviour_status, notes, record_date
    )
    record = ActivityRecord.find_by_id(record_id)

    return format_response('success', 'Activity record saved', record, 201)


# ─────────────────────────────────────────────
# DELETE /api/records/<type>/<record_id>
# ─────────────────────────────────────────────
@records_bp.route('/<record_type>/<int:record_id>', methods=['DELETE'])
@token_required
def delete_record(current_user_id, record_type, record_id):
    """Delete a specific record by type and ID."""
    if record_type == 'daily-care':
        record = DailyCareRecord.find_by_id(record_id)
        if not record or record['user_id'] != current_user_id:
            return format_response('error', 'Record not found', status_code=404)
        DailyCareRecord.delete(record_id)
    elif record_type == 'activity':
        record = ActivityRecord.find_by_id(record_id)
        if not record or record['user_id'] != current_user_id:
            return format_response('error', 'Record not found', status_code=404)
        ActivityRecord.delete(record_id)
    else:
        return format_response('error', 'Invalid record type', status_code=400)

    return format_response('success', 'Record deleted')
