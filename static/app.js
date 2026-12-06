const form = document.getElementById("shortenForm");
const longUrlInput = document.getElementById("longUrl");
const submitBtn = document.getElementById("submitBtn");
const resultBox = document.getElementById("resultBox");
const shortLink = document.getElementById("shortLink");
const copyBtn = document.getElementById("copyBtn");
const errorEl = document.getElementById("error");
const emptyState = document.getElementById("emptyState");
const linksList = document.getElementById("linksList");
const toast = document.getElementById("toast");

function showToast(msg = "Link copied to clipboard") {
  toast.textContent = msg;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 1800);
}

function copyText(text) {
  navigator.clipboard.writeText(text);
  showToast();
}

async function loadRecentLinks() {
  const res = await fetch("/api/links");
  if (!res.ok) return;
  const links = await res.json();

  if (links.length === 0) {
    emptyState.classList.remove("hidden");
    linksList.classList.add("hidden");
    return;
  }

  emptyState.classList.add("hidden");
  linksList.classList.remove("hidden");

  linksList.innerHTML = links
    .map(
      (link) => `
      <article class="link-row">
        <div class="row-info">
          <a href="${link.short_url}" target="_blank" class="short-anchor">
            ${link.short_url.replace(/^https?:\/\//, "")}
          </a>
          <p class="dest-text" title="${link.long_url}">${link.long_url}</p>
        </div>
        <div class="row-actions">
          <span class="hits-badge">${link.clicks} ${link.clicks === 1 ? "click" : "clicks"}</span>
          <button type="button" class="row-copy" onclick="copyText('${link.short_url}')">
            Copy
          </button>
        </div>
      </article>
    `
    )
    .join("");
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  errorEl.classList.add("hidden");
  submitBtn.disabled = true;
  submitBtn.textContent = "Shortening...";

  try {
    const res = await fetch("/api/shorten", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ long_url: longUrlInput.value }),
    });

    const data = await res.json();
    if (!res.ok) {
      errorEl.textContent = data.error || "Please enter a valid URL.";
      errorEl.classList.remove("hidden");
      return;
    }

    shortLink.href = data.short_url;
    shortLink.textContent = data.short_url;
    resultBox.classList.remove("hidden");
    longUrlInput.value = "";
    loadRecentLinks();
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Short";
  }
});

copyBtn.addEventListener("click", () => copyText(shortLink.textContent));

loadRecentLinks();