import pytest
import csv
import os
from project import load_profile, parse_profile, extract_email, parse_websites


# ---------- Fixtures ----------

@pytest.fixture
def sample_data():
    return {
        "First Name": "David",
        "Last Name": "Cheishvili",
        "Headline": "Software Engineer @ Theneo",
        "Summary": "Software developer with 4 years of experience.",
        "Email Address": "david@example.com",
        "Geo Location": "Kutaisi, Georgia",
        "Websites": "[OTHER:https://github.com/daatoo,OTHER:https://gitlab.com/davit.cheishvili01]",
    }


# ---------- Tests ----------

def test_parse_profile_name(sample_data):
    result = parse_profile(sample_data)
    assert result["name"] == "David Cheishvili"

def test_parse_profile_headline(sample_data):
    result = parse_profile(sample_data)
    assert result["headline"] == "Software Engineer @ Theneo"

def test_parse_profile_location(sample_data):
    result = parse_profile(sample_data)
    assert result["location"] == "Kutaisi, Georgia"

def test_extract_email_present(sample_data):
    assert extract_email(sample_data) == "david@example.com"

def test_extract_email_missing():
    assert extract_email({}) == ""

def test_parse_websites():
    raw = "[OTHER:https://github.com/daatoo,OTHER:https://gitlab.com/davit.cheishvili01]"
    result = parse_websites(raw)
    assert "https://github.com/daatoo" in result
    assert "https://gitlab.com/davit.cheishvili01" in result

def test_parse_websites_empty():
    assert parse_websites("") == []

def test_load_profile(tmp_path):
    f = tmp_path / "test.csv"
    f.write_text("First Name,Last Name,Headline\nDavid,Cheishvili,Engineer", encoding="utf-8")
    data = load_profile(str(f))
    assert data["First Name"] == "David"
    assert data["Last Name"] == "Cheishvili"

def test_parse_profile_missing_fields():
    result = parse_profile({})
    assert result["name"] == ""
    assert result["skills"] == []
    assert result["websites"] == []

def test_ai_skipped_keeps_headline(sample_data):
    result = parse_profile(sample_data)
    assert result["headline"] == "Software Engineer @ Theneo"