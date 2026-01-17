from flask import Flask
from ext import db, login_manager
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'
# აი ეს ხაზი აგვარებს RuntimeError-ს:
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')

db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = 'login'

with app.app_context():
    db.create_all()

with app.app_context():
    from routes import *

if __name__ == '__main__':
    app.run(debug=True)