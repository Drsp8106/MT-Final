import os
import secrets
from decimal import Decimal, InvalidOperation
from pathlib import Path

from flask import Flask, abort, jsonify, request, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__, static_folder="dist", static_url_path="/static")
app.config.update(SECRET_KEY=os.environ["SECRET_KEY"],
                  SQLALCHEMY_DATABASE_URI=os.environ["DATABASE_URL"],
                  SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                  SESSION_COOKIE_SECURE=bool(os.getenv("K_SERVICE")), MAX_CONTENT_LENGTH=8192)
db = SQLAlchemy(app)

class Member(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(40), nullable=False, unique=True)
    password_hash = db.Column(db.Text, nullable=False)
    group_id = db.Column(db.Integer, db.ForeignKey("household.id"))

class Household(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    code = db.Column(db.String(32), nullable=False, unique=True)

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey("household.id"), nullable=False)
    name = db.Column(db.String(80), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    estimate = db.Column(db.Numeric(10, 2), nullable=False)
    actual = db.Column(db.Numeric(10, 2))

class GroupBudget(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey("household.id"), nullable=False, unique=True)
    amount = db.Column(db.Numeric(10, 2), nullable=False)

class PantryItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey("household.id"), nullable=False)
    name = db.Column(db.String(80), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    low_stock_at = db.Column(db.Integer, nullable=False, default=1)

@app.cli.command("init-db")
def init_db():
    db.create_all()

@app.before_request
def require_json():
    if request.method == "POST" and not isinstance(request.get_json(silent=True), dict):
        abort(400, "Send a JSON object.")

@app.errorhandler(400)
@app.errorhandler(401)
@app.errorhandler(403)
@app.errorhandler(404)
@app.errorhandler(409)
def error(err):
    return jsonify(error=err.description), err.code

def field(key, limit):
    value = request.json.get(key)
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        abort(400, f"Enter a valid {key} (up to {limit} characters).")
    return value.strip()

def money(key):
    try:
        value = Decimal(str(request.json.get(key)))
        if value.is_finite() and 0 <= value <= 99999999 and value == value.quantize(Decimal(".01")):
            return value
    except InvalidOperation:
        pass
    abort(400, "Enter a nonnegative price with at most two decimal places.")

def current():
    member = db.session.get(Member, session["id"]) if "id" in session else None
    if member is None:
        abort(401, "Please sign in.")
    return member

@app.post("/api/account/<action>")
def account(action):
    if action == "logout":
        session.clear()
        return {}, 200
    name = field("username", 40).lower()
    password = request.json.get("password")
    if not isinstance(password, str) or not 1 <= len(password) <= 128:
        abort(400, "Enter a password of up to 128 characters.")
    if action == "register":
        if len(password) < 8:
            abort(400, "Use at least eight characters for your password.")
        member = Member(name=name, password_hash=generate_password_hash(password))
        db.session.add(member)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            abort(409, "Username already taken.")
    elif action == "login":
        member = Member.query.filter_by(name=name).first()
        if not member or not check_password_hash(member.password_hash, password):
            abort(401, "Username or password is incorrect.")
    else:
        abort(404)
    session.clear()
    session["id"] = member.id
    return {}, 200

@app.post("/api/group/<action>")
def group(action):
    member = current()
    if member.group_id:
        abort(409, "You already belong to a group.")
    if action == "create":
        house = Household(name=field("name", 80), code=secrets.token_hex(6))
        db.session.add(house)
        db.session.flush()
    elif action == "join":
        house = Household.query.filter_by(code=field("code", 32).lower()).first_or_404(description="Invite code not found.")
    else:
        abort(404)
    member.group_id = house.id
    db.session.commit()
    return {}, 200

def group_id():
    gid = current().group_id
    if not gid:
        abort(403, "Join a group first.")
    return gid

@app.get("/api/state")
def state():
    member = current()
    house = db.session.get(Household, member.group_id) if member.group_id else None
    items = Item.query.filter_by(group_id=member.group_id).order_by(Item.id.desc()).all() if house else []
    pantry = PantryItem.query.filter_by(group_id=member.group_id).order_by(PantryItem.name).all() if house else []
    budget = GroupBudget.query.filter_by(group_id=member.group_id).first() if house else None
    estimate_total = sum((i.estimate for i in items), Decimal("0.00"))
    actual_total = sum((i.actual or Decimal("0.00") for i in items), Decimal("0.00"))
    return jsonify(username=member.name, group=dict(name=house.name, code=house.code) if house else None,
                   items=[dict(id=i.id, name=i.name, quantity=i.quantity, estimate=str(i.estimate),
                               actual=str(i.actual) if i.actual is not None else None) for i in items],
                   pantry=[dict(id=i.id, name=i.name, quantity=i.quantity, low_stock_at=i.low_stock_at,
                                low=i.quantity <= i.low_stock_at) for i in pantry],
                   budget=dict(limit=str(budget.amount), estimated=str(estimate_total), actual=str(actual_total),
                               remaining=str(budget.amount - actual_total)) if budget else None,
                   suggestions=[i.name for i in pantry if i.quantity <= i.low_stock_at])

@app.post("/api/items")
def add_item():
    gid = group_id()
    qty = request.json.get("quantity")
    if type(qty) is not int or not 1 <= qty <= 999:
        abort(400, "Choose a quantity between 1 and 999.")
    db.session.add(Item(group_id=gid, name=field("name", 80), quantity=qty, estimate=money("estimate")))
    db.session.commit()
    return {}, 201

@app.post("/api/items/<int:item_id>/purchase")
def purchase(item_id):
    gid = group_id()
    item = Item.query.filter_by(id=item_id, group_id=gid).with_for_update().first_or_404()
    if item.actual is not None:
        abort(409, "This item has already been purchased.")
    item.actual = money("actual")
    db.session.commit()
    return {}, 200

@app.post("/api/budget")
def set_budget():
    gid = group_id()
    budget = GroupBudget.query.filter_by(group_id=gid).first()
    if budget is None:
        budget = GroupBudget(group_id=gid, amount=money("amount"))
        db.session.add(budget)
    else:
        budget.amount = money("amount")
    db.session.commit()
    return {}, 200

@app.post("/api/pantry")
def add_pantry_item():
    gid = group_id()
    quantity = request.json.get("quantity")
    low_stock_at = request.json.get("low_stock_at", 1)
    if type(quantity) is not int or not 0 <= quantity <= 999:
        abort(400, "Choose a pantry quantity between 0 and 999.")
    if type(low_stock_at) is not int or not 0 <= low_stock_at <= 999:
        abort(400, "Choose a low-stock level between 0 and 999.")
    db.session.add(PantryItem(group_id=gid, name=field("name", 80), quantity=quantity,
                              low_stock_at=low_stock_at))
    db.session.commit()
    return {}, 201

@app.post("/api/pantry/<int:item_id>/update")
def update_pantry_item(item_id):
    gid = group_id()
    quantity = request.json.get("quantity")
    if type(quantity) is not int or not 0 <= quantity <= 999:
        abort(400, "Choose a pantry quantity between 0 and 999.")
    item = PantryItem.query.filter_by(id=item_id, group_id=gid).first_or_404()
    item.quantity = quantity
    db.session.commit()
    return {}, 200

@app.get("/")
def home():
    return app.send_static_file("index.html")
