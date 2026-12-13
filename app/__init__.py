import os

from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from sqlalchemy.orm import DeclarativeBase

from .config import config


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)
migrate = Migrate()


def create_app(config_name=None):
    app = Flask(__name__)

    config_name = config_name or os.getenv(
        'FLASK_CONFIG', 'development'
    )

    app.config.from_object(config[config_name])

    db.init_app(app)
    migrate.init_app(app, db)

    from .views import register_routes
    register_routes(app)

    from .users import user_bp
    from .products import product_bp
    from .posts import post_bp
    from .posts.models import Post

    app.register_blueprint(user_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(post_bp)

    @app.errorhandler(404)
    def not_found(error):
        return render_template('404.html'), 404

    return app