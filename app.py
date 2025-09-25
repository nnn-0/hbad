import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET") or "82f8cadf096bbc83e426b61fdec399069709862a1c42aef9c8cadda274890774"
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)  # needed for url_for to generate with https

# Configure the PostgreSQL database
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}

# Initialize the app with the extension
db.init_app(app)

with app.app_context():
    # Import models to ensure tables are created
    import models
    db.create_all()
    
    # Create default admin user if not exists
    from models import User
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        from werkzeug.security import generate_password_hash
        admin_user = User()
        admin_user.username = 'admin'
        admin_user.email = 'admin@college.edu'
        admin_user.password_hash = generate_password_hash('admin123')
        admin_user.role = 'admin'
        db.session.add(admin_user)
        db.session.commit()
        logging.info("Default admin user created")

# Import routes
from routes import *

# Start email scheduler
try:
    import scheduler
    logging.info("Email scheduler imported and started")
except Exception as e:
    logging.error(f"Failed to start email scheduler: {e}")
