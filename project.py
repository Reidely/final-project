import csv
import os
import sys
import shutil

try:
    import google.generativeai as genai
except ImportError:
    genai = None

try:
    from google.api_core.exceptions import ResourceExhausted
except ImportError:
    ResourceExhausted = Exception

from jinja2 import Environment, FileSystemLoader


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python project.py <linkedin_profile.csv> [--api-key <API_KEY>]")

    csv_path = sys.argv[1]
    api_key_arg = None

    if "--api-key" in sys.argv:
        try:
            api_key_arg = sys.argv[sys.argv.index("--api-key") + 1]
        except IndexError:
            sys.exit("Error: --api-key requires a value")

    if not os.path.exists(csv_path):
        sys.exit(f"Error: File '{csv_path}' not found.")

    # Prefer user-provided API key first, then environment var, then service account JSON
    api_key = api_key_arg or os.getenv("GENAI_API_KEY") or os.getenv("GOOGLE_API_KEY")

    default_key_path = os.path.join(os.path.dirname(__file__), "rita-bote-9b4d11c32cf3.json")
    if os.path.exists(default_key_path):
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = default_key_path
        print(f"Using local service account key: {default_key_path}")

    data = load_profile(csv_path)
    resume_data = parse_profile(data)

    # Ask user if they want AI improvement
    print("\n🤖 AI Resume Assistant")
    print("─" * 40)

    service_account_json = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

    if not genai:
        print("google-generativeai package is not installed. Skipping AI enhancement.")
    elif api_key:
        print("Using API key from --api-key or environment variable.")
        genai.configure(api_key=api_key)
        resume_data = improve_with_ai(resume_data)
    elif service_account_json:
        print("Using service account JSON from environment:", service_account_json)
        genai.configure()
        resume_data = improve_with_ai(resume_data)
    else:
        print("No API key and no service account configured. Skipping AI enhancement.")

    generate_resume(resume_data)
    print("\n✅ Resume generated! Open the 'Resume' folder and launch index.html")


def load_profile(filepath):
    """Load and return the first row of the CSV as a dictionary."""
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        if not rows:
            sys.exit("Error: CSV file is empty.")
        return rows[0]


def parse_profile(data):
    """Extract and clean relevant fields from LinkedIn CSV data."""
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
    """Safely extract email from CSV row."""
    return data.get("Email Address", data.get("email", ""))


def parse_websites(raw):
    """Parse LinkedIn websites field into clean URLs."""
    if not raw:
        return []
    urls = []
    for part in raw.strip("[]").split(","):
        part = part.strip()
        if part.startswith(("http://", "https://")):
            urls.append(part)
        elif ":" in part:
            url = part.split(":", 1)[1].strip()
            urls.append(url)
    return urls


def improve_with_ai(resume_data):
    """Use Gemini AI to rewrite headline and summary based on user prompts."""
    model = genai.GenerativeModel("gemini-2.5-flash")

    print("\nCurrent headline:", resume_data["headline"])
    headline_prompt = input("\nEnter prompt to rewrite headline (or press Enter to keep): ").strip()

    if headline_prompt:
        print("⏳ Rewriting headline...")
        try:
            resume_data["headline"] = rewrite_field(
                model,
                field_name="headline",
                original=resume_data["headline"],
                user_prompt=headline_prompt
            )
            print("✅ New headline:", resume_data["headline"])
        except Exception as exc:
            print("⚠️ AI headline rewrite failed:", exc)
            print("Skipping AI and using existing headline.")

    print("\nCurrent summary:\n", resume_data["summary"][:150], "...")
    summary_prompt = input("\nEnter prompt to rewrite summary (or press Enter to keep): ").strip()

    if summary_prompt:
        print("⏳ Rewriting summary...")
        try:
            resume_data["summary"] = rewrite_field(
                model,
                field_name="summary",
                original=resume_data["summary"],
                user_prompt=summary_prompt
            )
            print("✅ Summary rewritten!")
        except Exception as exc:
            print("⚠️ AI summary rewrite failed:", exc)
            print("Skipping AI and using existing summary.")

    return resume_data


def rewrite_field(model, field_name, original, user_prompt):
    """Send a field to Gemini and return the rewritten version."""
    prompt = f"""You are a professional resume writer.
Here is the original {field_name}:
\"\"\"{original}\"\"\"

The user wants you to: {user_prompt}

Rules:
- Return ONLY the rewritten {field_name}, nothing else
- No explanations, no quotes, no labels
- Keep it professional and concise
"""
    try:
        if hasattr(model, "generate"):
            response = model.generate(prompt=prompt)
        elif hasattr(model, "generate_content"):
            response = model.generate_content(prompt)
        elif hasattr(model, "generate_text"):
            response = model.generate_text(prompt)
        else:
            raise AttributeError("Unknown model generation API: no generate/generate_content/generate_text")
    except ResourceExhausted as exc:
        raise RuntimeError(
            "API quota exceeded: please check your Gemini/Google Cloud billing and rate limits, then retry. "
            "You can also skip AI mode if not needed."
        ) from exc

    # Support wrappers returning .text or .output or .candidates
    text = None
    if hasattr(response, "text") and response.text:
        text = response.text
    elif hasattr(response, "output") and response.output:
        first = response.output[0]
        text = getattr(first, "content", None) or getattr(first, "text", None)
    elif hasattr(response, "candidates") and response.candidates:
        candidate = response.candidates[0]
        text = getattr(candidate, "content", None) or getattr(candidate, "text", None)

    if not text:
        raise RuntimeError(f"AI response did not return generated text for {field_name}")

    return text.strip()


def generate_resume(resume_data):
    """Render the HTML template with resume data and save output to Resume/ folder."""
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