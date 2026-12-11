from app.config import settings


def test_default_settings_are_available():
    assert settings.aws_region
    assert settings.dynamodb_table_name


def test_dynamodb_endpoint_is_optional():
    assert settings.dynamodb_endpoint_url is None or isinstance(
        settings.dynamodb_endpoint_url, str
    )
