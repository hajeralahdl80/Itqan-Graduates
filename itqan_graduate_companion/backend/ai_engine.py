import requests
from pathlib import Path

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
DEFAULT_MODEL = "qwen2.5:1.5b"
DOCS_DIR = Path("docs")

def load_doc(filename: str) -> str:
    path = DOCS_DIR / filename
    return path.read_text(encoding="utf-8") if path.exists() else ""
def query_ollama(prompt: str, timeout: int = 180):
    try:
        resp = requests.post(
            OLLAMA_URL,
            json={
                "model": DEFAULT_MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=timeout
        )

        resp.raise_for_status()

        result = resp.json().get("response", "").strip()

        return bool(result), result

    except Exception as e:
        print("Ollama Error:", repr(e))
        return False, ""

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
    ok, result = query_ollama(prompt)
    if ok and result:
        return {"mode": "ai", "result": result}
    fallback = f"""[الوضع القياسي - Ollama غير متصل حالياً]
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
    ok, result = query_ollama(prompt)
    if ok and result:
        return {"mode": "ai", "proposal": result}
    fallback = template.replace("{{SPECIALTY}}", specialty).replace("{{IDEA}}", idea).replace("{{WEEKS}}", str(duration_weeks))
    return {"mode": "fallback", "proposal": fallback}


def audit_draft(specialty: str, draft_text: str) -> dict:
    checklist = load_doc("checklist.md")

    prompt = f"""
أنت مراجع أكاديمي متخصص في تدقيق مشاريع التخرج.

التخصص: {specialty}

قائمة معايير التدقيق:
{checklist}

المسودة المطلوب تدقيقها:
{draft_text}

التعليمات:
1. اكتب جميع الإجابات باللغة العربية فقط.
2. افحص المسودة وفق معايير قائمة التحقق.
3. حدد الأخطاء الموجودة فعليا، ولا تفترض وجود أخطاء غير موجودة.
4. اذكر موضع كل خطأ وسبب اعتباره خطأ.
5. قدم تصحيحا عمليا باللغة العربية.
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

    ok, result = query_ollama(prompt, timeout=180)

    if ok and result:
        return {"mode": "ai", "report": result}

    return {
        "mode": "fallback",
        "report": "تعذر الاتصال بمحرك الذكاء الاصطناعي."
    }
