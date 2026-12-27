from api import create_app


class DevConfig:
    APP_TITLE = "Dev API"
    GREETING = "Hello from dev"
    DEBUG = True
    SECRET_KEY = "dev-secret"


class TestConfig:
    APP_TITLE = "Test API"
    GREETING = "Hello from tests"
    TESTING = True
    SECRET_KEY = "test-secret"


KEYS = ("APP_TITLE", "GREETING", "DEBUG", "TESTING", "SECRET_KEY")


def snapshot(app):
    """Pick the keys we set so the comparison is easy to read."""
    return {key: app.config[key] for key in KEYS}


dev_app = create_app(DevConfig)
test_app = create_app(TestConfig)

print("dev_app is test_app:", dev_app is test_app)
print("dev_app.config is test_app.config:", dev_app.config is test_app.config)

print("\nbefore mutating anything:")
print("  dev :", snapshot(dev_app))
print("  test:", snapshot(test_app))

# Prove the dicts are independent: change one, the other stays put.
dev_app.config["GREETING"] = "changed on dev only"

print("\nafter mutating dev only:")
print("  dev :", snapshot(dev_app))
print("  test:", snapshot(test_app))

# Each Flask object serves its own config through its own route.
print("\neach app's own GET / (test_client):")
print("  dev :", dev_app.test_client().get("/").get_json())
print("  test:", test_app.test_client().get("/").get_json())

# dev_app is test_app: False
# dev_app.config is test_app.config: False
#
# before mutating anything:
#   dev : {'APP_TITLE': 'Dev API', 'GREETING': 'Hello from dev', 'DEBUG': True, 'TESTING': False, 'SECRET_KEY': 'dev-secret'}
#   test: {'APP_TITLE': 'Test API', 'GREETING': 'Hello from tests', 'DEBUG': False, 'TESTING': True, 'SECRET_KEY': 'test-secret'}
#
# after mutating dev only:
#   dev : {'APP_TITLE': 'Dev API', 'GREETING': 'changed on dev only', 'DEBUG': True, 'TESTING': False, 'SECRET_KEY': 'dev-secret'}
#   test: {'APP_TITLE': 'Test API', 'GREETING': 'Hello from tests', 'DEBUG': False, 'TESTING': True, 'SECRET_KEY': 'test-secret'}
#
# each app's own GET / (test_client):
#   dev : {'app': 'Dev API', 'day': 17, 'debug': True, 'message': 'changed on dev only'}
#   test: {'app': 'Test API', 'day': 17, 'debug': False, 'message': 'Hello from tests'}
