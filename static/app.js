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

const STORAGE_KEY = "short_it_links";

function getSavedLinks() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
  } catch {
    return [];
  }
}

function saveLinks(links) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(links.slice(0, 15)));
}

function showToast(msg = "Link copied to clipboard") {
  toast.textContent = msg;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 1800);
}

function copyText(text) {
  navigator.clipboard.writeText(text);
  showToast();
}

function encodeUrl(url) {
  return btoa(unescape(encodeURIComponent(url)))
    .replace(/\+/g, "-")
    .replace(/\//g, "_")
    .replace(/=+$/, "");
}

function trackClick(shortCode) {
  const links = getSavedLinks();
  const item = links.find((l) => l.short_code === shortCode);
  if (item) {
    item.clicks = (item.clicks || 0) + 1;
    saveLinks(links);
    renderLinks();
  }
}

function renderLinks() {
  const links = getSavedLinks();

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
          <a href="${link.short_url}" target="_blank" class="short-anchor" onclick="trackClick('${link.short_code}')">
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

form.addEventListener("submit", (e) => {
  e.preventDefault();
  errorEl.classList.add("hidden");

  let rawUrl = longUrlInput.value.trim();
  if (!/^https?:\/\//i.test(rawUrl)) {
    rawUrl = "https://" + rawUrl;
  }

  try {
    new URL(rawUrl);
  } catch {
    errorEl.textContent = "Please enter a valid web address.";
    errorEl.classList.remove("hidden");
    return;
  }

  const token = encodeUrl(rawUrl);
  const shortUrl = `${window.location.origin}/s/${token}`;

  shortLink.href = shortUrl;
  shortLink.textContent = shortUrl;
  resultBox.classList.remove("hidden");

  const links = getSavedLinks().filter((l) => l.short_code !== token);
  links.unshift({
    short_url: shortUrl,
    short_code: token,
    long_url: rawUrl,
    clicks: 0,
  });
  saveLinks(links);

  longUrlInput.value = "";
  renderLinks();
});

copyBtn.addEventListener("click", () => copyText(shortLink.textContent));

renderLinks();