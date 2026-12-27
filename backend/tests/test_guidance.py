from app.services.guidance import guide_for


def test_ruff_unused_import_has_guide():
    guide = guide_for("ruff", "F401", "`os` imported but unused", "import os", 1)
    assert "unused" in guide.concept.lower()
    assert guide.how_to_fix


def test_javac_missing_semicolon_has_guide():
    guide = guide_for("javac", "javac", "';' expected", "return a + b", 3)
    assert "semicolon" in guide.concept.lower()
    assert guide.example_good == "return a + b;"


def test_unknown_message_falls_back_to_general_guide():
    guide = guide_for("javac", "javac", "something never seen before", "x", 1)
    assert guide.how_to_fix
    assert "something never seen before" in guide.what_happened