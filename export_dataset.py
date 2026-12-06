"""
Run once to export the knowledge base to dataset.csv
Usage: python export_dataset.py
"""
import csv
from data import faq_data, departments

rows = []

# FAQ entries
for item in faq_data:
    # Infer category from keywords
    q = item["question"].lower()
    a = item["answer"].lower()
    if any(w in q+a for w in ["admission", "apply", "merit", "entry test"]):
        cat = "Admissions"
    elif any(w in q+a for w in ["fee", "scholarship", "installment", "tuition"]):
        cat = "Fee & Finance"
    elif any(w in q+a for w in ["exam", "attendance", "grade", "transcript", "recheck"]):
        cat = "Exams & Academics"
    elif any(w in q+a for w in ["hostel", "curfew", "accommodation"]):
        cat = "Hostel"
    elif any(w in q+a for w in ["library", "borrow", "book"]):
        cat = "Library"
    elif any(w in q+a for w in ["transport", "bus", "route"]):
        cat = "Transport"
    elif any(w in q+a for w in ["portal", "password", "wifi", "wi-fi"]):
        cat = "IT & Portal"
    elif any(w in q+a for w in ["cafeteria", "medical", "gym", "sport", "facilit"]):
        cat = "Campus Facilities"
    else:
        cat = "General"

    rows.append({
        "id": len(rows) + 1,
        "category": cat,
        "source": "FAQ",
        "question": item["question"],
        "answer": item["answer"],
    })

# Department structured data as rows
for d in departments:
    rows.append({
        "id": len(rows) + 1,
        "category": "Departments",
        "source": "Structured KB",
        "question": f"Tell me about {d['name']} department",
        "answer": (f"{d['name']} ({d['code']}) — {d['students']} students, {d['faculty']} faculty. "
                   f"Located in {d['building']}. Chair: {d['chairperson']}. "
                   f"Programs: {', '.join(d['programs'])}. Labs: {', '.join(d['labs'])}. "
                   f"Min transfer CGPA: {d['min_cgpa_transfer']}. {d['notable']}"),
    })

with open("dataset.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["id", "category", "source", "question", "answer"])
    writer.writeheader()
    writer.writerows(rows)

print(f"Exported {len(rows)} records to dataset.csv")

# Print summary
from collections import Counter
cats = Counter(r["category"] for r in rows)
print("\nDataset Summary:")
for cat, count in sorted(cats.items()):
    print(f"  {cat:25s}: {count} records")