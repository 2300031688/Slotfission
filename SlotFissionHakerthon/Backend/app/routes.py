from flask import Blueprint, jsonify
from app.utils import initialDatabaseContent

main = Blueprint('main', __name__)

@main.route('/')
def index():
    result = initialize_database()
    print(result)
    return "Home Page"

@main.route('/server_status')
def server_status():
    return { "status": True }
