


import os
import json
import shutil

from docx import Document
from dotenv import load_dotenv
from google import genai

load_dotenv()




def extract_resume_text():
    document = Document("resume_editable.docx")

    paragraphs = [
        p.text.strip()
        for p in document.paragraphs
        if p.text.strip()
    ]

    tables = []

    for table in document.tables:
        for row in table.rows:
            row_text = " | ".join(
                cell.text.strip() for cell in row.cells
            )

            if row_text.strip():
                tables.append(row_text)

    return "\n".join(paragraphs + tables)




def customize_resume(job_description):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env")

    resume_text = extract_resume_text()

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a professional resume editor.

Customize the resume for the given job description.

STRICT RULES:

1. Do not invent skills, qualifications, experience or projects.
2. Use facts from the original resume and the project information below.
3. Do not add technologies just because they appear in the job description.
4. Keep the content professional, clear and truthful.
5. Return valid JSON only.
6. Use exactly these keys:
   rewritten_summary
   rewritten_paragraphs
   rewritten_skills

PROJECT INFORMATION:

Project 1: Library Management System
- Database-driven library management application.
- Library records management.
- Backend functionality and database integration.
- Frontend and backend modules.

Project 2: PCOD Health Tracker
- Built using Flask and SQLite.
- User authentication.
- PCOD symptom and mood tracking.
- Menstrual cycle prediction.
- Fertility window prediction.
- Health alerts.

Project 3: TransitOps
- Transport management solution developed during
  Odoo Hackathon 2026.
- Frontend interfaces and dashboard design.
- Roles: Fleet Manager, Driver, Safety Officer,
  and Financial Analyst.
- Preserve only technologies actually used in this project.

PROJECT RULES:

1. Keep project technologies separate.
2. Never transfer technologies from one project to another.
3. Keep the three projects in their original order.
4. Return exactly TEN project paragraphs:
   - Library Management System: 3 paragraphs
   - PCOD Health Tracker: 4 paragraphs
   - TransitOps: 3 paragraphs

5. Each paragraph must correspond to one existing
   project description in the original resume.

6. Keep the original project facts and technologies.
   Do not repeat the same description unnecessarily.

SUMMARY RULES:

- Keep the candidate's actual education and experience.
- Do not change the target job title to a different role.
- Do not claim professional experience that is not present.

SKILLS RULES:

- Return only skills supported by the original resume.
- Return skills as a JSON array of strings.

OUTPUT FORMAT:

{{
    "rewritten_summary": "Customized professional summary",
    "rewritten_paragraphs": [
      "Library paragraph 1",
      "Library paragraph 2",
      "Library paragraph 3",
      "PCOD paragraph 1",
      "PCOD paragraph 2",
      "PCOD paragraph 3",
      "PCOD paragraph 4",
      "TransitOps paragraph 1",
      "TransitOps paragraph 2",
      "TransitOps paragraph 3"
    ],

    "rewritten_skills": [
        "Python",
        "Java",
        "SQL"
    ]
}}

ORIGINAL RESUME:

{resume_text}

JOB DESCRIPTION:

{job_description}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    # Check Gemini response
    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    # Parse JSON correctly
    try:
        result = json.loads(response.text)

    except json.JSONDecodeError as error:
        print("\nGemini returned invalid JSON.")
        print("Error:", error)
        print("\nRaw Gemini response:")
        print(response.text)

        raise ValueError(
            "Please retry. Gemini returned invalid JSON."
        ) from error

    # Validate required keys
    required_keys = [
        "rewritten_summary",
        "rewritten_paragraphs",
        "rewritten_skills"
    ]

    for key in required_keys:
        if key not in result:
            raise ValueError(f"Missing AI output section: {key}")

    # Validate summary
    if not isinstance(result["rewritten_summary"], str):
        raise ValueError("Summary must be a string.")

    # Validate project paragraphs
    if not isinstance(result["rewritten_paragraphs"], list):
        raise ValueError("Project paragraphs must be a list.")

    if len(result["rewritten_paragraphs"]) != 10:
        raise ValueError(
            "Gemini must return exactly 10 project paragraphs."
        )

    if not all(
        isinstance(item, str)
        for item in result["rewritten_paragraphs"]
    ):
        raise ValueError("Every project paragraph must be text.")

    # Convert skills string into a list if necessary
    if isinstance(result["rewritten_skills"], str):

        result["rewritten_skills"] = [
            skill.strip()
            for skill in result["rewritten_skills"]
            .replace("•", ",")
            .split(",")
            if skill.strip()
        ]

    elif not isinstance(result["rewritten_skills"], list):
        raise ValueError("Skills must be a list or a string.")

    if not all(
        isinstance(skill, str)
        for skill in result["rewritten_skills"]
    ):
        raise ValueError("Every skill must be text.")

    return result




