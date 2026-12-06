import json
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from data import faq_data, departments

CACHE_FILE = "cache.json"

def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r") as f:
            return json.load(f)
    return {}

def save_cache(cache):
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f, indent=2)

def normalize(text):
    return text.lower().strip()

def to_html(text):
    """Convert markdown bold/italic to HTML for chat bubble display."""
    import re as _re
    text = _re.sub(r'[*][*](.+?)[*][*]', r'<strong>\1</strong>', text)
    text = _re.sub(r'[*]([^*]+?)[*]', r'<em>\1</em>', text)
    text = text.replace('\n', '<br>')
    return text




def find_mentioned_department(text):
    import re
    # Remove punctuation and normalize to space-padded for clean matching
    clean = " " + re.sub(r"[^a-z0-9 ]", " ", text.lower()) + " "
    aliases = [
        (["computer science", " cs "], "Computer Science"),
        (["software engineering", " se "], "Software Engineering"),
        (["electrical engineering", " ee "], "Electrical Engineering"),
        (["mechanical engineering", " me "], "Mechanical Engineering"),
        (["business administration", " bba "], "Business Administration"),
        (["mathematics", " math "], "Mathematics"),
        (["social sciences", "social science", " ss "], "Social Sciences"),
    ]
    for keywords, dept_name in aliases:
        if any(kw in clean for kw in keywords):
            for d in departments:
                if d["name"] == dept_name:
                    return d
    return None

# Keywords that MUST be present for department handler to trigger
DEPT_TRIGGER_PHRASES = [
    "department", "departments", "most popular", "biggest department",
    "largest department", "most students", "top department",
    "how many students", "student count", "students in",
    "enrolled in", "enrollment",
    "faculty in", "professors in", "teachers in",
    "how many faculty", "how many professors", "how many teachers",
    "building of", "block of", "located in iut", 
    "which block", "which building", "where is the electrical", "where is the computer", "where is the software", "where is the mechanical", "where is the business", "where is the mathematics", "where is the social",
    "labs in", "labs of", "what labs", "laboratory",
    "chairperson", "head of", "hod of", "who leads", "who heads", "who is the chair",
    "programs in", "degrees in", "courses in", "what programs", "what degrees",
    "cgpa required", "cgpa is required", "what cgpa", "minimum cgpa", "cgpa for", "transfer cgpa", "cgpa is required", "buses", "bus routes",
    "list of departments", "all departments",
]

def is_department_query(text):
    t = text.lower()
    return any(phrase in t for phrase in DEPT_TRIGGER_PHRASES)

