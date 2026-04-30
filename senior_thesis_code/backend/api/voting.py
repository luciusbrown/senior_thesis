
from flask import Blueprint, request, jsonify
from datetime import datetime
import uuid
import random
from data import DISTRICTS

bp = Blueprint('voting', __name__, url_prefix='/api')

# In-memory vote storage (use database in production)
votes = []

# Matchup cache
ACTIVE_MATCHUPS = {}

@bp.route('/matchups', methods=['GET'])
def get_matchups():
    count = request.args.get('count', 5, type=int)
    
    district_list = list(DISTRICTS.values())
    safe_matchups = []
    
    if len(district_list) >= 2:
        for _ in range(count):
            a, b = random.sample(district_list, 2)
            matchup_id = str(uuid.uuid4())
            
            ACTIVE_MATCHUPS[matchup_id] = {
                'id': matchup_id,
                'district_a': a,
                'district_b': b
            }
            
            safe_matchups.append({
                'id': matchup_id,
                'district_a': {k: v for k, v in a.items() if k != 'fairness_score'},
                'district_b': {k: v for k, v in b.items() if k != 'fairness_score'}
            })
            
            # Prevent massive memory leaks in mock production
            if len(ACTIVE_MATCHUPS) > 1000:
                ACTIVE_MATCHUPS.clear()
    
    return jsonify({
        'matchups': safe_matchups,
    })


@bp.route('/vote', methods=['POST'])
def submit_vote():
    data = request.get_json()
    
    if not data or 'matchup_id' not in data or 'district_id' not in data or 'user_vote' not in data:
        return jsonify({'error': 'Missing required fields'}), 400
    
    valid_votes = ['more_gerrymandered_absolute', 'more_gerrymandered_relative']
    if data['user_vote'] not in valid_votes:
        return jsonify({'error': f'Invalid vote. Must be one of: {valid_votes}'}), 400
    
    # Check if the user vote matches the objective metrics
    is_correct = None
    if data['user_vote'] in valid_votes:
        matchup = ACTIVE_MATCHUPS.get(data['matchup_id'])
        if matchup:
            dist_clicked = None
            dist_other = None
            if matchup['district_a']['id'] == data['district_id']:
                dist_clicked = matchup['district_a']
                dist_other = matchup['district_b']
            elif matchup['district_b']['id'] == data['district_id']:
                dist_clicked = matchup['district_b']
                dist_other = matchup['district_a']

            if dist_clicked and dist_other:
                is_more_gerry = dist_clicked['fairness_score'] < dist_other['fairness_score']
                is_absolutely_gerry = dist_clicked['fairness_score'] < 0.5
                
                if data['user_vote'] == 'more_gerrymandered_absolute':
                    is_correct = is_more_gerry and is_absolutely_gerry
                elif data['user_vote'] == 'more_gerrymandered_relative':
                    is_correct = is_more_gerry and not is_absolutely_gerry

    # Store vote
    vote_record = {
        'id': str(uuid.uuid4()),
        'matchup_id': data['matchup_id'],
        'district_id': data['district_id'],
        'user_vote': data['user_vote'],
        'is_correct': is_correct,
        'timestamp': datetime.utcnow().isoformat(),
    }
    votes.append(vote_record)
    
    return jsonify({
        'status': 'success',
        'vote_id': vote_record['id'],
        'is_correct': is_correct,
        'message': f'Vote recorded!',
    })


@bp.route('/votes', methods=['GET'])
def get_votes():
    vote_counts = {'more_gerrymandered_absolute': 0, 'more_gerrymandered_relative': 0}
    for vote in votes:
        vote_counts[vote['user_vote']] += 1
    
    return jsonify({
        'total': len(votes),
        'votes_by_type': vote_counts,
    })
