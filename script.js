const tableContainer = document.getElementById("tableContainer");
const reloadButton = document.getElementById("reloadButton");

async function fetchStudents() {
  try {
    const response = await fetch("/students.json", { cache: "no-store" });
    if (!response.ok) {
      throw new Error(`Unable to load students.json (${response.status})`);
    }

    const students = await response.json();
    renderTable(students);
  } catch (error) {
    tableContainer.innerHTML = `<div class="error">${error.message}</div>`;
  }
}

function renderTable(students) {
  if (!Array.isArray(students) || students.length === 0) {
    tableContainer.innerHTML = "<div class=\"empty\">No student records available.</div>";
    document.getElementById("studentCount").textContent = "0";
    document.getElementById("refreshTime").textContent = "—";
    return;
  }

  const rows = students
    .map((student) => `
      <tr>
        <td>${escapeHtml(student.id)}</td>
        <td>${escapeHtml(student.name)}</td>
        <td>${escapeHtml(student.grade)}</td>
      </tr>
    `)
    .join("");

  tableContainer.innerHTML = `
    <div class="table-header">
      <h2>Student records</h2>
      <span>${students.length} entries</span>
    </div>
    <table>
      <thead>
        <tr><th>ID</th><th>Name</th><th>Grade</th></tr>
      </thead>
      <tbody>${rows}</tbody>
    </table>
  `;

  document.getElementById("studentCount").textContent = students.length;
  document.getElementById("refreshTime").textContent = new Date().toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/\"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

reloadButton.addEventListener("click", fetchStudents);
window.addEventListener("load", fetchStudents);
