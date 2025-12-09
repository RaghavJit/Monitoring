from flask import Blueprint, render_template, request, redirect, url_for
from db import get_all_sites, add_site, delete_site_from_db

routes = Blueprint("routes", __name__)

@routes.route("/", methods=["GET", "POST"])
def index():
    alert = None  # initialize alert
    if request.method == "POST":
        url = request.form.get("site", "").strip()
        if url:
            try:
                add_site(url)
                return redirect(url_for("routes.index"))  # only redirect on success
            except ValueError as e:
                alert = str(e)  # store error for template

    sites = get_all_sites()
    return render_template("index.html", sites=sites, alert=alert)

@routes.route("/delete/<path:url>", methods=["POST"])
def delete_site(url):
    delete_site_from_db(url)
    return redirect(url_for("routes.index"))
