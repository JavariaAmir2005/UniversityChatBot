import json
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix, accuracy_score
from chatbot import UniversityChatbot

# ── Test Set ──────────────────────────────────────────────────────────────────
# Each tuple: (question, expected_category, keyword_that_must_appear_in_answer)
test_cases = [
    # admissions
    ("How do I apply for admission?",            "admissions",  "apply"),
    ("What is the last date for admission?",     "admissions",  "august"),
    ("What are the merit criteria?",             "admissions",  "merit"),
    ("Is there an entry test at IUT?",           "admissions",  "entry test"),
    ("What programs does IUT offer?",            "admissions",  "programs"),

    # fee
    ("What is the fee structure?",               "fee",         "semester"),
    ("Are there any scholarships available?",    "fee",         "scholarship"),
    ("Can I pay fee in installments?",           "fee",         "installment"),
    ("What is the fee payment deadline?",        "fee",         "deadline"),

    # exams
    ("When are the final exams?",                "exams",       "january"),
    ("What is the attendance requirement?",      "exams",       "75"),
    ("What is the grading system at IUT?",       "exams",       "gpa"),
    ("How do I apply for re-checking?",          "exams",       "re-check"),
    ("How do I get my transcript?",              "exams",       "transcript"),

    # hostel
    ("Is hostel available at IUT?",              "hostel",      "hostel"),
    ("What is the hostel fee?",                  "hostel",      "12,000"),
    ("What are the hostel rules?",               "hostel",      "curfew"),

    # library
    ("What are the library timings?",            "library",     "library"),
    ("How many books can I borrow?",             "library",     "books"),
    ("Does the library have digital resources?", "library",     "hec"),

    # transport
    ("Is transport available?",                  "transport",   "transport"),
    ("How do I register for transport?",         "transport",   "transport"),

    # facilities
    ("What facilities are available on campus?", "facilities",  "cafeteria"),
    ("Is there a medical facility on campus?",   "facilities",  "medical"),
    ("Where is the cafeteria?",                  "facilities",  "cafeteria"),

    # portal
    ("How do I access the student portal?",      "portal",      "portal"),
    ("I forgot my portal password",              "portal",      "password"),
    ("Is Wi-Fi available on campus?",            "portal",      "wi-fi"),

    # departments
    ("What are the most popular departments?",   "departments", "computer science"),
    ("How many students are in CS department?",  "departments", "1240"),
    ("What labs does Electrical Engineering have?", "departments", "electronics lab"),
    ("Who is the chairperson of BBA?",           "departments", "sana rizvi"),
    ("What CGPA is required for Software Engineering?", "departments", "2.5"),

    # general
    ("How do I get a student ID?",               "general",     "student id"),
    ("Where is IUT located?",                    "general",     "islamabad"),
    ("How do I register a complaint?",           "general",     "complaint"),
    ("What are the office hours?",               "general",     "9 am"),
    ("Are there student clubs?",                 "general",     "societ"),
]

CATEGORIES = ["admissions","fee","exams","hostel","library",
              "transport","facilities","portal","departments","general"]

