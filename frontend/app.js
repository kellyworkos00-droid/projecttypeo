const API_BASE = "/api";

const els = {
  tasks: document.getElementById("tasks"),
  count: document.getElementById("count"),
  search: document.getElementById("search"),
  status: document.getElementById("statusFilter"),
  priority: document.getElementById("priorityFilter"),
  refresh: document.getElementById("refresh"),
  form: document.getElementById("createForm"),
  formMessage: document.getElementById("formMessage"),
  template: document.getElementById("taskCard"),
};

const state = {
  tasks: [],
};

const fmtDate = (value) => {
  if (!value) return "No due date";
  return new Date(value).toLocaleString();
};

const render = () => {
  els.tasks.innerHTML = "";
  state.tasks.forEach((task) => {
    const card = els.template.content.firstElementChild.cloneNode(true);
    card.querySelector(".title").textContent = task.title;
    card.querySelector(".description").textContent = task.description || "No description";
    card.querySelector(".status").textContent = `${task.status.replace("_", " ")} · ${task.priority}`;
    card.querySelector(".meta").textContent = `${fmtDate(task.due_date)} · Updated ${fmtDate(task.updated_at)}`;

    const tagsEl = card.querySelector(".tags");
    tagsEl.innerHTML = "";
    (task.tags || []).forEach((tag) => {
      const span = document.createElement("span");
      span.className = "tag";
      span.textContent = tag;
      tagsEl.appendChild(span);
    });

    const statusSelect = card.querySelector(".statusSelect");
    statusSelect.value = task.status;
    statusSelect.addEventListener("change", async () => {
      await updateTask(task.id, { status: statusSelect.value });
    });

    const prioritySelect = card.querySelector(".prioritySelect");
    prioritySelect.value = task.priority;
    prioritySelect.addEventListener("change", async () => {
      await updateTask(task.id, { priority: prioritySelect.value });
    });

    const delBtn = card.querySelector(".delete");
    delBtn.addEventListener("click", async () => {
      if (!confirm("Delete this task?")) return;
      await deleteTask(task.id);
    });

    els.tasks.appendChild(card);
  });
  els.count.textContent = `${state.tasks.length} tasks`;
};

const fetchTasks = async () => {
  const params = new URLSearchParams();
  if (els.search.value) params.append("search", els.search.value);
  if (els.status.value) params.append("status_filter", els.status.value);
  if (els.priority.value) params.append("priority_filter", els.priority.value);

  const res = await fetch(`${API_BASE}/tasks?${params.toString()}`);
  if (!res.ok) {
    console.error("Failed to load tasks");
    return;
  }
  state.tasks = await res.json();
  render();
};

const createTask = async (payload) => {
  const res = await fetch(`${API_BASE}/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    throw new Error("Failed to create task");
  }
  return res.json();
};

const updateTask = async (id, payload) => {
  const res = await fetch(`${API_BASE}/tasks/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    alert("Update failed");
    return;
  }
  await fetchTasks();
};

const deleteTask = async (id) => {
  const res = await fetch(`${API_BASE}/tasks/${id}`, { method: "DELETE" });
  if (!res.ok) {
    alert("Delete failed");
    return;
  }
  await fetchTasks();
};

els.form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = new FormData(els.form);
  const payload = {
    title: form.get("title")?.trim(),
    description: form.get("description")?.trim() ?? "",
    status: form.get("status"),
    priority: form.get("priority"),
    due_date: form.get("due_date") || null,
    tags: (form.get("tags") || "")
      .split(",")
      .map((t) => t.trim())
      .filter(Boolean),
  };

  try {
    await createTask(payload);
    els.form.reset();
    els.formMessage.textContent = "Created";
    setTimeout(() => (els.formMessage.textContent = ""), 1500);
    await fetchTasks();
  } catch (err) {
    els.formMessage.textContent = err.message;
  }
});

[els.search, els.status, els.priority].forEach((input) => {
  input.addEventListener("change", fetchTasks);
});
els.refresh.addEventListener("click", fetchTasks);

fetchTasks();
