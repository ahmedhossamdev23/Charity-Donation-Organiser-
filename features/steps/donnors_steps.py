
from behave import given, when, then


@given("the Donnors application is running")
def step_app_running(context):
    context.response = context.client.get("/")


@when("the donor opens the donation drives page")
def step_open_drives(context):
    context.response = context.client.get("/drives")


@then("the donation drives page should load successfully")
def step_drives_loaded(context):
    assert context.response.status_code == 200
    assert b"Warmth for Winter" in context.response.data


@when('an organiser creates a drive called "Community Garden"')
def step_create_drive(context):
    context.response = context.client.post(
        "/drives/new",
        data={
            "title": "Community Garden",
            "category": "Other",
            "description": "Collect gardening tools.",
            "location": "Local Hall",
            "end_date": "2027-03-01",
            "item_name[]": ["Garden gloves"],
            "item_target[]": ["12"],
        },
        follow_redirects=True,
    )


@then("the drive should be created successfully")
def step_drive_created(context):
    assert context.response.status_code == 200
    assert b"Community Garden" in context.response.data


@then('the drive should contain "Garden gloves"')
def step_drive_contains_item(context):
    assert b"Garden gloves" in context.response.data


@when('a donor pledges 2 "Winter coats"')
def step_valid_pledge(context):
    context.response = context.client.post(
        "/drives/1/pledge",
        data={
            "donor": "Taylor Reed",
            "item_id": "1",
            "quantity": "2",
        },
        follow_redirects=True,
    )


@then("the pledge should be saved successfully")
def step_pledge_saved(context):
    assert context.response.status_code == 200
    assert b"Taylor Reed" in context.response.data
    assert b"Thank you" in context.response.data


@when('a donor tries to pledge 100 "Winter coats"')
def step_over_pledge(context):
    context.response = context.client.post(
        "/drives/1/pledge",
        data={
            "donor": "Taylor Reed",
            "item_id": "1",
            "quantity": "100",
        },
        follow_redirects=True,
    )


@then("the pledge should be rejected because the target would be exceeded")
def step_pledge_rejected(context):
    assert b"Only 35 more can be pledged" in context.response.data


@when('a donor makes a pledge of 2 "Winter coats"')
def step_make_pledge(context):
    context.client.post(
        "/drives/1/pledge",
        data={
            "donor": "Morgan",
            "item_id": "1",
            "quantity": "2",
        },
        follow_redirects=True,
    )


@when("a volunteer confirms that pledge")
def step_confirm_pledge(context):
    context.client.get("/volunteer")
    context.response = context.client.post(
        "/pledges/3/confirm",
        follow_redirects=True,
    )


@then("the pledge should no longer be waiting for confirmation")
def step_pledge_confirmed(context):
    assert context.response.status_code == 200
    assert b"0 waiting" in context.response.data
