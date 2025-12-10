const API_BASE = "/api";
const DEBOUNCE_DELAY = 300;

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
  loading: false,
  debounceTimer: null,
};

// Format date to readable string
const fmtDate = (value) => {
  if (!value) return "No due date";
  try {
    const date = new Date(value);
    return date.toLocaleString(undefined, {
      month: "short",
      day: "numeric",
      year: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return "Invalid date";
  }
};

// Format priority as badge color class
const priorityClass = (priority) => {
  const colors = {
    low: "rgba(56, 189, 248, 0.15)",
    medium: "rgba(168, 85, 247, 0.15)",
    high: "rgba(239, 68, 68, 0.15)",
  };
  return colors[priority] || colors.medium;
};

// Show message in form area
const showMessage = (text, type = "success", duration = 2000) => {
  els.formMessage.textContent = text;
  els.formMessage.className = `hint ${type}`;
  if (duration > 0) {
    setTimeout(() => (els.formMessage.textContent = ""), duration);
  }
};

// Render tasks grid
const render = () => {
  els.tasks.innerHTML = "";

  if (state.tasks.length === 0) {
    const empty = document.createElement("div");
    empty.style.gridColumn = "1 / -1";
    empty.style.textAlign = "center";
    empty.style.padding = "3rem 1rem";
    empty.style.color = "var(--muted)";
    empty.innerHTML = `
      <p style="margin: 0; font-size: 1.1rem;">No tasks found</p>
      <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">Create one or adjust your filters</p>
    `;
    els.tasks.appendChild(empty);
    els.count.textContent = "0 tasks";
    return;
  }

  state.tasks.forEach((task) => {
    const card = els.template.content.firstElementChild.cloneNode(true);

    // Populate card content
    card.querySelector(".title").textContent = task.title;
    card.querySelector(".description").textContent = task.description || "No description";

    const statusBadge = card.querySelector(".status");
    statusBadge.textContent = `${task.status.replace(/_/g, " ").toUpperCase()} · ${task.priority.toUpperCase()}`;
    statusBadge.style.background = priorityClass(task.priority);

    card.querySelector(".meta").textContent = `Due: ${fmtDate(task.due_date)} | Updated: ${fmtDate(task.updated_at)}`;

    // Render tags
    const tagsEl = card.querySelector(".tags");
    tagsEl.innerHTML = "";
    (task.tags || []).forEach((tag) => {
      const span = document.createElement("span");
      span.className = "tag";
      span.textContent = tag;
      tagsEl.appendChild(span);
    });

    // Status dropdown
    const statusSelect = card.querySelector(".statusSelect");
    statusSelect.value = task.status;
    statusSelect.addEventListener("change", async () => {
      await updateTask(task.id, { status: statusSelect.value });
    });

    // Priority dropdown
    const prioritySelect = card.querySelector(".prioritySelect");
    prioritySelect.value = task.priority;
    prioritySelect.addEventListener("change", async () => {
      await updateTask(task.id, { priority: prioritySelect.value });
    });

    // Delete button
    const delBtn = card.querySelector(".delete");
    delBtn.addEventListener("click", async () => {
      if (confirm("Delete this task? This cannot be undone.")) {
        await deleteTask(task.id);
      }
    });

    els.tasks.appendChild(card);
  });

  els.count.textContent = `${state.tasks.length} task${state.tasks.length !== 1 ? "s" : ""}`;
};

// Fetch and display tasks
const fetchTasks = async () => {
  state.loading = true;
  const params = new URLSearchParams();
  if (els.search.value) params.append("search", els.search.value);
  if (els.status.value) params.append("status_filter", els.status.value);
  if (els.priority.value) params.append("priority_filter", els.priority.value);

  try {
    const res = await fetch(`${API_BASE}/tasks?${params.toString()}`);
    if (!res.ok) throw new Error("Failed to load tasks");

    state.tasks = await res.json();
    render();
  } catch (err) {
    console.error(err);
    showMessage("Failed to load tasks", "error", 0);
  } finally {
    state.loading = false;
  }
};

// Create new task
const createTask = async (payload) => {
  const res = await fetch(`${API_BASE}/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Failed to create task");
  }
  return res.json();
};

// Update task
const updateTask = async (id, payload) => {
  try {
    const res = await fetch(`${API_BASE}/tasks/${id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error("Update failed");
    await fetchTasks();
  } catch (err) {
    showMessage("Failed to update task", "error", 3000);
    console.error(err);
  }
};

// Delete task
const deleteTask = async (id) => {
  try {
    const res = await fetch(`${API_BASE}/tasks/${id}`, { method: "DELETE" });
    if (!res.ok) throw new Error("Delete failed");
    showMessage("Task deleted", "success", 1500);
    await fetchTasks();
  } catch (err) {
    showMessage("Failed to delete task", "error", 3000);
    console.error(err);
  }
};

// Form submission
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

  if (!payload.title) {
    showMessage("Title is required", "error", 2000);
    return;
  }

  try {
    await createTask(payload);
    els.form.reset();
    showMessage("Task created successfully!", "success", 2000);
    await fetchTasks();
  } catch (err) {
    showMessage(`Error: ${err.message}`, "error", 0);
    console.error(err);
  }
});

// Debounced filter changes
const setupFilters = () => {
  [els.search, els.status, els.priority].forEach((input) => {
    input.addEventListener("input", () => {
      clearTimeout(state.debounceTimer);
      state.debounceTimer = setTimeout(fetchTasks, DEBOUNCE_DELAY);
    });
    input.addEventListener("change", fetchTasks);
  });
  els.refresh.addEventListener("click", fetchTasks);
};

// Initialize
document.addEventListener("DOMContentLoaded", () => {
  setupFilters();
  fetchTasks();
});
