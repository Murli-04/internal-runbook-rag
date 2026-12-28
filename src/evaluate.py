import json
import re
import sys
import time
from pathlib import Path

from search import search_runbooks


# This file is in src/, so the project folder is one level up.
PROJECT_FOLDER = Path(__file__).parent.parent
QUESTIONS_FILE = PROJECT_FOLDER / "data" / "evaluation_questions.json"
HARD_QUESTIONS_FILE = PROJECT_FOLDER / "data" / "hard_evaluation_questions.json"
RESULTS_FILE = PROJECT_FOLDER / "evaluation_results.md"
HARD_RESULTS_FILE = PROJECT_FOLDER / "hard_evaluation_results.md"


def load_questions(hard=False):
    """Read normal or hard evaluation questions from the data folder."""
    file_path = HARD_QUESTIONS_FILE if hard else QUESTIONS_FILE
    with open(file_path, encoding="utf-8") as file:
        return json.load(file)


def check_retrieval(questions):
    """Check only the search part. This is fast, no Llama answers."""
    answerable = [q for q in questions if q["expected_source"]]
    no_answer = [q for q in questions if not q["expected_source"]]

    top1_correct = 0
    top4_correct = 0
    heading_correct = 0
    search_times = []
    failures = []
    answerable_top_scores = []
    no_answer_top_scores = []

    for item in questions:
        start = time.time()
        chunks = search_runbooks(item["question"], top_k=4)
        search_times.append(time.time() - start)

        if not chunks:
            failures.append(item["question"] + " -> no chunks found")
            continue

        top_score = chunks[0]["score"]

        if not item["expected_source"]:
            # No-answer question: we only record the best score.
            # Later we use these scores to choose MIN_SCORE.
            no_answer_top_scores.append(top_score)
            continue

        answerable_top_scores.append(top_score)
        sources = [chunk["source"] for chunk in chunks]

        if sources[0] == item["expected_source"]:
            top1_correct = top1_correct + 1
        else:
            failures.append(
                item["question"]
                + " -> expected "
                + item["expected_source"]
                + ", got "
                + sources[0]
            )

        if item["expected_source"] in sources:
            top4_correct = top4_correct + 1

        if chunks[0]["heading"] == item["expected_heading"]:
            heading_correct = heading_correct + 1

    total = len(answerable)
    result = {
        "total_questions": len(questions),
        "answerable": total,
        "no_answer": len(no_answer),
        "top1_percent": round(top1_correct / total * 100, 1),
        "top4_percent": round(top4_correct / total * 100, 1),
        "heading_percent": round(heading_correct / total * 100, 1),
        "average_search_time": round(sum(search_times) / len(search_times), 2),
        "lowest_answerable_top_score": round(min(answerable_top_scores), 4),
        "highest_no_answer_top_score": round(max(no_answer_top_scores), 4),
        "failures": failures,
    }
    return result


def check_answers(questions):
    """Check full answers with Llama. This is slow, about 5 to 10 minutes."""
    # Import here so retrieval-only mode does not need the answer part.
    from answer import answer_question

    answerable = [q for q in questions if q["expected_source"]]
    no_answer = [q for q in questions if not q["expected_source"]]

    citation_count = 0
    keyword_hits = 0
    keyword_total = 0
    no_answer_correct = 0
    total_times = []

    for index, item in enumerate(questions, start=1):
        print(f"Answering {index}/{len(questions)}: {item['question']}")
        result = answer_question(item["question"])
        answer = result["answer"]
        total_times.append(result["total_time"])

        if not item["expected_source"]:
            if "I do not know from the runbooks" in answer:
                no_answer_correct = no_answer_correct + 1
            continue

        if re.search(r"\[\d+\]", answer):
            citation_count = citation_count + 1

        for keyword in item["keywords"]:
            keyword_total = keyword_total + 1
            if keyword.lower() in answer.lower():
                keyword_hits = keyword_hits + 1

    return {
        "citation_percent": round(citation_count / len(answerable) * 100, 1),
        "keyword_percent": round(keyword_hits / keyword_total * 100, 1),
        "no_answer_percent": round(no_answer_correct / len(no_answer) * 100, 1),
        "average_total_time": round(sum(total_times) / len(total_times), 2),
    }


def save_results(retrieval, answers, hard=False):
    """Save a simple markdown report for the README and resume numbers."""
    lines = []
    lines.append("# Hard Evaluation Results" if hard else "# Evaluation Results")
    lines.append("")
    lines.append(f"- Total questions: {retrieval['total_questions']}")
    lines.append(f"- Answerable questions: {retrieval['answerable']}")
    lines.append(f"- No-answer questions: {retrieval['no_answer']}")
    lines.append(f"- Top-1 source accuracy: {retrieval['top1_percent']}%")
    lines.append(f"- Top-4 source accuracy: {retrieval['top4_percent']}%")
    lines.append(f"- Top-1 heading accuracy: {retrieval['heading_percent']}%")
    lines.append(f"- Average search time: {retrieval['average_search_time']} seconds")
    lines.append(
        "- Lowest top score for answerable questions: "
        + str(retrieval["lowest_answerable_top_score"])
    )
    lines.append(
        "- Highest top score for no-answer questions: "
        + str(retrieval["highest_no_answer_top_score"])
    )

    if answers:
        lines.append(f"- Answers with citations: {answers['citation_percent']}%")
        lines.append(f"- Keyword match: {answers['keyword_percent']}%")
        lines.append(f"- No-answer accuracy: {answers['no_answer_percent']}%")
        lines.append(
            f"- Average total answer time: {answers['average_total_time']} seconds"
        )

    lines.append("")
    lines.append("## Retrieval failures")
    lines.append("")
    if retrieval["failures"]:
        for failure in retrieval["failures"]:
            lines.append("- " + failure)
    else:
        lines.append("- No retrieval failures.")

    results_file = HARD_RESULTS_FILE if hard else RESULTS_FILE
    results_file.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    hard = "--hard" in sys.argv
    questions = load_questions(hard=hard)

    print("Step 1: checking search only (fast)...")
    retrieval = check_retrieval(questions)
    print(f"Top-1 source accuracy: {retrieval['top1_percent']}%")
    print(f"Top-4 source accuracy: {retrieval['top4_percent']}%")
    print(f"Top-1 heading accuracy: {retrieval['heading_percent']}%")
    print(f"Average search time: {retrieval['average_search_time']} seconds")
    print(
        "Lowest answerable top score: "
        + str(retrieval["lowest_answerable_top_score"])
    )
    print(
        "Highest no-answer top score: "
        + str(retrieval["highest_no_answer_top_score"])
    )

    answers = None
    if "--answers" in sys.argv:
        print("\nStep 2: checking full Llama answers (slow)...")
        answers = check_answers(questions)
        print(f"Answers with citations: {answers['citation_percent']}%")
        print(f"Keyword match: {answers['keyword_percent']}%")
        print(f"No-answer accuracy: {answers['no_answer_percent']}%")
        print(f"Average total answer time: {answers['average_total_time']} seconds")
    else:
        print("\nSearch check done. For full answers run:")
        if hard:
            print("python src\\evaluate.py --hard --answers")
        else:
            print("python src\\evaluate.py --answers")

    save_results(retrieval, answers, hard=hard)
    if hard:
        print("\nSaved report: hard_evaluation_results.md")
    else:
        print("\nSaved report: evaluation_results.md")
