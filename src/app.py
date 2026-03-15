"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, jsonify
from flask_migrate import Migrate
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, People, Planet, Favorite

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url.replace("postgres://", "postgresql://")
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:////tmp/test.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)


@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code


@app.route("/")
def sitemap():
    return generate_sitemap(app)


@app.route("/users", methods=["GET"])
def get_users():
    users = User.query.all()
    return jsonify([user.serialize() for user in users]), 200


@app.route("/people", methods=["GET"])
def get_people():
    people = People.query.all()
    return jsonify([person.serialize() for person in people]), 200


@app.route("/people/<int:people_id>", methods=["GET"])
def get_single_person(people_id):
    person = People.query.get(people_id)

    if person is None:
        raise APIException("Person not found", status_code=404)

    return jsonify(person.serialize()), 200


@app.route("/planets", methods=["GET"])
def get_planets():
    planets = Planet.query.all()
    return jsonify([planet.serialize() for planet in planets]), 200


@app.route("/planets/<int:planet_id>", methods=["GET"])
def get_single_planet(planet_id):
    planet = Planet.query.get(planet_id)

    if planet is None:
        raise APIException("Planet not found", status_code=404)

    return jsonify(planet.serialize()), 200


@app.route("/users/favorites", methods=["GET"])
def get_user_favorites():
    current_user = User.query.get(1)

    if current_user is None:
        raise APIException("Current user not found", status_code=404)

    favorites = Favorite.query.filter_by(user_id=current_user.id).all()
    return jsonify([favorite.serialize() for favorite in favorites]), 200


@app.route("/favorite/people/<int:people_id>", methods=["POST"])
def add_favorite_person(people_id):
    current_user = User.query.get(1)
    if current_user is None:
        raise APIException("Current user not found", status_code=404)

    person = People.query.get(people_id)
    if person is None:
        raise APIException("Person not found", status_code=404)

    existing_favorite = Favorite.query.filter_by(user_id=current_user.id, people_id=people_id).first()
    if existing_favorite is not None:
        raise APIException("This person is already in favorites", status_code=400)

    new_favorite = Favorite(user_id=current_user.id, people_id=people_id, planet_id=None)
    db.session.add(new_favorite)
    db.session.commit()

    return jsonify({
        "message": "Favorite person added successfully",
        "favorite": new_favorite.serialize()
    }), 201


@app.route("/favorite/planet/<int:planet_id>", methods=["POST"])
def add_favorite_planet(planet_id):
    current_user = User.query.get(1)
    if current_user is None:
        raise APIException("Current user not found", status_code=404)

    planet = Planet.query.get(planet_id)
    if planet is None:
        raise APIException("Planet not found", status_code=404)

    existing_favorite = Favorite.query.filter_by(user_id=current_user.id, planet_id=planet_id).first()
    if existing_favorite is not None:
        raise APIException("This planet is already in favorites", status_code=400)

    new_favorite = Favorite(user_id=current_user.id, people_id=None, planet_id=planet_id)
    db.session.add(new_favorite)
    db.session.commit()

    return jsonify({
        "message": "Favorite planet added successfully",
        "favorite": new_favorite.serialize()
    }), 201


@app.route("/favorite/people/<int:people_id>", methods=["DELETE"])
def delete_favorite_person(people_id):
    current_user = User.query.get(1)
    if current_user is None:
        raise APIException("Current user not found", status_code=404)

    favorite = Favorite.query.filter_by(user_id=current_user.id, people_id=people_id).first()
    if favorite is None:
        raise APIException("Favorite person not found", status_code=404)

    db.session.delete(favorite)
    db.session.commit()

    return jsonify({
        "message": "Favorite person deleted successfully"
    }), 200


@app.route("/favorite/planet/<int:planet_id>", methods=["DELETE"])
def delete_favorite_planet(planet_id):
    current_user = User.query.get(1)
    if current_user is None:
        raise APIException("Current user not found", status_code=404)

    favorite = Favorite.query.filter_by(user_id=current_user.id, planet_id=planet_id).first()
    if favorite is None:
        raise APIException("Favorite planet not found", status_code=404)

    db.session.delete(favorite)
    db.session.commit()

    return jsonify({
        "message": "Favorite planet deleted successfully"
    }), 200


if __name__ == "__main__":
    PORT = int(os.environ.get("PORT", 3000))
    app.run(host="0.0.0.0", port=PORT, debug=False)