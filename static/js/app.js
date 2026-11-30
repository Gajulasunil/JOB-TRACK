document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".delete-form").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!window.confirm("Delete this job application? This cannot be undone.")) {
        event.preventDefault();
      }
    });
  });
});
