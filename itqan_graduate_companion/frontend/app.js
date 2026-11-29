let currentProjectId = 1;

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

  const res = await fetch("/api/projects", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  currentProjectId = data.project_id;

  badge.textContent = data.mode === "ai" ? "متصل بالذكاء المحلي (Ollama)" : "الوضع القياسي (بدون Ollama)";
  document.getElementById("evalOutput").textContent = data.evaluation;
  document.getElementById("proposalOutput").textContent = data.proposal;
  document.getElementById("resultsSection").classList.remove("hidden");

  loadTasks(currentProjectId);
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
  const res = await fetch("/api/audit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ project_id: currentProjectId, content })
  });
  const data = await res.json();
  document.getElementById("auditOutput").textContent = data.report;
}