def handle_department_query(user_input: str):
    text = user_input.lower()
    specific_dept = find_mentioned_department(user_input)

    if any(w in text for w in ["how many students", "student count", "students in", "enrolled in", "enrollment"]):
        if specific_dept:
            return (f"**{specific_dept['name']}** currently has **{specific_dept['students']} enrolled students**. "
                    f"Located in {specific_dept['building']}, chaired by {specific_dept['chairperson']}.")
        ranked = sorted(departments, key=lambda d: d["students"], reverse=True)
        lines = ["Student enrollment by department at IUT:\n"]
        for i, d in enumerate(ranked, 1):
            lines.append(f"{i}. **{d['name']}** — {d['students']} students")
        return "\n".join(lines)

    if any(w in text for w in ["popular", "biggest", "largest", "most students", "top department"]):
        ranked = sorted(departments, key=lambda d: d["students"], reverse=True)
        lines = ["IUT departments ranked by enrollment:\n"]
        for i, d in enumerate(ranked, 1):
            lines.append(f"{i}. **{d['name']}** — {d['students']} students")
        lines.append("\n**Computer Science** and **Business Administration** are the most popular.")
        return "\n".join(lines)

    if any(w in text for w in ["cgpa required", "cgpa is required", "what cgpa", "minimum cgpa", "cgpa for", "transfer cgpa"]):
        if specific_dept:
            return (f"Minimum CGPA required for transfer into **{specific_dept['name']}** is "
                    f"**{specific_dept['min_cgpa_transfer']}**.")
        lines = ["Minimum CGPA for departmental transfer at IUT:\n"]
        for d in departments:
            lines.append(f"• **{d['name']}**: {d['min_cgpa_transfer']} CGPA")
        return "\n".join(lines)

    if any(w in text for w in ["faculty in", "professors in", "teachers in", "how many faculty",
                                "how many professors", "how many teachers"]):
        if specific_dept:
            return (f"**{specific_dept['name']}** has **{specific_dept['faculty']} faculty members**. "
                    f"Chairperson: {specific_dept['chairperson']}. Located in {specific_dept['building']}.")
        lines = ["Faculty count by department at IUT:\n"]
        for d in sorted(departments, key=lambda d: d["faculty"], reverse=True):
            lines.append(f"• **{d['name']}**: {d['faculty']} faculty — Chair: {d['chairperson']}")
        return "\n".join(lines)

    if any(w in text for w in ["building of", "block of", "which block", "which building", "where is the electrical", "where is the computer", "where is the software", "where is the mechanical", "where is the business", "where is the mathematics", "where is the social",
                                 "located in"]):
        if specific_dept:
            return (f"**{specific_dept['name']}** is located in **{specific_dept['building']}**. "
                    f"Chairperson: {specific_dept['chairperson']}.")
        lines = ["Department locations at IUT:\n"]
        for d in departments:
            lines.append(f"• **{d['name']}** ({d['code']}) — {d['building']}")
        return "\n".join(lines)

    if any(w in text for w in ["labs in", "labs of", "what labs", "laboratory"]):
        if specific_dept:
            return (f"**{specific_dept['name']}** has: **{', '.join(specific_dept['labs'])}**.")
        lines = ["Labs by department at IUT:\n"]
        for d in departments:
            lines.append(f"• **{d['name']}**: {', '.join(d['labs'])}")
        return "\n".join(lines)

    if any(w in text for w in ["chairperson", "head of", "hod of", "who leads", "who heads", "who is the chair"]):
        if specific_dept:
            return (f"The Chairperson of **{specific_dept['name']}** is **{specific_dept['chairperson']}**.")
        lines = ["Department Chairpersons at IUT:\n"]
        for d in departments:
            lines.append(f"• **{d['name']}**: {d['chairperson']}")
        return "\n".join(lines)

    if any(w in text for w in ["programs in", "degrees in", "courses in", "what programs", "what degrees"]):
        if specific_dept:
            return (f"**{specific_dept['name']}** offers: **{', '.join(specific_dept['programs'])}**. "
                    f"{specific_dept['notable']}")
        lines = ["Programs offered at IUT:\n"]
        for d in departments:
            lines.append(f"• **{d['name']}**: {', '.join(d['programs'])}")
        return "\n".join(lines)

    if any(w in text for w in ["list of departments", "all departments", "departments"]):
        if specific_dept:
            d = specific_dept
            return (f"**{d['name']}** ({d['code']})\n"
                    f"• Students: {d['students']}\n• Faculty: {d['faculty']}\n"
                    f"• Building: {d['building']}\n• Chairperson: {d['chairperson']}\n"
                    f"• Programs: {', '.join(d['programs'])}\n• Labs: {', '.join(d['labs'])}\n"
                    f"• Note: {d['notable']}")
        lines = ["IUT has 7 departments:\n"]
        for d in departments:
            lines.append(f"• **{d['name']}** ({d['code']}) — {d['notable']}")
        return "\n".join(lines)

    return None


class UniversityChatbot:
    def __init__(self):
        self.cache = load_cache()
        self.questions = [item["question"] for item in faq_data]
        self.answers = [item["answer"] for item in faq_data]
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.question_vectors = self.vectorizer.fit_transform(self.questions)

    def get_response(self, user_input: str, threshold: float = 0.15) -> str:
        key = normalize(user_input)

        if key in self.cache:
            return self.cache[key]

        # Only trigger department handler if query clearly is about departments
        if is_department_query(user_input):
            dept_answer = handle_department_query(user_input)
            if dept_answer:
                self.cache[key] = dept_answer
                save_cache(self.cache)
                return dept_answer

        # TF-IDF on FAQ
        user_vector = self.vectorizer.transform([user_input])
        similarities = cosine_similarity(user_vector, self.question_vectors).flatten()
        best_idx = np.argmax(similarities)
        best_score = similarities[best_idx]

        if best_score < threshold:
            return ("I'm sorry, I couldn't find an answer to that. "
                    "Please visit the Help Desk at Admin Block, Room 101, "
                    "call 051-1234567, or email helpdesk@ilmut.edu.pk.")

        answer = self.answers[best_idx]
        self.cache[key] = answer
        save_cache(self.cache)
        return answer