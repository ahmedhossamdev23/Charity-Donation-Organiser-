def test_dashboard_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Good things happen together" in response.data
    assert b"Warmth for Winter" in response.data

def test_drive_listing_and_search(client):
    response = client.get("/drives?q=School")
    assert response.status_code == 200
    assert b"School Ready Kits" in response.data
    assert b"Warmth for Winter" not in response.data

def test_drive_detail_shows_items(client):
    response = client.get("/drives/1")
    assert response.status_code == 200
    assert b"Winter coats" in response.data

def test_create_drive_and_items(client):
    response = client.post("/drives/new", data={
        "title": "Community Garden",
        "category": "Other",
        "description": "Collect gardening tools.",
        "location": "Local Hall",
        "end_date": "2027-03-01",
        "item_name[]": ["Garden gloves", "Small tools"],
        "item_target[]": ["12", "8"],
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Community Garden" in response.data
    assert b"Garden gloves" in response.data

def test_create_drive_rejects_invalid_target(client):
    response = client.post("/drives/new", data={
        "title": "Invalid Drive", "category": "Other", "description": "Test",
        "location": "Hall", "end_date": "2027-03-01",
        "item_name[]": ["Books"], "item_target[]": ["0"],
    }, follow_redirects=True)
    assert b"positive whole-number target" in response.data

def test_pledge_within_target_is_saved(client):
    response = client.post("/drives/1/pledge", data={
        "donor": "Taylor Reed", "item_id": "1", "quantity": "2"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Taylor Reed" in response.data
    assert b"Thank you" in response.data

def test_over_pledging_is_rejected(client):
    response = client.post("/drives/1/pledge", data={
        "donor": "Taylor Reed", "item_id": "1", "quantity": "100"
    }, follow_redirects=True)
    assert b"Only 35 more can be pledged" in response.data

def test_pending_pledge_can_be_confirmed(client):
    client.post("/drives/1/pledge", data={"donor":"Morgan","item_id":"1","quantity":"2"})
    response = client.get("/volunteer")
    assert b"Morgan" in response.data
    # The newly created pledge is the last row; id is deterministic for this test DB.
    response = client.post("/pledges/3/confirm", follow_redirects=True)
    assert response.status_code == 200
    assert b"0 waiting" in response.data

def test_pledge_can_be_cancelled(client):
    response = client.post("/pledges/2/cancel", follow_redirects=True)
    assert response.status_code == 200
    assert b"Cancelled" in response.data

def test_unknown_drive_returns_404(client):
    assert client.get("/drives/999").status_code == 404

def test_reset_demo_restores_seed_data(client):
    client.post("/demo/reset", follow_redirects=True)
    response = client.get("/")
    assert b"Warmth for Winter" in response.data
