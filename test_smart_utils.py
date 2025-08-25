import math
import pytest
from unittest.mock import Mock
from smart_utils import safe_divide, classify_password_strength, send_discount_email


# ---------------------------- Fixtures ---------------------------------

@pytest.fixture
def good_email() -> str:
    return "user@example.com"


@pytest.fixture
def mock_client_success():
    m = Mock()
    m.send.return_value = "msg-123"
    return m


@pytest.fixture
def mock_client_failure():
    m = Mock()
    m.send.return_value = None
    return m


@pytest.fixture
def mock_client_raises():
    m = Mock()
    m.send.side_effect = RuntimeError("SMTP down")
    return m


# ---------------------------- safe_divide -------------------------------

@pytest.mark.parametrize(
    "a,b,expected",
    [
        (6, 2, 3.0),
        (5, 0, float('inf')),
        (-10, -2, 5.0),
        (7.5, 2.5, 3.0),
    ],
)
def test_safe_divide_happy_and_edge(a, b, expected):
    result = safe_divide(a, b)
    if math.isinf(expected):
        assert math.isinf(result)
    else:
        assert result == pytest.approx(expected)


@pytest.mark.parametrize("a,b", [("6", 2), (6, "2"), (None, 2)])
def test_safe_divide_rejects_bad_types(a, b):
    with pytest.raises(TypeError):
        safe_divide(a, b)


# ------------------------- classify_password_strength -------------------

@pytest.mark.parametrize(
    "pw,expected",
    [
        ("", "weak"),
        ("short", "weak"),  # length < 6
        ("abcdef", "weak"),  # 1 class only
        ("abc123", "medium"),
        ("Abc123", "medium"),
        ("Abc123!!!", "medium"),  # 9 chars -> not strong; classes >=2 => medium
        ("Abcd1234!!", "strong"),  # >=10 chars, 3+ classes
    ],
)
def test_password_classifier_values(pw, expected):
    assert classify_password_strength(pw) == expected


@pytest.mark.parametrize("bad", [None, 123, 12.3, object()])
def test_password_classifier_type_errors(bad):
    with pytest.raises(TypeError):
        classify_password_strength(bad)  # type: ignore[arg-type]


# --------------------------- send_discount_email ------------------------

def test_send_email_success(good_email, mock_client_success):
    assert send_discount_email(good_email, 20, mock_client_success) is True
    mock_client_success.send.assert_called_once()


def test_send_email_failure_path_returns_false(good_email, mock_client_failure):
    assert send_discount_email(good_email, 20, mock_client_failure) is False


def test_send_email_handles_exception_and_returns_false(good_email, mock_client_raises):
    assert send_discount_email(good_email, 20, mock_client_raises) is False


@pytest.mark.parametrize("bad_email", ["", "no-at-sign", None])  # type: ignore[list-item]
def test_send_email_rejects_bad_email(bad_email, mock_client_success):
    with pytest.raises(ValueError):
        send_discount_email(bad_email, 10, mock_client_success)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_percent", [0, -5, 1000, "20"])  # type: ignore[list-item]
def test_send_email_rejects_bad_percent(good_email, mock_client_success, bad_percent):
    with pytest.raises(ValueError):
        send_discount_email(good_email, bad_percent, mock_client_success)  # type: ignore[arg-type]