def inspect_resume_structure():

    document = Document("resume_editable.docx")

    print("\n========== PARAGRAPH STRUCTURE ==========")

    for index, paragraph in enumerate(document.paragraphs):

        text = paragraph.text.strip()

        if text:
            print(f"\nIndex {index}: {text}")

    print("\n========== TABLE STRUCTURE ==========")

    for table_index, table in enumerate(document.tables):

        print(f"\nTable {table_index}")

        for row_index, row in enumerate(table.rows):

            print(f"\nRow {row_index}")

            for cell_index, cell in enumerate(row.cells):

                print(
                    f"Cell {cell_index}: {cell.text.strip()}"
                )




def create_resume_copy():

    source = "resume_editable.docx"
    destination = "customized_resume.docx"

    shutil.copy2(source, destination)

    print("\nResume copy created successfully!")
    print("File:", destination)




def replace_paragraph_text(paragraph, new_text):

    if paragraph.runs:

        paragraph.runs[0].text = new_text

        for run in paragraph.runs[1:]:
            run.text = ""

    else:
        paragraph.add_run(new_text)



def update_summary_and_skills(result):

    document = Document("customized_resume.docx")

    # Professional Summary
    replace_paragraph_text(
        document.paragraphs[2],
        result["rewritten_summary"]
    )

    # Skills
    skills_text = " • ".join(result["rewritten_skills"])

    replace_paragraph_text(
        document.paragraphs[10],
        skills_text
    )

    document.save("customized_resume.docx")

    print("\nSummary and skills updated successfully!")


def update_project_descriptions(result):
    doc = Document("customized_resume.docx")
    paragraphs = result["rewritten_paragraphs"]

    # Library Management System — 3 paragraphs
    for i in range(3):
        replace_paragraph_text(
            doc.tables[1].cell(i, 1).paragraphs[0],
            paragraphs[i]
        )

    # PCOD Health Tracker — 4 paragraphs
    replace_paragraph_text(
        doc.tables[1].cell(4, 1).paragraphs[0],
        paragraphs[3]
    )

    for i, paragraph_index in enumerate([13, 14, 15]):
        replace_paragraph_text(
            doc.paragraphs[paragraph_index],
            paragraphs[4 + i]
        )

    # TransitOps — 3 paragraphs
    for i, paragraph_index in enumerate([17, 18, 19]):
        replace_paragraph_text(
            doc.paragraphs[paragraph_index],
            paragraphs[7 + i]
        )

    doc.save("customized_resume.docx")
    print("Project descriptions updated successfully!")






def inspect_project_tables():

    document = Document("customized_resume.docx")

    for table_index, table in enumerate(document.tables):

        print(f"\n========== TABLE {table_index} ==========")

        for row_index, row in enumerate(table.rows):

            for cell_index, cell in enumerate(row.cells):

                text = "\n".join(
                    p.text
                    for p in cell.paragraphs
                    if p.text.strip()
                )

                if text.strip():

                    print(
                        f"Row {row_index}, "
                        f"Cell {cell_index}: {text}"
                    )




def preview_project_content():

    jd = input("\nPaste the job description: ").strip()

    if not jd:
        print("Job description cannot be empty.")
        return

    try:

        result = customize_resume(jd)

        print("\n===== REWRITTEN SUMMARY =====")
        print(result["rewritten_summary"])

        print("\n===== REWRITTEN SKILLS =====")

        for skill in result["rewritten_skills"]:
            print("-", skill)

        print("\n===== REWRITTEN PROJECT DESCRIPTIONS =====")

        preview_project_mapping(result)

    except Exception as error:

        print("\nCustomization failed:", error)



def preview_project_mapping(result):
    project_groups = {
        "Library Management System": result["rewritten_paragraphs"][0:3],
        "PCOD Health Tracker": result["rewritten_paragraphs"][3:7],
        "TransitOps": result["rewritten_paragraphs"][7:10]
    }

    print("\n========== PROJECT MAPPING ==========")

    for project_name, paragraphs in project_groups.items():
        print(f"\n{project_name}")

        for paragraph in paragraphs:
            print("-", paragraph)



def backup_customized_resume():
    source = "customized_resume.docx"
    backup = "customized_resume_backup.docx"

    shutil.copy2(source, backup)

    print("Backup created:", backup)


def inspect_project_locations():
    document = Document("customized_resume.docx")

    print("\n===== PROJECT PARAGRAPHS =====")

    for index in range(12, 20):
        if index < len(document.paragraphs):
            print(f"Index {index}: {document.paragraphs[index].text!r}")

    print("\n===== PROJECT TABLE ROWS =====")

    table = document.tables[1]

    for row_index, row in enumerate(table.rows):
        print(f"\nRow {row_index}")

        for cell_index, cell in enumerate(row.cells):
            print(f"Cell {cell_index}: {cell.text!r}")





if __name__ == "__main__":
    job_description = input("\nPaste the job description: ")

    result = customize_resume(job_description)

    if result:
        create_resume_copy()
        update_summary_and_skills(result)
        update_project_descriptions(result)
        backup_customized_resume()

        print("\nResume customization completed successfully!")