import pytest
import csv
import os
import tempfile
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


@pytest.fixture
def empty_data():
    return {}


@pytest.fixture
def partial_data():
    return {
        "First Name": "John",
        # Missing Last Name, Headline, etc.
    }


# ---------- Tests for Data Types ----------

def test_parse_profile_returns_dict(sample_data):
    result = parse_profile(sample_data)
    assert isinstance(result, dict)


def test_extract_email_returns_string(sample_data):
    result = extract_email(sample_data)
    assert isinstance(result, str)


def test_parse_websites_returns_list():
    result = parse_websites("[OTHER:http://example.com]")
    assert isinstance(result, list)


def test_load_profile_returns_dict(tmp_path):
    f = tmp_path / "test.csv"
    f.write_text("First Name,Last Name\nDavid,Cheishvili", encoding="utf-8")
    result = load_profile(str(f))
    assert isinstance(result, dict)


# ---------- Tests for Required Fields and Structure ----------

def test_parse_profile_has_required_fields(sample_data):
    result = parse_profile(sample_data)
    required_fields = ["name", "headline", "summary", "email", "location", "websites", "experience", "education", "skills"]
    for field in required_fields:
        assert field in result


def test_parse_profile_field_types(sample_data):
    result = parse_profile(sample_data)
    assert isinstance(result["name"], str)
    assert isinstance(result["headline"], str)
    assert isinstance(result["summary"], str)
    assert isinstance(result["email"], str)
    assert isinstance(result["location"], str)
    assert isinstance(result["websites"], list)
    assert isinstance(result["experience"], list)
    assert isinstance(result["education"], list)
    assert isinstance(result["skills"], list)


def test_parse_websites_structure():
    raw = "[OTHER:https://github.com/user,PERSONAL:https://linkedin.com/in/user]"
    result = parse_websites(raw)
    assert all(isinstance(url, str) for url in result)
    assert all(url.startswith("https://") for url in result)


# ---------- Tests for Edge Cases ----------

def test_parse_profile_empty_data(empty_data):
    result = parse_profile(empty_data)
    assert result["name"] == ""
    assert result["headline"] == ""
    assert result["summary"] == ""
    assert result["email"] == ""
    assert result["location"] == ""
    assert result["websites"] == []
    assert result["experience"] == []
    assert result["education"] == []
    assert result["skills"] == []


def test_parse_profile_partial_data(partial_data):
    result = parse_profile(partial_data)
    assert result["name"] == "John"  # Only first name
    assert result["headline"] == ""
    assert result["location"] == ""
    assert result["websites"] == []


def test_extract_email_missing_field(empty_data):
    result = extract_email(empty_data)
    assert result == ""


def test_extract_email_alternate_field():
    data = {"email": "test@example.com"}
    result = extract_email(data)
    assert result == "test@example.com"


def test_parse_websites_malformed():
    # Test with malformed input
    result = parse_websites("INVALID")
    assert result == []


def test_parse_websites_no_prefix():
    result = parse_websites("https://example.com")
    assert result == ["https://example.com"]


def test_load_profile_empty_csv(tmp_path):
    f = tmp_path / "empty.csv"
    f.write_text("First Name,Last Name\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        load_profile(str(f))


def test_load_profile_missing_file():
    with pytest.raises(FileNotFoundError):
        load_profile("nonexistent.csv")


# ---------- Tests for No Crashing ----------

def test_parse_profile_none_input():
    # Should handle None gracefully or raise appropriate error
    with pytest.raises((TypeError, AttributeError)):
        parse_profile(None)


def test_extract_email_none_input():
    with pytest.raises((TypeError, AttributeError)):
        extract_email(None)


def test_parse_websites_none_input():
    result = parse_websites(None)
    assert result == []


def test_load_profile_none_input():
    with pytest.raises((TypeError, OSError)):
        load_profile(None)