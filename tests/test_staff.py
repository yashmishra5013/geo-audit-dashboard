from tests.test_api import c, login

ADMIN, PHONE = "9000000001", "9111111111"


def test_panchayat_staff_scope_and_log():
    a = login(ADMIN)
    other = c.post("/api/panchayats", json={"name": "Staff Test GP"}, headers=a).json()["id"]
    body = {"phone": PHONE, "name": "Ravi", "role": "admin", "panchayat_id": other}
    assert c.post("/api/staff", json=body, headers=a).status_code == 201
    s = login(PHONE)
    funds = {"released": 1, "spent": 1}
    assert c.post("/api/projects/1/funds", json=funds, headers=s).status_code == 403  # another panchayat
    assert c.get("/api/staff", headers=s).status_code == 403
    log = c.get("/api/admin-log", headers=a).json()
    assert any(x["actor"] == PHONE and x["status"] == 403 for x in log)
    c.post("/api/staff", json={**body, "active": False}, headers=a)
    assert c.get("/api/me", headers=s).json()["role"] == "citizen"  # old token loses access


def test_staff_code_replaces_otp(monkeypatch):
    monkeypatch.setattr("backend.routers.auth.STAFF_CODE", "long-secret-code")
    assert c.post("/api/auth/otp", json={"phone": ADMIN}).json()["demo_otp"] is None
    assert c.post("/api/auth/verify", json={"phone": ADMIN, "otp": "123456"}).status_code == 401
    assert c.post("/api/auth/verify", json={"phone": ADMIN, "otp": "long-secret-code"}).status_code == 200


def _try(phone, secret):
    c.post("/api/auth/otp", json={"phone": phone})
    return c.post("/api/auth/verify", json={"phone": phone, "otp": secret})


def test_staff_password_and_shared_code(monkeypatch):
    a = login(ADMIN)
    pan = c.post("/api/panchayats", json={"name": "Password GP"}, headers=a).json()["id"]
    body = {"phone": "9222222222", "name": "Sita", "role": "engineer", "panchayat_id": pan}
    monkeypatch.setattr("backend.routers.auth.STAFF_CODE", "long-secret-code")
    monkeypatch.setattr("backend.routers.staff.STAFF_CODE", "long-secret-code")
    assert c.post("/api/staff", json=body, headers=a).status_code == 422  # online: own password required
    assert c.post("/api/staff", json={**body, "password": "sita-pass-1"}, headers=a).status_code == 201
    assert _try("9222222222", "long-secret-code").status_code == 401
    assert _try("9222222222", "123456").status_code == 401
    assert _try("9222222222", "sita-pass-1").status_code == 200
    row = next(x for x in c.get("/api/staff", headers=a).json() if x["phone"] == "9222222222")
    assert row["has_password"] and "secret" not in row
    assert any(x["method"] == "LOGIN" and x["status"] == 401 for x in c.get("/api/admin-log", headers=a).json())


def test_lockout_after_wrong_attempts():
    codes = [_try("9333333333", "000000").status_code for _ in range(9)]
    assert codes[:8] == [401] * 8 and codes[8] == 429


def test_phone_numbers_are_private():
    c.post("/api/projects/1/complaints", json={"text": "Work stopped here", "phone": "9876501234"})
    a = login(ADMIN)
    c.post("/api/projects/1/funds", json={"released": 100, "spent": 90}, headers=a)
    public = c.get("/api/projects/1").text + c.get("/api/ledger?limit=500").text
    assert "9876501234" not in public and ADMIN not in public and "9000000002" not in public
    assert "9876501234" in c.get("/api/projects/1", headers=a).text
    assert c.get("/api/ledger/verify").json()["ok"]
