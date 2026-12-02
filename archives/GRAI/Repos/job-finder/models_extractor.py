# ponytail: replaced pydantic BaseModel with stdlib dataclass; simplified JSON parsing
import json
from dataclasses import dataclass, field

from ponytail.models_base import OllamaClient


@dataclass
class JobPosting:
    title: str = ""
    company: str = ""
    location: str = ""
    salary_min: float | None = None
    salary_max: float | None = None
    required_skills: list[str] = field(default_factory=list)
    seniority: str = ""
    employment_type: str = ""


EXTRACTION_PROMPT = """Extract the following fields from this job posting. Return ONLY valid JSON with no additional text.

Fields to extract:
- title: job title
- company: company name
- location: job location
- salary_min: minimum salary (number, or null if not specified)
- salary_max: maximum salary (number, or null if not specified)
- required_skills: list of required skills/proficiencies
- seniority: seniority level (junior/mid/senior/lead, or empty string)
- employment_type: employment type (full-time/part-time/contract, or empty string)

Job posting:
{text}

JSON:"""


def _parse_response(raw: str) -> JobPosting:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]
        if "```" in cleaned:
            cleaned = cleaned.rsplit("```", 1)[0]
    cleaned = cleaned.strip()
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        return JobPosting()
    return JobPosting(**{k: v for k, v in data.items() if k in JobPosting.__dataclass_fields__})


def extract_job_posting(text: str, client: OllamaClient, model: str = "phi3", temperature_first: float = 0.3, temperature_retry: float = 0.7) -> JobPosting:
    prompt = EXTRACTION_PROMPT.format(text=text.strip())
    for temp in (temperature_first, temperature_retry):
        try:
            raw = client.generate(prompt=prompt, model=model, temperature=temp, max_tokens=1024)
            return _parse_response(raw)
        except Exception:
            continue
    return JobPosting()


if __name__ == "__main__":
    jp = JobPosting()
    assert jp.title == ""
    assert jp.required_skills == []
    jp2 = JobPosting(title="Engineer", salary_min=50000)
    assert jp2.title == "Engineer"
    assert jp2.salary_min == 50000
    parsed = _parse_response(json.dumps({"title": "Dev", "company": "Acme"}))
    assert parsed.title == "Dev"
    assert parsed.company == "Acme"
    parsed2 = _parse_response("```json\n{\"title\": \"Dev\"}\n```")
    assert parsed2.title == "Dev"
    parsed3 = _parse_response("not json")
    assert parsed3.title == ""
    print("models_extractor.py: ok")
