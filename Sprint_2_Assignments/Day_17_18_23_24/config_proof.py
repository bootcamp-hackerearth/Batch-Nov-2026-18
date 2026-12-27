import os

from api import create_app

CONFIGS = [
    "config.DevelopmentConfig",
    "config.TestConfig",
    "config.ProductionConfig",
]

for config_object in CONFIGS:
    app = create_app(config_object)
    print(
        f"{config_object:30} "
        f"DEBUG={app.config['DEBUG']!s:5} "
        f"TESTING={app.config['TESTING']!s:5} "
        f"DATABASE_URL={app.config.get('DATABASE_URL')}"
    )

# Proves .env was actually read (SECRET_KEY is not printed).
print("SECRET_KEY loaded from .env:", bool(os.environ.get("SECRET_KEY")))

# ---------------------------------------------------------------------------
# Proof (pasted from actually running `python config_proof.py`):
#
# config.DevelopmentConfig       DEBUG=True  TESTING=False DATABASE_URL=None
# config.TestConfig              DEBUG=False TESTING=True  DATABASE_URL=sqlite:///:memory:
# config.ProductionConfig        DEBUG=False TESTING=False DATABASE_URL=postgresql://day17_app:devpass@localhost:5432/day17_dev
# SECRET_KEY loaded from .env: True
#
# Fail-fast proof (temporarily renamed .env, then ran the Production config):
#
# $ python -c "from api import create_app; create_app('config.ProductionConfig')"
# ...
#   File "...\Day_17\config.py", line 59, in ProductionConfig
#     DATABASE_URL = os.environ["DATABASE_URL"]
# KeyError: 'DATABASE_URL'
# exit code: 1
#
# No fallback value: loading ProductionConfig without DATABASE_URL dies
# immediately instead of booting against the wrong database.
# ---------------------------------------------------------------------------
