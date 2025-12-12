from flask import Blueprint, render_template, request, redirect, url_for
from db import get_all_sites, add_site, delete_site_from_db

routes = Blueprint("routes", __name__)

@routes.route("/", methods=["GET", "POST"])
def index():
    sites = get_all_sites()
    return render_template("index.html", sites=sites)
