from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel
from typing import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command

load_dotenv()
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

class Skills(BaseModel):
  skills: list[str]

class State(TypedDict):
  job_desc: str
  resume: str
  required_skills: list[str]
  missing_skills: list[str]
  generate_jd: str
  feedback: str
  approved: bool

def parse_job(state: State):
    result = llm.with_structured_output(Skills).invoke(
        "List the skills required in this job post:\n" + state["job_desc"]
    )
    return {"required_skills": result.skills}

def compare_skills(state: State):
   result = llm.with_structured_output(Skills).invoke(
      f"Required skills: {state['required_skills']}\n"
      f"resume: {state['resume']}\n"
      "List only the required skills that the resume does not show."
   )
   return {"missing_skills": result.skills}

def generate_jd(state: State):
   result = llm.invoke(
      f"Required skills: {state['required_skills']}"
      f"Resume: {state['resume']}"
      f"Previous draft: {state.get('generate_jd', '')}\n"
      f"Feedback to apply: {state.get('feedback', '')}\n"
      "Modify the resume such that it contains all the required skills and pertains to the feedback"
   )
   return {"generate_jd": result.text}

def human_review(state: State):
   reply = interrupt(state['generate_jd']).strip()
   return {"approved": reply.lower() == "yes", "feedback": reply}

def save(state: State):
   with open("draft_resume.txt", "w", encoding="utf-8") as file:
      file.write(state["generate_jd"])
   return {}

def router(state: State):
   return "save" if state["approved"] else "generate_jd"

graph = StateGraph(State)

# for node in [parse_job, compare_skills, generate_jd, human_review, save]:
   # graph.add_node(node.__name__,node)

graph.add_node('parse_job',parse_job)
graph.add_node('compare_skills', compare_skills)
graph.add_node('generate_jd', generate_jd)
graph.add_node('human_review',human_review)
graph.add_node('save',save)

graph.add_edge(START,'parse_job')
graph.add_edge('parse_job','compare_skills')
graph.add_edge('compare_skills','generate_jd')
graph.add_edge('generate_jd','human_review')
graph.add_conditional_edges("human_review", router, ['save','generate_jd'])
graph.add_edge('save', END)

app = graph.compile(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "1"}}

output = app.invoke({
    "job_desc": input("Job post (one line): "),
    "resume": input("Your skills (one line): "),
}, config)

while "__interrupt__" in output:
    print("\nDraft:\n", output["__interrupt__"][0].value)
    reply = input("\nType yes to approve, or give feedback: ")
    output = app.invoke(Command(resume=reply), config)

print("Saved to resume_draft.txt")
print("Skills to learn:", output["missing_skills"])