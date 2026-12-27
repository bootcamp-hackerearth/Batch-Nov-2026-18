"""Flask extensions, created once and bound to the app in the factory.

Kept in their own module so models (api/models/author.py) can import ``db``
without importing the application factory - that would be a circular import
(api/__init__.py -> api.models.author -> api/__init__.py).
"""

from flask_sqlalchemy import SQLAlchemy

# No app is passed here: one SQLAlchemy instance is created per process and
# attached to each app later with db.init_app(app) inside create_app().
db = SQLAlchemy()
