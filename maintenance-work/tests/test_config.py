from config import BaseConfig, DevelopmentConfig, TestingConfig


def test_config_defaults():
  assert BaseConfig.P1_RESPONSE_MIN == 30
  assert BaseConfig.REPEAT_WINDOW_DAYS == 30
  assert TestingConfig.TESTING is True
  assert "mfg_cp06_test_db" in TestingConfig.SQLALCHEMY_DATABASE_URI
  assert "mfg_cp06_db" in DevelopmentConfig.SQLALCHEMY_DATABASE_URI