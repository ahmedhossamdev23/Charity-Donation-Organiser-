
import tempfile

from app import create_app


def before_scenario(context, scenario):
    context.temp_dir = tempfile.TemporaryDirectory()

    context.app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "DATABASE": f"{context.temp_dir.name}/test.sqlite",
        "SEED_DATA": True,
    })

    context.client = context.app.test_client()


def after_scenario(context, scenario):
    context.temp_dir.cleanup()
