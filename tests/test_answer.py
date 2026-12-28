import json
import sys
from pathlib import Path


PROJECT_FOLDER = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_FOLDER / "src"))

from answer import MIN_SCORE, build_prompt


def test_prompt_contains_sources_and_citation_rule():
    chunks = [
        {
            "source": "vpn-not-connecting.md",
            "heading": "First checks",
            "text": "Check that internet works without VPN.",
            "score": 0.8,
        }
    ]

    prompt = build_prompt("VPN is not connecting", chunks)

    assert "vpn-not-connecting.md" in prompt
    assert "First checks" in prompt
    assert "Every sentence must end with a source number" in prompt
    assert "I do not know from the runbooks" in prompt


def test_min_score_is_tuned_value():
    assert MIN_SCORE == 0.64


def test_evaluation_files_have_expected_counts():
    normal_file = PROJECT_FOLDER / "data" / "evaluation_questions.json"
    hard_file = PROJECT_FOLDER / "data" / "hard_evaluation_questions.json"

    normal = json.loads(normal_file.read_text(encoding="utf-8"))
    hard = json.loads(hard_file.read_text(encoding="utf-8"))

    assert len(normal) == 50
    assert len(hard) == 24
    assert sum(1 for item in normal if item["expected_source"]) == 42
    assert sum(1 for item in hard if item["expected_source"]) == 18
