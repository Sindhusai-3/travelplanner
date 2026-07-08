"""Destination routes — browse and search destinations."""
from flask import Blueprint, request, jsonify
from backend.models.models import db, Destination

destination_bp = Blueprint("destinations", __name__)


@destination_bp.route("/", methods=["GET"])
def get_destinations():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 12, type=int)
    search = request.args.get("search", "")
    continent = request.args.get("continent", "")
    tag = request.args.get("tag", "")
    featured = request.args.get("featured", "")
    trending = request.args.get("trending", "")
    sort_by = request.args.get("sort_by", "popularity_score")

    query = Destination.query
    if search:
        query = query.filter(
            db.or_(
                Destination.name.ilike(f"%{search}%"),
                Destination.country.ilike(f"%{search}%"),
                Destination.city.ilike(f"%{search}%"),
                Destination.short_description.ilike(f"%{search}%"),
            )
        )
    if continent:
        query = query.filter_by(continent=continent)
    if featured == "true":
        query = query.filter_by(is_featured=True)
    if trending == "true":
        query = query.filter_by(is_trending=True)
    if tag:
        query = query.filter(Destination.tags.contains(tag))

    if sort_by == "popularity_score":
        query = query.order_by(Destination.popularity_score.desc())
    elif sort_by == "safety_rating":
        query = query.order_by(Destination.safety_rating.desc())
    elif sort_by == "avg_budget_per_day":
        query = query.order_by(Destination.avg_budget_per_day.asc())
    elif sort_by == "name":
        query = query.order_by(Destination.name.asc())

    paginated = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "destinations": [d.to_dict() for d in paginated.items],
        "total": paginated.total,
        "pages": paginated.pages,
        "current_page": page,
        "has_next": paginated.has_next,
        "has_prev": paginated.has_prev,
    })


@destination_bp.route("/<int:dest_id>", methods=["GET"])
def get_destination(dest_id):
    dest = Destination.query.get(dest_id)
    if not dest:
        return jsonify({"error": "Destination not found"}), 404
    return jsonify({"destination": dest.to_dict()})


@destination_bp.route("/featured", methods=["GET"])
def get_featured():
    dests = Destination.query.filter_by(is_featured=True).order_by(
        Destination.popularity_score.desc()
    ).limit(6).all()
    return jsonify({"destinations": [d.to_dict() for d in dests]})


@destination_bp.route("/trending", methods=["GET"])
def get_trending():
    dests = Destination.query.filter_by(is_trending=True).order_by(
        Destination.popularity_score.desc()
    ).limit(8).all()
    return jsonify({"destinations": [d.to_dict() for d in dests]})


@destination_bp.route("/continents", methods=["GET"])
def get_continents():
    """Get list of continents and destination counts."""
    from sqlalchemy import func
    result = db.session.query(
        Destination.continent,
        func.count(Destination.id).label("count")
    ).group_by(Destination.continent).all()
    return jsonify({
        "continents": [{"name": r[0], "count": r[1]} for r in result if r[0]]
    })


@destination_bp.route("/search", methods=["GET"])
def search_destinations():
    """Fast search endpoint for autocomplete."""
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify({"results": []})
    results = Destination.query.filter(
        db.or_(
            Destination.name.ilike(f"%{q}%"),
            Destination.country.ilike(f"%{q}%"),
            Destination.city.ilike(f"%{q}%"),
        )
    ).limit(10).all()
    return jsonify({
        "results": [
            {"id": d.id, "name": d.name, "country": d.country, "city": d.city}
            for d in results
        ]
    })
