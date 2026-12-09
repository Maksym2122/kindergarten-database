def test_01_login_wrong_password(client):
    res = client.post("/api/auth/token", data={"username": "admin", "password": "wrong"})
    assert res.status_code == 401


def test_02_children_without_token(client):
    res = client.get("/api/children")
    assert res.status_code == 401


def test_03_auth_me_educator(client, educator):
    res = client.get("/api/auth/me", headers=educator)
    assert res.status_code == 200
    assert res.json()["role"] == "вихователь"


def test_04_groups_occupancy(client, admin):
    res = client.get("/api/groups/occupancy", headers=admin)
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 6
    assert all(g["children_count"] + g["free_places"] == g["capacity"] for g in data)


def test_05_filter_children_by_group(client, admin):
    res = client.get("/api/children?group_id=1", headers=admin)
    assert res.status_code == 200
    data = res.json()
    assert len(data) > 0
    assert all(c["group_id"] == 1 for c in data)


def test_06_search_children(client, admin):
    res = client.get("/api/children?search=Бонд", headers=admin)
    assert res.status_code == 200
    data = res.json()
    assert len(data) > 0
    assert all("бонд" in (c["last_name"] + c["first_name"]).lower() for c in data)


def test_07_child_not_found(client, admin):
    res = client.get("/api/children/99999", headers=admin)
    assert res.status_code == 404


def test_08_create_child_valid(client, admin):
    body = {
        "last_name": "Тестовий",
        "first_name": "Тарас",
        "birth_date": "2022-05-01",
        "gender": "ч",
        "group_id": 4,
        "enrollment_date": "2026-12-01",
    }
    res = client.post("/api/children", json=body, headers=admin)
    assert res.status_code == 201


def test_09_create_child_wrong_age(client, admin):
    body = {
        "last_name": "Тестова",
        "first_name": "Ліна",
        "birth_date": "2024-03-01",
        "gender": "ж",
        "group_id": 5,
        "enrollment_date": "2026-12-01",
    }
    res = client.post("/api/children", json=body, headers=admin)
    assert res.status_code == 409
    assert "Вік дитини" in res.json()["detail"]


def test_10_create_child_group_full(client, admin):
    codes = []
    for i in range(3):
        body = {
            "last_name": f"Тестенко{i}",
            "first_name": "Ян",
            "birth_date": "2024-06-01",
            "gender": "ч",
            "group_id": 1,
            "enrollment_date": "2026-12-01",
        }
        codes.append(client.post("/api/children", json=body, headers=admin).status_code)
    assert codes == [201, 201, 409]


def test_11_validation_error_422(client, admin):
    body = {
        "last_name": "А",
        "first_name": "Іван",
        "birth_date": "2099-01-01",
        "gender": "x",
    }
    res = client.post("/api/children", json=body, headers=admin)
    assert res.status_code == 422
    assert len(res.json()["detail"]) == 3


def test_12_create_child_forbidden_for_educator(client, educator):
    body = {
        "last_name": "Тестов",
        "first_name": "Олег",
        "birth_date": "2022-05-01",
        "gender": "ч",
        "group_id": 4,
    }
    res = client.post("/api/children", json=body, headers=educator)
    assert res.status_code == 403


def test_13_attendance_upsert_no_duplicate(client, educator):
    payload1 = {"day": "2026-12-01", "marks": [{"child_id": 1, "status": "присутній"}]}
    payload2 = {"day": "2026-12-01", "marks": [{"child_id": 1, "status": "хворіє", "note": "довідка"}]}
    assert client.post("/api/attendance", json=payload1, headers=educator).status_code == 200
    res2 = client.post("/api/attendance", json=payload2, headers=educator)
    assert res2.status_code == 200
    assert res2.json()[0]["status"] == "хворіє"


def test_14_attendance_weekend_conflict(client, educator):
    payload = {"day": "2026-12-05", "marks": [{"child_id": 1, "status": "присутній"}]}
    res = client.post("/api/attendance", json=payload, headers=educator)
    assert res.status_code == 409


def test_15_attendance_summary_october(client, admin):
    res = client.get("/api/attendance/summary?period=2026-10-01&child_id=30", headers=admin)
    assert res.status_code == 200
    row = res.json()[0]
    assert row["present_days"] + row["sick_days"] + row["absent_days"] == 21


def test_16_monthly_fee_child_30(client, admin):
    att = client.get("/api/attendance/summary?period=2026-10-01&child_id=30", headers=admin).json()[0]
    fee_res = client.get("/api/payments/fee/30?period=2026-10-01", headers=admin).json()
    assert float(fee_res["fee"]) == att["present_days"] * 57.0


def test_17_debts_november(client, accountant):
    res = client.get("/api/payments/debts?period=2026-11-01", headers=accountant)
    assert res.status_code == 200
    debts = res.json()
    assert len(debts) > 0
    assert all(float(d["debt"]) > 0 for d in debts)


def test_18_pay_smallest_debt(client, accountant):
    debts = client.get("/api/payments/debts?period=2026-11-01", headers=accountant).json()
    smallest = debts[-1]
    pay_res = client.post(
        "/api/payments",
        json={"child_id": smallest["child_id"], "period": "2026-11-20", "amount": smallest["debt"]},
        headers=accountant,
    )
    assert pay_res.status_code == 201
    new_debts = client.get("/api/payments/debts?period=2026-11-01", headers=accountant).json()
    assert all(d["child_id"] != smallest["child_id"] for d in new_debts)


def test_19_debts_forbidden_for_educator(client, educator):
    res = client.get("/api/payments/debts?period=2026-11-01", headers=educator)
    assert res.status_code == 403


def test_20_health_check(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}