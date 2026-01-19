import random
from skill_tree import (
    SKILL_QUESTION_TREE,
    KEYWORDS,
    FILLER_WORDS,
    INTERVIEWER_TRANSITIONS,
    SKILL_SYNONYMS
)

# ---------------- BASIC HELPERS ----------------

def normalize(text: str):
    return text.lower().replace("_", " ").strip()


# ---------------- TOPIC NORMALIZATION ----------------

TOPIC_MAP = {
    "object oriented": "oops",
    "oops": "oops",
    "oop": "oops",
    "encapsulation": "encapsulation",
    "inheritance": "inheritance",
    "polymorphism": "polymorphism",
    "abstraction": "abstraction"
}

def normalize_topic(topic: str):
    return TOPIC_MAP.get(topic, topic)


# ---------------- COMMUNICATION ANALYSIS ----------------

def count_filler_words(answer: str):
    answer = answer.lower()
    return sum(answer.count(f) for f in FILLER_WORDS)


# ---------------- TOPIC & SKILL DETECTION ----------------

def detect_topics(answer: str):
    answer = answer.lower()
    return [k for k in KEYWORDS if k in answer]


def detect_primary_skill(answer: str):
    answer = answer.lower()
    for skill, aliases in SKILL_SYNONYMS.items():
        for word in aliases:
            if word in answer:
                return skill
    return None


def extract_skills_from_intro(answer: str):
    answer = answer.lower()
    found = []

    for skill, aliases in SKILL_SYNONYMS.items():
        for word in aliases:
            if word in answer:
                found.append(skill)

    return list(set(found))


# ---------------- QUESTION SELECTION ----------------

def _extract_questions(node, asked):
    if isinstance(node, list):
        for q in node:
            if q not in asked:
                return q

    elif isinstance(node, dict):
        for value in node.values():
            q = _extract_questions(value, asked)
            if q:
                return q

    return None


def _extract_deep_by_topic(node, topic, asked):
    if isinstance(node, dict):
        for key, value in node.items():
            if normalize(key) == normalize(topic):

                # 🔥 FIRST: check "questions" key (OOPS entry point)
                if isinstance(value, dict) and "questions" in value:
                    q = _extract_questions(value["questions"], asked)
                    if q:
                        return q

                # 🔥 THEN: go deeper
                return _extract_questions(value, asked)

            q = _extract_deep_by_topic(value, topic, asked)
            if q:
                return q

    return None


def get_next_question(skill, topics, asked):
    tree = SKILL_QUESTION_TREE.get(skill, {})

    # 🔥 Topic-based deep dive
    for topic in topics:
        topic = normalize_topic(topic)
        q = _extract_deep_by_topic(tree, topic, asked)
        if q:
            return q

    # 🔁 Fallback traversal
    return _extract_questions(tree, asked)


def get_next_skill(current_skill, completed_skills):
    for skill in SKILL_QUESTION_TREE.keys():
        if skill not in completed_skills:
            return skill
    return None


# ---------------- HUMAN-LIKE QUESTION ----------------

def make_human_question(question: str):
    prefix = random.choice(INTERVIEWER_TRANSITIONS)
    return f"{prefix} {question}"
