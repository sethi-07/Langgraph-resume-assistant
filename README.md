# Resume Tailoring Assistant

A LangGraph agent that compares your resume with a job post, lists missing skills and drafts a tailored resume, which you approve or revise before it's saved.

## Features

- Extracts required skills from a job post
- Identifies skills your resume doesn't show
- Drafts a tailored resume, instructed to use only your real experience
- Human-in-the-loop review: approve or give feedback
- Saves the approved draft to a text file

## How it works

```
parse_job → compare_skills → generate_jd → human_review → save
                                  ↑______________|
                                     (feedback)
```

## Tech stack

Python, LangGraph, LangChain, Gemini API, Pydantic

## Setup

1. Install the dependencies:
   ```
   python -m pip install langgraph langchain-google-genai python-dotenv
   ```
2. Create a `.env` file:
   ```
   GEMINI_API_KEY=your-key-here
   ```

## Usage

```
python app.py
```

Enter the job post and your resume, each on one line. Type `yes` to approve the draft, or type feedback to revise it.

## Example

Job post:
```
Junior AI Engineer: Python, LangGraph, FastAPI, Docker, SQL, AWS.
```

Resume:
```
Python basics, Git, LangChain, LangGraph, FastAPI basics.
```

Skills to learn (typical result):
```
['Docker', 'SQL', 'AWS']
```

## Limitations

- Always check the draft, as the model can still add or overstate things
- Input is limited to one line each
- Progress is lost if the script stops
- Free-tier rate limits apply