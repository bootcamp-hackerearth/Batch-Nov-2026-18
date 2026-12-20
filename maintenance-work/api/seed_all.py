from api.seed_assets import seed_assets
from api.seed_breakdowns import seed_breakdowns
from api.seed_technicians import seed_technicians
from api.seed_spare_stock import seed_spare_stock


if __name__ == "__main__":
    seed_assets()
    seed_technicians()
    seed_spare_stock()
    seed_breakdowns()
