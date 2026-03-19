"""NLP Engine: Extracts BPMN elements from raw process text using spaCy + Gemini API."""
import os
import json
import re
from typing import List
from loguru import logger

import spacy
import google.generativeai as genai

from models import BPMNElement, BPMNStructure

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    logger.warning("spaCy model not found. Run: python -m spacy download en_core_web_sm")
    nlp = None

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY", ""))


GEMINI_EXTRACTION_PROMPT = """
You are an expert BPMN 2.0 process analyst specializing in ITSM processes.

Given the following process description, extract a structured BPMN model.
Return ONLY valid JSON — no markdown, no explanation.

Process Description:
\"\"\"{text}\"\"\"

Extract and return JSON in this EXACT format:
{{
  "elements": [
    {{"id": "start_1", "type": "StartEvent", "name": "Process Start", "source": null, "target": null, "condition": null}},
    {{"id": "task_1", "type": "UserTask", "name": "<task name>", "source": null, "target": null, "condition": null}},
    {{"id": "gw_1", "type": "ExclusiveGateway", "name": "<decision question>", "source": null, "target": null, "condition": null}},
    {{"id": "flow_1", "type": "SequenceFlow", "name": "", "source": "<source_id>", "target": "<target_id>", "condition": "<condition or null>"}},
    {{"id": "end_1", "type": "EndEvent", "name": "Process End", "source": null, "target": null, "condition": null}}
  ]
}}

Rules:
- Always start with a StartEvent and end with one or more EndEvents.
- Use ExclusiveGateway for conditional branches (if/else, yes/no decisions).
- Every element must be connected via SequenceFlow elements.
- Task names must be concise action phrases (verb + noun).
- ID format: start_N, task_N, gw_N, flow_N, end_N.
"""


def extract_with_gemini(text: str) -> List[BPMNElement]:
    """Use Gemini to extract structured BPMN elements from process text."""
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        prompt = GEMINI_EXTRACTION_PROMPT.format(text=text)
        response = model.generate_content(prompt)
        raw = response.text.strip()

        # Strip markdown code fences if present
        raw = re.sub(r"^```json\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        data = json.loads(raw)
        elements = [BPMNElement(**el) for el in data["elements"]]
        logger.info(f"Gemini extracted {len(elements)} BPMN elements.")
        return elements
    except Exception as e:
        logger.error(f"Gemini extraction failed: {e}")
        return _fallback_spacy_extraction(text)


def _fallback_spacy_extraction(text: str) -> List[BPMNElement]:
    """Fallback: use spaCy to extract basic tasks if Gemini fails."""
    if not nlp:
        return []
    
    doc = nlp(text)
    elements = [
        BPMNElement(id="start_1", type="StartEvent", name="Process Start")
    ]
    task_count = 1
    for sent in doc.sents:
        for token in sent:
            if token.pos_ == "VERB" and token.dep_ in ["ROOT", "conj"]:
                task_id = f"task_{task_count}"
                elements.append(BPMNElement(
                    id=task_id,
                    type="UserTask",
                    name=f"{token.lemma_.capitalize()} {' '.join([c.text for c in token.children if c.dep_ in ['dobj','nsubj']])}".strip()
                ))
                task_count += 1

    elements.append(BPMNElement(id=f"end_1", type="EndEvent", name="Process End"))
    logger.info(f"spaCy fallback extracted {len(elements)} elements.")
    return elements


def analyze_process_text(text: str, process_name: str = "ITSM Process") -> BPMNStructure:
    """Main entry point: returns a full BPMNStructure from raw text."""
    elements = extract_with_gemini(text)
    return BPMNStructure(process_name=process_name, elements=elements)
