from datetime import timedelta


class RepeatFailureChecker:

    def __init__(self, repair_records):
        self.repair_records = repair_records

    def __enter__(self):
        return self

    def check_repeat(self, asset_id, cause_code, current_date):

        for record in self.repair_records:
            if (
                record.asset_id == asset_id
                and record.cause_code == cause_code
                and timedelta(0) <= current_date - record.created_at <= timedelta(days=30)
            ):
                return True

        return False

    def __exit__(self, exc_type, exc_value, traceback):
        return False