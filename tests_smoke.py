"""Quick syntax/import check: run with `python tests_smoke.py`."""
import app
app.init_db()
with app.app.test_client() as client:
    response = client.get("/")
    assert response.status_code == 200, response.status_code
print("UrbanVoice smoke test passed.")
