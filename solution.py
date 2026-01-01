import json
import re
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, Optional, List

# Fixed schema (contract)
SCHEMA_KEYS = [
    "material_name",
    "quantity",
    "unit",
    "project_name",
    "location",
    "urgency",
    "deadline"
]

VALID_URGENCY = {"low", "medium", "high"}

# Helper extraction functions
def extract_material(text: str) -> Optional[str]:
    materials = [
        "cement", "steel", "sand", "brick", "bricks",
        "bars", "rod", "rods"
    ]
    t = text.lower()
    for m in materials:
        if m in t:
            return m
    return None


def extract_quantity(text: str) -> Optional[int]:
    match = re.search(r"\b\d+\b", text)
    return int(match.group()) if match else None


def extract_unit(text: str) -> Optional[str]:
    t = text.lower()
    if "bag" in t:
        return "bags"
    if "truck" in t:
        return "truckloads"
    if "bar" in t or "rod" in t:
        return "units"
    return None


def extract_project(text: str) -> Optional[str]:
    match = re.search(r"project\s+(\w+)", text.lower())
    return match.group(1) if match else None


def extract_location(text: str) -> Optional[str]:
    locations = ["mumbai", "bangalore", "delhi", "pune"]
    t = text.lower()
    for loc in locations:
        if loc in t:
            return loc.capitalize()
    return None

def extract_location(text: str) -> Optional[str]:
    t = text.lower()

    cities = [
        "mumbai", "bangalore", "bengaluru",
        "delhi", "pune", "chennai", "hyderabad"
    ]
    for city in cities:
        if re.search(rf"\b{city}\b", t):
            return city.capitalize()
    return None

# Deterministic logic
def infer_urgency(text):
    t = text.lower()

    if "urgent" in t or "asap" in t or "immediately" in t or "today" in t:
        return "high"

    if "soon" in t or "priority" in t or "next week" in t:
        return "medium"

    return "low"

def parse_deadline(text: str) -> Optional[str]:
    t = text.lower()
    now_utc = datetime.now(timezone.utc)

    # Month-end deadlines (FIRST)
    if re.search(r"\b(april end|end of april|by april end)\b", t):
        return datetime(now_utc.year, 4, 30, tzinfo=timezone.utc).date().isoformat()

    # Relative deadlines
    if "in 7 days" in t:
        return (now_utc + timedelta(days=7)).date().isoformat()

    if "tomorrow" in t and "maybe" not in t:
        return (now_utc + timedelta(days=1)).date().isoformat()

    # Ambiguous language → null
    if any(k in t for k in ["soon", "maybe", "later", "tentative"]):
        return None

    return None


# Schema enforcement
def enforce_schema(data: Dict[str, Any]) -> Dict[str, Any]:
    clean = {key: data.get(key, None) for key in SCHEMA_KEYS}

    if clean["urgency"] not in VALID_URGENCY:
        clean["urgency"] = "low"

    return clean


# LLM 

def call_llm(text: str) -> Dict[str, Any]:
    """
    This simulates an LLM extraction.
    Replace this function with OpenAI / any model.
    """
    return {
        "material_name": extract_material(text),
        "quantity": extract_quantity(text),
        "unit": extract_unit(text),
        "project_name": extract_project(text),
        "location": extract_location(text),
        "urgency": infer_urgency(text),
        "deadline": parse_deadline(text)
    }

# Main pipeline
def process_text(text: str) -> Dict[str, Any]:
    data = call_llm(text)

    # Override with deterministic logic
    data["urgency"] = infer_urgency(text)
    data["deadline"] = parse_deadline(text)

    return enforce_schema(data)


def run_from_file(path: str) -> List[Dict[str, Any]]:
    with open(path, "r") as f:
        inputs = [line.strip() for line in f if line.strip()]

    outputs = [process_text(text) for text in inputs]

    with open("outputs.json", "w") as f:
        json.dump(outputs, f, indent=2)

    return outputs

# Entry point
if __name__ == "__main__":
    run_from_file("test_inputs.txt")
    print("Done. Output written to outputs.json")
