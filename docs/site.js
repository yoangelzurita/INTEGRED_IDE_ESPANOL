const RELEASES_URL = "https://github.com/yoangelzurita/INTEGRED_IDE_ESPANOL/releases/latest";
const RELEASE_API = "https://api.github.com/repos/yoangelzurita/INTEGRED_IDE_ESPANOL/releases/latest";
const RELEASE_REFRESH_MS = 30_000;
let releaseLoaded = false;
let releaseLoading = false;

async function loadExamples() {
  const tabs = document.querySelector(".example-tabs");
  const title = document.querySelector("#example-title");
  const code = document.querySelector("#example-code");
  const copy = document.querySelector("#copy-example");
  const status = document.querySelector("#copy-status");
  if (!tabs || !title || !code || !copy || !status) return;

  try {
    const response = await fetch("examples.json");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const examples = await response.json();
    const entries = Object.entries(examples);
    if (!entries.length) throw new Error("No hay ejemplos publicados.");

    function selectExample(index) {
      entries.forEach(([name, source], tabIndex) => {
        const button = tabs.children[tabIndex];
        button.setAttribute("aria-selected", String(tabIndex === index));
        button.tabIndex = tabIndex === index ? 0 : -1;
        if (tabIndex === index) {
          title.textContent = name;
          code.textContent = source;
          document.querySelector("#example-panel").setAttribute("aria-labelledby", tabs.children[tabIndex].id);
        }
      });
      status.textContent = "";
    }

    entries.forEach(([name], index) => {
      const button = document.createElement("button");
      button.className = "example-tab";
      button.type = "button";
      button.setAttribute("role", "tab");
      button.id = `example-tab-${index}`;
      button.setAttribute("aria-controls", "example-panel");
      button.setAttribute("aria-selected", "false");
      button.tabIndex = -1;
      button.textContent = name;
      button.addEventListener("click", () => selectExample(index));
      button.addEventListener("keydown", (event) => {
        if (event.key === "ArrowDown" || event.key === "ArrowRight") {
          event.preventDefault();
          const next = (index + 1) % entries.length;
          selectExample(next);
          tabs.children[next].focus();
        }
        if (event.key === "ArrowUp" || event.key === "ArrowLeft") {
          event.preventDefault();
          const previous = (index - 1 + entries.length) % entries.length;
          selectExample(previous);
          tabs.children[previous].focus();
        }
        if (event.key === "Home" || event.key === "End") {
          event.preventDefault();
          const target = event.key === "Home" ? 0 : entries.length - 1;
          selectExample(target);
          tabs.children[target].focus();
        }
      });
      tabs.append(button);
    });
    selectExample(0);

    copy.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(code.textContent);
        status.textContent = "Código copiado.";
      } catch {
        status.textContent = "No se pudo copiar automáticamente. Selecciona el código para copiarlo.";
      }
    });
  } catch (error) {
    title.textContent = "Ejemplos no disponibles";
    code.textContent = "No se pudieron cargar los ejemplos. Visita el repositorio para verlos.";
    status.textContent = error.message;
  }
}

function showRelease(release) {
  const windowsLink = document.querySelector('[data-platform="windows"]');
  const linuxLink = document.querySelector('[data-platform="linux"]');
  const releaseNote = document.querySelector("#release-note");
  if (!windowsLink || !linuxLink || !releaseNote || !release.tag_name) return;
  const assets = Array.isArray(release.assets) ? release.assets : [];
  const windows = assets.find((asset) => /^Integrated-Setup-.*\.exe$/i.test(asset.name));
  const linux = assets.find((asset) => /^Integrated-.*-x86_64\.AppImage$/i.test(asset.name));

  if (windows) {
    windowsLink.href = windows.browser_download_url;
    windowsLink.textContent = `Descargar ${release.tag_name}`;
    document.querySelector("#windows-status").textContent = windows.name;
  } else {
    windowsLink.href = release.html_url || RELEASES_URL;
    windowsLink.textContent = `Ver ${release.tag_name}`;
    document.querySelector("#windows-status").textContent = "El instalador aún no está adjunto a esta versión.";
  }
  if (linux) {
    linuxLink.href = linux.browser_download_url;
    linuxLink.textContent = `Descargar ${release.tag_name}`;
    document.querySelector("#linux-status").textContent = linux.name;
  } else {
    linuxLink.href = release.html_url || RELEASES_URL;
    linuxLink.textContent = `Ver ${release.tag_name}`;
    document.querySelector("#linux-status").textContent = "El AppImage aún no está adjunto a esta versión.";
  }
  releaseNote.replaceChildren(
    "Versión ",
    document.createTextNode(release.tag_name),
    " · ",
  );
  const notes = document.createElement("a");
  notes.href = release.html_url || RELEASES_URL;
  notes.textContent = "ver notas de la versión";
  releaseNote.append(notes);
  releaseLoaded = true;
}

async function loadDownloads(useApiFallback = false) {
  if (releaseLoading || document.visibilityState === "hidden") return;
  releaseLoading = true;
  try {
    const url = new URL("release.json", window.location.href);
    url.searchParams.set("refresh", Date.now().toString());
    const response = await fetch(url, { cache: "no-store" });
    if (!response.ok) throw new Error(`release.json respondió ${response.status}.`);
    const release = await response.json();
    if (release.tag_name) {
      showRelease(release);
      return;
    }
    throw new Error("No hay una versión publicada en el manifiesto.");
  } catch {
    if (!useApiFallback) return;
    try {
      const response = await fetch(RELEASE_API, {
        cache: "no-store",
        headers: { Accept: "application/vnd.github+json" },
      });
      if (!response.ok) throw new Error(`GitHub Releases respondió ${response.status}.`);
      showRelease(await response.json());
    } catch {
      if (!releaseLoaded) {
        const windowsLink = document.querySelector('[data-platform="windows"]');
        const linuxLink = document.querySelector('[data-platform="linux"]');
        if (windowsLink) windowsLink.href = RELEASES_URL;
        if (linuxLink) linuxLink.href = RELEASES_URL;
        document.querySelector("#windows-status").textContent = "Consulta los archivos de la última versión.";
        document.querySelector("#linux-status").textContent = "Consulta los archivos de la última versión.";
      }
    }
  } finally {
    releaseLoading = false;
  }
}

loadExamples();
loadDownloads(true);
window.setInterval(() => loadDownloads(), RELEASE_REFRESH_MS);
window.addEventListener("focus", () => loadDownloads());
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible") loadDownloads();
});
