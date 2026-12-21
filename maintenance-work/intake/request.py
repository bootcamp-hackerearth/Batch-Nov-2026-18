from .priority import VALID_PRODUCTION_IMPACTS, VALID_SAFETY_IMPACTS

MAX_SYMPTOM_LENGTH = 500


def validate_breakdown_payload(payload: dict) -> tuple[str, str, str]:
  symptom = str(payload.get("symptom") or "").strip()
  if not symptom or len(symptom) > MAX_SYMPTOM_LENGTH:
    raise ValueError("symptom must be between 1 and 500 characters")
  safety_impact = str(payload.get("safety_impact") or "")
  production_impact = str(payload.get("production_impact") or "")
  if (
      safety_impact not in VALID_SAFETY_IMPACTS
      or production_impact not in VALID_PRODUCTION_IMPACTS
  ):
    raise ValueError("Invalid safety_impact or production_impact value")
  return symptom, safety_impact, production_impact