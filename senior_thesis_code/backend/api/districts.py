
from flask import Blueprint, jsonify, request
from data import DISTRICTS

bp = Blueprint('districts', __name__, url_prefix='/api')

@bp.route('/health', methods=['GET'])
def health():
    from datetime import datetime
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
    })


@bp.route('/district/<district_id>', methods=['GET'])
def get_district(district_id):
    if district_id not in DISTRICTS:
        return jsonify({'error': 'District not found'}), 404

    return jsonify(DISTRICTS[district_id])


@bp.route('/districts', methods=['GET'])
def list_districts():
    districts = list(DISTRICTS.values())
    
    # Filter by state if provided
    state = request.args.get('state')
    if state:
        districts = [d for d in districts if d['state'] == state]
    
    # Filter by fairness score range
    fair_min = request.args.get('fairness_min', type=float)
    fair_max = request.args.get('fairness_max', type=float)
    
    if fair_min is not None:
        districts = [d for d in districts if d['fairness_score'] >= fair_min]
    if fair_max is not None:
        districts = [d for d in districts if d['fairness_score'] <= fair_max]
    
    return jsonify({
        'count': len(districts),
        'districts': districts,
    })
