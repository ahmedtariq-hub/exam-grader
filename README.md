# Handwritten Exam Grader

An agentic AI pipeline that reads scanned handwritten exam answers, grades them against a teacher's rubric, gives per-question feedback, and sends low-confidence answers to a teacher for review.

## How it works

1. Upload scanned pages (images or PDF), a student ID and a rubric.
2. Preprocess: PDF pages become images, then grayscale, denoise and contrast fix (OpenCV, PyMuPDF).
3. Transcribe: a vision model reads the handwriting. Unreadable words are marked [illegible].
4. Split: the text is cut into answers by markers such as Q1, Ans 2, Question 3. Papers with no markers are flagged for review.
5. Grade: a language model scores each rubric criterion with evidence, feedback and a confidence score.
6. Route: answers with confidence below 0.7 go to the teacher review screen. The rest are saved.
7. Review: the teacher sees the scan, the transcription and the AI marks, and can correct them.
8. Report: an Excel class report is built from the database.

Built with Python, LangGraph, FastAPI, Pydantic, Groq API (free tier), SQLite, Streamlit, OpenCV and PyMuPDF.

## Setup

1. Create a virtual environment and install packages:

        python -m venv .venv
        source .venv/bin/activate
        pip install -r requirements.txt

2. Create a file named .env in the project folder with your own key:

        GROQ_API_KEY=your_key_here

3. Start the backend:

        uvicorn app.main:app --reload

4. In a second terminal, start the upload page:

        streamlit run ui/streamlit_app.py --server.port 8502

5. In a third terminal, start the teacher review screen:

        streamlit run ui/review_app.py

6. Build the class report:

        python -m app.nodes.report

## Models

Vision: qwen/qwen3.8-27b. Grading: openai/gpt-oss-120b. Both run on the Groq free tier. Model names change over time, so they are constants at the top of the node files.

## Accuracy

To be added. The plan is to compare AI marks with a teacher's independent marks on 30 to 50 anonymised papers and report the mean absolute error, separately for confident and unsure answers (evals/run_eval.py).

## Limits

- Handwriting transcription can make mistakes, which is why low-confidence answers go to a teacher.
- Splitting needs students to write question numbers. Otherwise the paper is flagged for review.
- Free-tier prompts may be used by the provider, so only anonymised or consented papers should be used.

## Rubrics

A rubric is the marking scheme for one exam: for each question, the marks and what earns them. Save it once as a JSON file in the rubrics folder (see rubrics/ai_assignment3.json for an example). Each file appears in the Exam dropdown on the upload page, so the rubric is never pasted again for each student.

## Run with Docker

1. Put your key in a file named .env (GROQ_API_KEY=your_key_here). The key is read at run time and is never stored in the image.
2. Build and start the backend, the upload page and the review screen:

        docker compose build
        docker compose up

3. Open the upload page at http://localhost:8502 and the teacher review screen at http://localhost:8501.

Results, scans and the database are saved in the data folder on your machine, so they survive restarts.

## Handling split errors

If the vision model drops a handwritten heading such as Question 2, the splitter tries to recover it from the restart of a numbered list. Any question that was empty or recovered this way is sent to the teacher for review.

## Rubrics

A rubric is the marking scheme for one exam: for each question, the marks and what earns them. Save it once as a JSON file in the rubrics folder (see rubrics/ai_assignment3.json for an example). Each file appears in the Exam dropdown on the upload page, so the rubric is never pasted again for each student.

## Run with Docker

1. Put your key in a file named .env (GROQ_API_KEY=your_key_here). The key is read at run time and is never stored in the image.
2. Build and start the backend, the upload page and the review screen:

        docker compose build
        docker compose up

3. Open the upload page at http://localhost:8502 and the teacher review screen at http://localhost:8501.

Results, scans and the database are saved in the data folder on your machine, so they survive restarts.

## Handling split errors

If the vision model drops a handwritten heading such as Question 2, the splitter tries to recover it from the restart of a numbered list. Any question that was empty or recovered this way is sent to the teacher for review.
