import csv
import os
import sys
import shutil
from jinja2 import Environment, FileSystemLoader


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python project.py <linkedin_profile.csv>")

    csv_path = sys.argv[1]

    if not os.path.exists(csv_path):
        sys.exit(f"Error: File '{csv_path}' not found.")

    data = load_profile(csv_path)
    resume_data = parse_profile(data)
    generate_resume(resume_data)
    print("✅ Resume generated! Open the 'Resume' folder and launch index.html")


def load_profile(filepath):
    #Load and return the first row of the CSV as a dictionary
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        if not rows:
            sys.exit("Error: CSV file is empty.")
        return rows[0]


def parse_profile(data):
    #Extract and clean relevant fields from LinkedIn CSV data.
    return {
        "name": (data.get("First Name", "") + " " + data.get("Last Name", "")).strip(),
        "headline": data.get("Headline", ""),
        "summary": data.get("Summary", ""),
        "email": extract_email(data),
        "location": data.get("Geo Location", ""),
        "websites": parse_websites(data.get("Websites", "")),
        "experience": [],
        "education": [],
        "skills": [],
    }


def extract_email(data):
    #Safely extract email from CSV row.
    return data.get("Email Address", data.get("email", ""))


def parse_websites(raw):
    """Parse LinkedIn websites field into clean URLs."""
    if not raw:
        return []
    urls = []
    for part in raw.strip("[]").split(","):
        part = part.strip()
        if ":" in part:
            # Format is like OTHER:https://github.com/...
            url = part.split(":", 1)[1].strip()
            urls.append(url)
    return urls


def generate_resume(resume_data):
    #Render the HTML template with resume data and save output to Resume/ folder.
    output_dir = "Resume"
    os.makedirs(output_dir, exist_ok=True)

    shutil.copy("template/style.css", os.path.join(output_dir, "style.css"))

    env = Environment(loader=FileSystemLoader("template"))
    template = env.get_template("resume.html")
    rendered = template.render(**resume_data)

    output_path = os.path.join(output_dir, "index.html")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(rendered)


if __name__ == "__main__":
    main()