def run_evaluation():
    print("=" * 60)
    print("  IUT Help Desk Chatbot — Evaluation")
    print("=" * 60)

    # Clear cache so we get fresh answers
    if os.path.exists("cache.json"):
        os.remove("cache.json")

    bot = UniversityChatbot()
    y_true, y_pred = [], []

    for question, expected_cat, keyword in test_cases:
        response = bot.get_response(question).lower()
        # A response is correct if the expected keyword appears in it
        correct = keyword.lower() in response
        predicted_cat = expected_cat if correct else "general"
        y_true.append(expected_cat)
        y_pred.append(predicted_cat)
        status = "✓" if correct else "✗"
        print(f"  {status}  [{expected_cat:12s}]  {question[:50]}")
        if not correct:
            print(f"           Expected keyword '{keyword}' not found in response.")
            print(f"           Response: {response[:80]}...")

    accuracy = accuracy_score(y_true, y_pred)
    correct_count = sum(1 for t, p in zip(y_true, y_pred) if t == p)

    print(f"\n{'=' * 60}")
    print(f"  Total   : {len(test_cases)}")
    print(f"  Correct : {correct_count}")
    print(f"  Accuracy: {accuracy * 100:.1f}%")
    print(f"{'=' * 60}\n")

    # Per-category accuracy
    cat_correct = {c: 0 for c in CATEGORIES}
    cat_total   = {c: 0 for c in CATEGORIES}
    for t, p in zip(y_true, y_pred):
        cat_total[t] += 1
        if t == p:
            cat_correct[t] += 1
    cat_acc = {c: (cat_correct[c] / cat_total[c] * 100 if cat_total[c] else 0) for c in CATEGORIES}

    # ── Plots ─────────────────────────────────────────────────────────────
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    fig.patch.set_facecolor("#1c1410")

    # Bar chart
    ax1 = axes[0]
    ax1.set_facecolor("#2b1c12")
    colors = ["#a0622a" if cat_acc[c] >= 80 else "#7a4a28" if cat_acc[c] >= 50 else "#4a2e18"
              for c in CATEGORIES]
    bars = ax1.bar(CATEGORIES, [cat_acc[c] for c in CATEGORIES],
                   color=colors, edgecolor="#5c3317", linewidth=0.8)
    ax1.set_ylim(0, 115)
    ax1.set_ylabel("Accuracy (%)", color="#e8d5bc", fontsize=11)
    ax1.set_title("Per-Category Accuracy", color="#f5e6d0", fontsize=13, fontweight="bold", pad=12)
    ax1.tick_params(colors="#c4a882", labelsize=8)
    ax1.set_xticklabels(CATEGORIES, rotation=35, ha="right", color="#c4a882")
    for spine in ax1.spines.values():
        spine.set_edgecolor("#5c3317")
    for bar, cat in zip(bars, CATEGORIES):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2,
                 f"{cat_acc[cat]:.0f}%", ha="center", va="bottom",
                 color="#f5e6d0", fontsize=8, fontweight="bold")
    ax1.axhline(y=accuracy * 100, color="#d4a574", linestyle="--", linewidth=1.2,
                label=f"Overall {accuracy*100:.1f}%")
    ax1.legend(facecolor="#2b1c12", edgecolor="#5c3317", labelcolor="#f5e6d0", fontsize=9)

    # Confusion matrix
    ax2 = axes[1]
    ax2.set_facecolor("#2b1c12")
    cm = confusion_matrix(y_true, y_pred, labels=CATEGORIES)
    im = ax2.imshow(cm, cmap="YlOrBr", aspect="auto")
    ax2.set_xticks(range(len(CATEGORIES)))
    ax2.set_yticks(range(len(CATEGORIES)))
    ax2.set_xticklabels(CATEGORIES, rotation=45, ha="right", color="#c4a882", fontsize=7.5)
    ax2.set_yticklabels(CATEGORIES, color="#c4a882", fontsize=7.5)
    ax2.set_title("Confusion Matrix", color="#f5e6d0", fontsize=13, fontweight="bold", pad=12)
    ax2.set_xlabel("Predicted", color="#c4a882", fontsize=10)
    ax2.set_ylabel("Actual", color="#c4a882", fontsize=10)
    for i in range(len(CATEGORIES)):
        for j in range(len(CATEGORIES)):
            val = cm[i, j]
            if val > 0:
                ax2.text(j, i, str(val), ha="center", va="center",
                         color="white" if val > 1 else "#e8d5bc", fontsize=9, fontweight="bold")
    plt.colorbar(im, ax=ax2).ax.yaxis.set_tick_params(color="#c4a882")

    fig.suptitle(
        f"IUT Help Desk Chatbot — Evaluation  |  Overall Accuracy: {accuracy*100:.1f}%  |  {correct_count}/{len(test_cases)} Correct",
        color="#f5e6d0", fontsize=12, fontweight="bold", y=1.01
    )
    plt.tight_layout()
    plt.savefig("evaluation_results.png", dpi=150, bbox_inches="tight",
                facecolor="#1c1410", edgecolor="none")
    print("  Saved: evaluation_results.png")

    report = {
        "total": len(test_cases),
        "correct": correct_count,
        "accuracy_percent": round(accuracy * 100, 2),
        "per_category": {c: {"correct": cat_correct[c], "total": cat_total[c],
                             "accuracy_percent": round(cat_acc[c], 1)} for c in CATEGORIES},
    }
    with open("evaluation_report.json", "w") as f:
        json.dump(report, f, indent=2)
    print("  Saved: evaluation_report.json\n")

if __name__ == "__main__":
    run_evaluation()