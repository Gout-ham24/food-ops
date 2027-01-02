// Apply the saved theme before the page is drawn
const saved = localStorage.getItem("theme");
if (saved === "light" || saved === "dark") document.documentElement.dataset.theme = saved;

document.addEventListener("DOMContentLoaded", () => {
  const clock = document.getElementById("clock");
  if (clock) {
    const tick = () => clock.textContent = new Date().toLocaleString("en-IN",
      { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", second: "2-digit" });
    tick();
    setInterval(tick, 1000);
  }

  // Count the dashboard numbers up
  document.querySelectorAll(".card b").forEach(el => {
    const end = Number(el.textContent);
    if (!end || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const decimals = (el.textContent.split(".")[1] || "").length;
    const start = performance.now();
    const step = now => {
      const part = Math.max(0, Math.min((now - start) / 800, 1));
      el.textContent = (end * part).toFixed(decimals);
      if (part < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });

  // Success tick after a form saved without errors
  if (sessionStorage.getItem("sent") && !document.querySelector("p[style], .error-page, .ok")) {
    const toast = document.createElement("div");
    toast.className = "toast";
    toast.textContent = "\u2713 Saved successfully";
    document.body.append(toast);
    setTimeout(() => toast.remove(), 2500);
  }
  sessionStorage.removeItem("sent");

  // Loading spinner, and no double submit
  document.addEventListener("submit", event => {
    const form = event.target;
    if (form.method !== "post") return;
    if (form.dataset.busy) return event.preventDefault();
    form.dataset.busy = "1";
    if (event.submitter) event.submitter.classList.add("loading");
    const action = form.getAttribute("action");
    if (action !== "/login" && action !== "/logout") sessionStorage.setItem("sent", "1");
  });
});

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("nav a:not(.brand)").forEach(link => {
    if (link.getAttribute("href") === location.pathname) link.classList.add("active");
  });
});

// Show a short sign-out screen, then log out
document.addEventListener("DOMContentLoaded", () => {
  document.addEventListener("submit", event => {
    const form = event.target;
    if (form.getAttribute("action") !== "/logout" || event.defaultPrevented) return;
    event.preventDefault();
    const screen = document.createElement("div");
    screen.className = "signout";
    screen.innerHTML = "<i></i><span>Signing you out...</span>";
    document.body.append(screen);
    setTimeout(() => form.submit(), 900);
  });
});
window.addEventListener("pageshow", e => { if (e.persisted) location.reload(); });
