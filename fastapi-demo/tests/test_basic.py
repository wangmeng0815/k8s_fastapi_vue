def test_add_two_numbers():
    assert 1 + 2 == 3


def test_string_length():
    assert len("Python") == 6


def test_set_membership():
    allowed_statuses = {
        "running",
        "cancelled"
    }

    assert "running" in allowed_statuses

    assert "completed" not in allowed_statuses