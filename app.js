const sourceText = document.getElementById("sourceText");
const paraphraseBtn = document.getElementById("paraphraseBtn");
const resetBtn = document.getElementById("resetBtn");
const paraphraseOutput = document.getElementById("paraphraseOutput");
const alternatives = document.getElementById("alternatives");
const copyBtn = document.getElementById("copyBtn");
const downloadBtn = document.getElementById("downloadBtn");
const toggleAltBtn = document.getElementById("toggleAltBtn");
const modeSelect = document.getElementById("mode");
const toneSelect = document.getElementById("tone");
const protectSelect = document.getElementById("protect");
const lengthSelect = document.getElementById("length");
const humanizeSelect = document.getElementById("humanize");
const notesInput = document.getElementById("notes");
const fillersToggle = document.getElementById("fillers");
const preserveNegationsToggle = document.getElementById("preserveNegations");
const preserveTermsToggle = document.getElementById("preserveTerms");
const termsInput = document.getElementById("terms");
const humanScore = document.getElementById("humanScore");

let alternativesVisible = true;

function renderAlternatives(items) {
  if (!items || !items.length) {
    alternatives.innerHTML = '<p class="placeholder">No alternatives generated yet.</p>';
    return;
  }
  alternatives.innerHTML = items
    .map((item) => {
      const safeNote = item.safe ? "" : " (aggressive)";
      return `
        <div class="alt-card">
          <h4>${item.original} → ${item.chosen}${safeNote}</h4>
          <p>${item.alternatives.join(", ") || "No safe alternative found"}</p>
        </div>
      `;
    })
    .join("");
}

function renderOutput(text) {
  if (!text) {
    paraphraseOutput.innerHTML = '<p class="placeholder">Your paraphrased text will appear here.</p>';
    if (humanScore) humanScore.textContent = "--";
    return;
  }
  paraphraseOutput.textContent = text;
}

async function paraphrase() {
  const text = sourceText.value.trim();
  if (!text) {
    renderOutput("");
    renderAlternatives([]);
    return;
  }

  paraphraseOutput.innerHTML = '<p class="placeholder">Working on it...</p>';
  alternatives.innerHTML = '<p class="placeholder">Building alternatives...</p>';

  const payload = {
    text,
    mode: modeSelect.value,
    tone: toneSelect.value,
    protect: protectSelect.value,
    length: lengthSelect.value,
    humanize: humanizeSelect.value,
    fillers: !!fillersToggle?.checked,
    preserveNegations: !!preserveNegationsToggle?.checked,
    preserveTerms: !!preserveTermsToggle?.checked,
    terms: termsInput?.value.trim() || "",
    notes: notesInput.value.trim()
  };

  try {
    const response = await fetch("/paraphrase", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    if (!response.ok) {
      throw new Error("Failed to paraphrase");
    }
    const data = await response.json();
    renderOutput(data.paraphrase);
    renderAlternatives(data.alternatives);
    if (humanScore) humanScore.textContent = data.score ? `${data.score}/100` : "--";
  } catch (error) {
    paraphraseOutput.innerHTML = '<p class="placeholder">Paraphrasing failed. Make sure the Python server is running.</p>';
    alternatives.innerHTML = '<p class="placeholder">No alternatives available.</p>';
    if (humanScore) humanScore.textContent = "--";
  }
}

function resetAll() {
  sourceText.value = "";
  notesInput.value = "";
  modeSelect.value = "aggressive";
  toneSelect.value = "professional";
  protectSelect.value = "names_numbers";
  lengthSelect.value = "same";
  humanizeSelect.value = "max";
  if (fillersToggle) fillersToggle.checked = true;
  if (preserveNegationsToggle) preserveNegationsToggle.checked = true;
  if (preserveTermsToggle) preserveTermsToggle.checked = true;
  if (termsInput) termsInput.value = "";
  renderOutput("");
  renderAlternatives([]);
}

function copyOutput() {
  const text = paraphraseOutput.textContent.trim();
  if (!text) return;
  navigator.clipboard.writeText(text);
}

function downloadOutput() {
  const text = paraphraseOutput.textContent.trim();
  if (!text) return;
  const blob = new Blob([text], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "paraphrased_text.txt";
  link.click();
  URL.revokeObjectURL(url);
}

function toggleAlternatives() {
  alternativesVisible = !alternativesVisible;
  alternatives.style.display = alternativesVisible ? "grid" : "none";
  toggleAltBtn.textContent = alternativesVisible ? "Toggle View" : "Show Alternatives";
}

paraphraseBtn.addEventListener("click", paraphrase);
resetBtn.addEventListener("click", resetAll);
copyBtn.addEventListener("click", copyOutput);
downloadBtn.addEventListener("click", downloadOutput);
toggleAltBtn.addEventListener("click", toggleAlternatives);
