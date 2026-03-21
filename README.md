# Resume Generator

A Python-based tool that generates professional HTML resumes from LinkedIn profile CSV exports. Features optional AI-powered enhancement using Google Gemini to improve headlines and summaries.

## Features

- Parse LinkedIn profile data from CSV files
- Generate clean, responsive HTML resumes
- Optional AI enhancement for headlines and summaries using Google Gemini
- Customizable templates with CSS styling
- Support for multiple authentication methods (API key, service account)

## Installation

1. Clone or download this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage
```bash
python project.py path/to/your/profile.csv
```

### With API Key
```bash
python project.py path/to/your/profile.csv --api-key YOUR_GEMINI_API_KEY
```

### Environment Variables
Set `GENAI_API_KEY` or `GOOGLE_API_KEY` for API key authentication, or `GOOGLE_APPLICATION_CREDENTIALS` for service account JSON.

The script will prompt for AI improvement prompts if AI is configured. Press Enter to skip.

## Input Format

The CSV file should be a LinkedIn profile export containing columns like:
- First Name, Last Name
- Headline, Summary
- Email Address
- Geo Location
- Websites
- And other profile fields

See `sample/Profile.csv` for an example.

## Output

Generates files in the `Resume/` folder:
- `index.html`: The main resume page
- `style.css`: Styling for the resume

Open `Resume/index.html` in a web browser to view the generated resume.

## Requirements

- Python 3.6+
- Google Gemini API key (optional, for AI features)
- Jinja2 for templating
- google-generativeai library

## Configuration

- Templates are in the `template/` folder
- Modify `resume.html` and `style.css` to customize the output design
- AI prompts are entered interactively during generation

## Testing

Run tests with:
```bash
python -m pytest test_project.py
```

## License

This project is open source. Please check for any licensing restrictions on dependencies.