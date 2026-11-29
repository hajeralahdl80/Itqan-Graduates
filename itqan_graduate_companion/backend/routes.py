from fastapi import APIRouter
from pydantic import BaseModel
from backend.database import get_connection
from backend.ai_engine import evaluate_idea, generate_proposal_and_plan, audit_draft

router = APIRouter()

class ProjectCreate(BaseModel):
    title: str
    specialty: str
    idea: str
    team_size: int = 3
    duration_weeks: int = 16

class TaskUpdate(BaseModel):
    status: str

class DraftAuditRequest(BaseModel):
    project_id: int
    content: str

DEFAULT_PHASES = [
    ("المرحلة 1: التخطيط", "تحديد المشكلة وصياغة مقترح المشروع (Proposal)", "قائد الفريق"),
    ("المرحلة 2: التحليل والتصميم", "رسم مخططات النظام وتصميم قاعدة البيانات والواجهات", "محلل النظم"),
    ("المرحلة 3: التطوير والتنفيذ", "برمجة الوحدات الأساسية وربط المكونات", "المطورون"),
    ("المرحلة 4: الاختبار والتوثيق", "اختبار النظام ومراجعة مسودة الكتاب النهائي", "الفريق"),
]

@router.post("/projects")
def create_project(data: ProjectCreate):
    eval_res = evaluate_idea(data.specialty, data.idea)
    prop_res = generate_proposal_and_plan(data.specialty, data.idea, data.duration_weeks)

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO projects (title, specialty, idea, team_size, duration_weeks, evaluation, proposal)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (data.title, data.specialty, data.idea, data.team_size, data.duration_weeks,
         eval_res["result"], prop_res["proposal"])
    )
    project_id = cur.lastrowid

    for phase, title, role in DEFAULT_PHASES:
        cur.execute(
            "INSERT INTO tasks (project_id, phase, title, role) VALUES (?, ?, ?, ?)",
            (project_id, phase, title, role)
        )

    conn.commit()
    conn.close()
    return {
        "project_id": project_id,
        "mode": eval_res["mode"],
        "evaluation": eval_res["result"],
        "proposal": prop_res["proposal"]
    }

@router.get("/projects/{project_id}")
def get_project(project_id: int):
    conn = get_connection()
    project = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    tasks = conn.execute("SELECT * FROM tasks WHERE project_id = ?", (project_id,)).fetchall()
    conn.close()
    return {
        "project": dict(project) if project else None,
        "tasks": [dict(t) for t in tasks]
    }

@router.patch("/tasks/{task_id}")
def update_task(task_id: int, data: TaskUpdate):
    conn = get_connection()
    conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (data.status, task_id))
    conn.commit()
    conn.close()
    return {"ok": True}

@router.post("/audit")
def run_audit(data: DraftAuditRequest):
    conn = get_connection()
    project = conn.execute("SELECT specialty FROM projects WHERE id = ?", (data.project_id,)).fetchone()
    specialty = project["specialty"] if project else "تقنية المعلومات"
    res = audit_draft(specialty, data.content)
    conn.execute(
        "INSERT INTO drafts (project_id, content, audit_report) VALUES (?, ?, ?)",
        (data.project_id, data.content, res["report"])
    )
    conn.commit()
    conn.close()
    return res
