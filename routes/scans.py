import os
import base64
import requests
from flask import Blueprint, request
from models.scan import Scan
from models.record import DailyCareRecord, ActivityRecord
from utils.auth_middleware import token_required
from utils.helpers import format_response, validate_required_fields

scans_bp = Blueprint('scans', __name__, url_prefix='/api/scans')


@scans_bp.route('/predict', methods=['POST'])
@token_required
def predict_disease(current_user_id):
    """Bridge to the local PetDiseaseApi (FastAPI) for YOLO prediction."""
    print(f"Prediction request received from user {current_user_id}")
    
    if 'image' not in request.files:
        return format_response('error', 'No image uploaded', status_code=400)
    
    file = request.files['image']
    
    try:
        # Local PetDiseaseApi (FastAPI) typically runs on port 10000
        PREDICTION_URL = os.environ.get('PET_DISEASE_API_URL', 'http://localhost:10000/predict')
        
        # Read file content and reset pointer (or just read once)
        image_data = file.read()
        
        # Prepare the file for forwarding
        files = {'file': (file.filename, image_data, file.content_type)}
        
        # Forward the request to the specialized FastAPI server
        # We use a longer timeout as ML models can take a few seconds
        print(f"Forwarding to PetDiseaseApi: {PREDICTION_URL}")
        response = requests.post(PREDICTION_URL, files=files, timeout=60)
        
        if response.status_code == 200:
            print(f"Prediction success for user {current_user_id}")
            return response.json()
        else:
            print(f"Prediction service error: {response.status_code} - {response.text}")
            try:
                error_detail = response.json().get('detail', f'Prediction service error ({response.status_code})')
            except:
                error_detail = f'Prediction service error ({response.status_code})'
            return format_response('error', error_detail, status_code=response.status_code)
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to PetDiseaseApi. Is it running on port 10000?")
        return format_response('error', 'Prediction service is offline', status_code=503)
    except Exception as e:
        print(f"❌ Prediction error: {str(e)}")
        return format_response('error', f'Bridge error: {str(e)}', status_code=500)


# ─────────────────────────────────────────────
# GET /api/scans
# ─────────────────────────────────────────────
@scans_bp.route('', methods=['GET'])
@token_required
def get_scans(current_user_id):
    """Get all scan reports for the current user."""
    scans = Scan.find_by_user(current_user_id)
    return format_response('success', 'Scan reports retrieved', scans)


# ─────────────────────────────────────────────
# GET /api/scans/<scan_id>
# ─────────────────────────────────────────────
@scans_bp.route('/<int:scan_id>', methods=['GET'])
@token_required
def get_scan(current_user_id, scan_id):
    """Get a specific scan report."""
    scan = Scan.find_by_id(scan_id)
    if not scan or scan['user_id'] != current_user_id:
        return format_response('error', 'Scan report not found', status_code=404)

    return format_response('success', 'Scan report retrieved', scan)


# ─────────────────────────────────────────────
# POST /api/scans
# ─────────────────────────────────────────────
@scans_bp.route('', methods=['POST'])
@token_required
def create_scan(current_user_id):
    """Save a new scan report with image stored in DB."""
    image_data = None
    
    # CASE 1: Multipart file upload (Recommended)
    if 'image' in request.files:
        data = request.form
        file = request.files['image']
        if file:
            image_data = file.read() # Read raw binary bytes
            
    # CASE 2: Base64 string in JSON
    else:
        data = request.get_json() or {}
        b64_string = data.get('scan_image')
        if b64_string:
            try:
                # Handle data:image/jpeg;base64,... prefix if present
                if ',' in b64_string:
                    b64_string = b64_string.split(',')[1]
                image_data = base64.b64decode(b64_string)
            except Exception:
                image_data = None

    missing = validate_required_fields(data, ['scan_title'])
    if missing:
        return format_response('error', f'Missing fields: {", ".join(missing)}', status_code=400)

    scan_title = data['scan_title'].strip()
    confidence = data.get('confidence', '')
    severity = int(data.get('severity', 0))
    symptoms = data.get('symptoms', '')
    description = data.get('description', '')
    treatment = data.get('treatment', '')
    prevention = data.get('prevention', '')
    pet_id = data.get('pet_id')
    if pet_id == 'null' or pet_id == '': pet_id = None

    analysis_json = data.get('analysis_json')

    scan_id = Scan.create(
        current_user_id, pet_id, scan_title,
        confidence, severity, symptoms, image_data,
        description, treatment, prevention, analysis_json
    )
    scan = Scan.find_by_id(scan_id)

    return format_response('success', 'Scan report saved', scan, 201)


# ─────────────────────────────────────────────
# DELETE /api/scans/<scan_id>
# ─────────────────────────────────────────────
@scans_bp.route('/<int:scan_id>', methods=['DELETE'])
@token_required
def delete_scan(current_user_id, scan_id):
    """Delete a scan report."""
    scan = Scan.find_by_id(scan_id)
    if not scan or scan['user_id'] != current_user_id:
        return format_response('error', 'Scan report not found', status_code=404)

    Scan.delete(scan_id)
    return format_response('success', 'Scan report deleted')


# ─────────────────────────────────────────────
# GET /api/scans/reports
# (Combined reports: scans + daily care + activity)
# ─────────────────────────────────────────────
@scans_bp.route('/reports', methods=['GET'])
@token_required
def get_all_reports(current_user_id):
    """Get all reports (scans + daily care + activity) for the reports screen."""
    scans = Scan.find_by_user(current_user_id)
    daily_care = DailyCareRecord.find_by_user(current_user_id)
    activities = ActivityRecord.find_by_user(current_user_id)

    reports = []

    for scan in scans:
        reports.append({
            'id': scan['id'],
            'type': 'scan',
            'name': f"{scan['scan_title']} Scan",
            'date': scan['scan_date'],
            'scan_title': scan['scan_title'],
            'confidence': scan['confidence'],
            'severity': scan['severity'],
            'symptoms': scan['symptoms'],
            'description': scan['description'],
            'treatment': scan['treatment'],
            'prevention': scan['prevention'],
            'analysis_json': scan['analysis_json'],
            'feeding_time': '',
            'water_given': False,
            'cleaning_done': False,
            'medicine_given': False,
            'activity_level': '',
            'walking_time': '',
            'resting_time': '',
            'behaviour_status': '',
            'notes': '',
            'created_at': scan['created_at']
        })

    for dc in daily_care:
        reports.append({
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
        reports.append({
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

    reports.sort(key=lambda x: x.get('created_at', ''), reverse=True)

    return format_response('success', 'All reports retrieved', reports)
