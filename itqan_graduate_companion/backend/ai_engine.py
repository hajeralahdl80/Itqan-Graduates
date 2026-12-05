import os
from pathlib import Path

import requests

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "docs"

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()


def load_doc(filename: str) -> str:
    path = DOCS_DIR / filename
    return path.read_text(encoding="utf-8") if path.exists() else ""


def query_gemini(prompt: str, timeout: int = 180):
    if not GEMINI_API_KEY:
        return False, ""
    try:
        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": GEMINI_API_KEY,
            },
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.4},
            },
            timeout=timeout,
        )
        response.raise_for_status()
        data = response.json()
        candidates = data.get("candidates", [])
        parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
        result = "\\n".join(
            part.get("text", "") for part in parts if part.get("text")
        ).strip()
        return bool(result), result
    except Exception as exc:
        print("Gemini API Error:", repr(exc))
        return False, ""


def query_ollama(prompt: str, timeout: int = 180):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
            timeout=timeout,
        )
        response.raise_for_status()
        result = response.json().get("response", "").strip()
        return bool(result), result
    except Exception as exc:
        print("Ollama Error:", repr(exc))
        return False, ""


def query_ai(prompt: str, timeout: int = 180):
    # In cloud deployment use Gemini; locally retain Ollama as an option.
    if GEMINI_API_KEY:
        ok, result = query_gemini(prompt, timeout)
        if ok:
            return True, result, "gemini"
        return False, "", "fallback"

    ok, result = query_ollama(prompt, timeout)
    if ok:
        return True, result, "ollama"
    return False, "", "fallback"


def evaluate_idea(specialty: str, idea: str) -> dict:
    standards = load_doc("standards_it.md")
    prompt = f"""أنت مشرف أكاديمي هندسي. قيّم فكرة مشروع التخرج التالية لتخصص ({specialty}) بناءً على معايير القسم:
{standards}

فكرة الطالب:
{idea}

قدّم:
1. درجة الملاءمة من 10.
2. ثلاث نقاط قوة.
3. نقطتي تحسين عمليتين.
"""
    ok, result, mode = query_ai(prompt)
    if ok:
        return {"mode": mode, "result": result}

    fallback = f"""[الوضع القياسي - محرك الذكاء الاصطناعي غير متاح حالياً]
تم حفظ فكرتك لتخصص ({specialty}). للتحقق الذاتي وفق معايير القسم:
- هل تحل الفكرة مشكلة واقعية محددة النطاق؟
- هل يمكن إنجاز نموذجها الأولي خلال المدة المحددة؟
- هل توضّح المدخلات، المعالجة، والمخرجات بدقة؟
"""
    return {"mode": "fallback", "result": fallback}


def generate_proposal_and_plan(specialty: str, idea: str, duration_weeks: int) -> dict:
    template = load_doc("proposal_template.md")
    prompt = f"""بصفتك مرشداً أكاديمياً، املأ هيكل مقترح مشروع التخرج التالي لتخصص ({specialty}) وفكرة ({idea}) ومدة ({duration_weeks} أسبوعاً) وفق القالب:
{template}
"""
    ok, result, mode = query_ai(prompt)
    if ok:
        return {"mode": mode, "proposal": result}

    fallback = template.replace("{{SPECIALTY}}", specialty).replace("{{IDEA}}", idea).replace("{{WEEKS}}", str(duration_weeks))
    if not fallback:
        fallback = f"التخصص: {specialty}\\nفكرة المشروع: {idea}\\nالمدة: {duration_weeks} أسبوعاً"
    return {"mode": "fallback", "proposal": fallback}


def audit_draft(specialty: str, draft_text: str) -> dict:
    checklist = load_doc("checklist.md")
    prompt = f"""أنت مراجع أكاديمي متخصص في تدقيق مشاريع التخرج.

التخصص: {specialty}

قائمة معايير التدقيق:
{checklist}

المسودة المطلوب تدقيقها:
{draft_text}

التعليمات:
1. اكتب جميع الإجابات باللغة العربية فقط.
2. افحص المسودة وفق معايير قائمة التحقق.
3. حدد الأخطاء الموجودة فعلياً، ولا تفترض وجود أخطاء غير موجودة.
4. اذكر موضع كل خطأ وسبب اعتباره خطأ.
5. قدم تصحيحاً عملياً باللغة العربية.
6. لا تكتف بإعادة كتابة قائمة التحقق.
7. لا تخترع معلومات أو مراجع.

استخدم التنسيق التالي:

### نتيجة التدقيق

### الأخطاء والملاحظات
- الملاحظة:
- السبب:
- التصحيح المقترح:

### نقاط القوة

### التوصية النهائية
"""
    ok, result, mode = query_ai(prompt, timeout=180)
    if ok:
        return {"mode": mode, "report": result}
    return {"mode": "fallback", "report": "تعذر الاتصال بمحرك الذكاء الاصطناعي. أعد المحاولة لاحقاً."}
