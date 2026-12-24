"""Entry point.   Run:  flask --app run run --debug     (or: python run.py)"""
from api import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
