from flask import Flask
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_cors import CORS
from flask_caching import Cache
from flasgger import Swagger

app = Flask(__name__)

CORS(
    app,
    resources={
        r"/similar_apps_from_id": {"origins": ["https://woctezuma.github.io", "http://localhost:5000"]}
    },
)

limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=["300 per hour", "30 per minute"]
)

cache = Cache(app, config={"CACHE_TYPE": "SimpleCache", "CACHE_DEFAULT_TIMEOUT": 300})

swagger = Swagger(app, template={
    "swagger": "2.0",
    "info": {
        "title": "Heroku Flask API",
        "description": "API to find similar Steam games based on banner images using CLIP",
        "version": "1.0.0"
    },
    "host": "damp-brushlands-51855.herokuapp.com",
    "schemes": ["https"]
})

from app import routes
