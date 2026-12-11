import unittest
from uuid import uuid4
from app import app, db

class GroceryFlow(unittest.TestCase):
    def test_shared_purchase(self):
        with app.app_context():
            db.create_all()
        first, second, outsider = [app.test_client() for _ in range(3)]
        for client in (first, second, outsider):
            credentials = dict(username=uuid4().hex, password="sample-password")
            self.assertEqual(client.post("/api/account/register", json=credentials).status_code, 200)
            client.post("/api/account/logout", json={})
            self.assertEqual(client.post("/api/account/login", json=credentials).status_code, 200)
        first.post("/api/group/create", json={"name": "Roommates"})
        code = first.get("/api/state").json["group"]["code"]
        self.assertEqual(second.post("/api/group/join", json={"code": code}).status_code, 200)
        self.assertEqual(first.post("/api/items", json=dict(name="Eggs", quantity=2, estimate="6.50")).status_code, 201)
        item = second.get("/api/state").json["items"][0]
        endpoint = "/api/items/{}/purchase".format(item["id"])
        outsider.post("/api/group/create", json={"name": "Another group"})
        self.assertEqual(outsider.post(endpoint, json={"actual": "6.00"}).status_code, 404)
        self.assertEqual(second.post(endpoint, json={"actual": "6.00"}).status_code, 200)
        self.assertEqual(first.get("/api/state").json["items"][0]["actual"], "6.00")
        self.assertEqual(first.post("/api/budget", json={"amount": "25.00"}).status_code, 200)
        state = first.get("/api/state").json
        self.assertEqual(state["budget"]["limit"], "25.00")
        self.assertEqual(state["budget"]["actual"], "6.00")
        self.assertEqual(state["budget"]["remaining"], "19.00")
        self.assertEqual(first.post("/api/pantry", json={
            "name": "Milk", "quantity": 1, "low_stock_at": 2
        }).status_code, 201)
        pantry_item = first.get("/api/state").json["pantry"][0]
        self.assertTrue(pantry_item["low"])
        self.assertIn("Milk", first.get("/api/state").json["suggestions"])
        self.assertEqual(second.post(
            "/api/pantry/{}/update".format(pantry_item["id"]), json={"quantity": 4}
        ).status_code, 200)
        self.assertEqual(first.get("/api/state").json["pantry"][0]["quantity"], 4)
