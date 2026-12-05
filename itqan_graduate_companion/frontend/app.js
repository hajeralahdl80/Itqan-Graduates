let currentProjectId = null;

async function submitProject() {
  const payload = {
    title: document.getElementById("title").value || "مشروع تخرج جديد",
    specialty: document.getElementById("specialty").value,
    idea: document.getElementById("idea").value,
    team_size: parseInt(document.getElementById("teamSize").value || "3"),
    duration_weeks: parseInt(document.getElementById("durationWeeks").value || "16")
  };
  if (!payload.idea.trim()) {
    alert("يرجى إدخال فكرة المشروع أولاً.");
    return;
  }

  const badge = document.getElementById("statusBadge");
  badge.textContent = "جاري المعالجة...";

  try {
    const res = await fetch("/api/projects", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error("تعذر إنشاء المشروع");
    const data = await res.json();
    currentProjectId = data.project_id;

    const modeLabels = {
      gemini: "متصل بالذكاء الاصطناعي (Gemini)",
      ollama: "متصل بالذكاء المحلي (Ollama)",
      fallback: "الوضع القياسي"
    };
    badge.textContent = modeLabels[data.mode] || "اكتملت المعالجة";
    document.getElementById("evalOutput").textContent = data.evaluation;
    document.getElementById("proposalOutput").textContent = data.proposal;
    document.getElementById("resultsSection").classList.remove("hidden");

    loadTasks(currentProjectId);
  } catch (error) {
    badge.textContent = "تعذر إكمال الطلب";
    alert(error.message || "حدث خطأ أثناء الاتصال بالخادم.");
  }
}

async function loadTasks(projectId) {
  const res = await fetch(`/api/projects/${projectId}`);
  const data = await res.json();
  const container = document.getElementById("tasksList");
  container.innerHTML = "";
  (data.tasks || []).forEach(t => {
    const div = document.createElement("div");
    div.className = "task-item";
    div.innerHTML = `
      <div><strong>${t.phase}:</strong> ${t.title} <small>(${t.role})</small></div>
      <select onchange="updateTask(${t.id}, this.value)" style="width:auto">
        <option ${t.status === "قيد الانتظار" ? "selected" : ""}>قيد الانتظار</option>
        <option ${t.status === "قيد التنفيذ" ? "selected" : ""}>قيد التنفيذ</option>
        <option ${t.status === "مكتمل" ? "selected" : ""}>مكتمل</option>
      </select>
    `;
    container.appendChild(div);
  });
}

async function updateTask(taskId, status) {
  await fetch(`/api/tasks/${taskId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status })
  });
}

async function auditDraft() {
  const content = document.getElementById("draftInput").value;
  if (!content.trim()) {
    alert("يرجى لصق نص المسودة أولاً.");
    return;
  }
  if (!currentProjectId) {
    alert("أنشئ مشروعاً أولاً قبل تدقيق المسودة.");
    return;
  }
  const res = await fetch("/api/audit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ project_id: currentProjectId, content })
  });
  const data = await res.json();
  document.getElementById("auditOutput").textContent = data.report;
}
