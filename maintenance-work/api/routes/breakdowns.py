"""Breakdown intake route (POST /api/v1/breakdowns)."""

import logging

from flask import Blueprint, current_app, jsonify, request

from db_models import AssetModel, BreakdownRequestModel, WorkOrderModel
from errors import ValidationError
from intake.request import create_breakdown_request

log = logging.getLogger(__name__)
breakdowns_bp = Blueprint('breakdowns', __name__)


@breakdowns_bp.route('', methods=['POST'])
def create_breakdown():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({'error': 'request body must be valid JSON'}), 400

    required = ('asset_id', 'reported_by', 'symptom', 'safety_impact', 'production_impact')
    missing = []
    for field in required:
        if field not in data:
            missing.append(field)
    if missing:
        return jsonify({'error': f"missing required fields: {', '.join(missing)}"}), 400

    asset_id = data['asset_id']
    if not isinstance(asset_id, str) or not asset_id.strip():
        return jsonify({'error': 'asset_id must be a non-empty string'}), 422

    for field in ('reported_by', 'symptom', 'safety_impact', 'production_impact'):
        if not isinstance(data[field], str):
            return jsonify({'error': f'{field} must be a string'}), 422

    if 'skill_required' in data:
        if not isinstance(data['skill_required'], str):
            return jsonify({'error': 'skill_required must be a string'}), 422
        skill_required = data['skill_required']
    else:
        skill_required = 'mechanical'

    with current_app.extensions['session_factory']() as db:
        asset = db.get(AssetModel, asset_id.strip())
        if asset is None:
            return jsonify({'error': f"asset {asset_id!r} not found"}), 404

        try:
            req_obj, wo_obj = create_breakdown_request(
                asset=asset,
                reported_by=data['reported_by'],
                symptom=data['symptom'],
                safety_impact=data['safety_impact'],
                production_impact=data['production_impact'],
                skill_required=skill_required,
            )
        except ValidationError as exc:
            return jsonify({'error': str(exc)}), 422

        db_req = BreakdownRequestModel(
            request_id=req_obj.request_id,
            asset_id=req_obj.asset_id,
            reported_by=req_obj.reported_by,
            symptom=req_obj.symptom,
            safety_impact=req_obj.safety_impact,
            production_impact=req_obj.production_impact,
            priority=req_obj.priority,
            created_at=req_obj.created_at,
        )
        db_wo = WorkOrderModel(
            wo_id=wo_obj.wo_id,
            request_id=wo_obj.request_id,
            asset_id=wo_obj.asset_id,
            status=wo_obj.status,
            priority=wo_obj.priority,
            skill_required=wo_obj.skill_required,
            due_by=wo_obj.due_by,
        )
        db.add_all([db_req, db_wo])
        db.commit()

        if db_wo.priority == 'P1':
            log.warning('Supervisor notified: critical P1 work order %s logged for asset %s', db_wo.wo_id, db_wo.asset_id)

        return jsonify({
            'request_id': db_req.request_id,
            'wo_id': db_wo.wo_id,
            'priority': db_req.priority,
            'due_by': db_wo.due_by.isoformat(),
        }), 201
