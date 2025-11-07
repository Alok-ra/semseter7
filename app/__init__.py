from flask import Flask

def create_app():
    app = Flask(__name__)
    app.secret_key = 'a_random_secret_key'

    with app.app_context():
        from . import routes
        app.register_blueprint(routes.bp)

    return app
