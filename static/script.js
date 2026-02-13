// Navigation Logic
function showSection(sectionId) {
  // Hide all sections
  document
    .querySelectorAll(".section")
    .forEach((sec) => sec.classList.remove("active-section"));
  document
    .querySelectorAll(".nav-links li")
    .forEach((li) => li.classList.remove("active"));

  // Show selected section
  document.getElementById(sectionId).classList.add("active-section");

  // Highlight sidebar
  event.currentTarget.classList.add("active");

  // If analytics, load chart
  if (sectionId === "analytics") loadAnalytics();
}

// Chat Functionality
async function sendMessage() {
  const input = document.getElementById("chat-input");
  const msg = input.value;
  if (!msg) return;

  const chatBox = document.getElementById("chat-box");

  // Append User Message
  chatBox.innerHTML += `<div class="message user-msg">${msg}</div>`;
  input.value = "";

  // Show loading...
  const loadingDiv = document.createElement("div");
  loadingDiv.className = "message bot-msg";
  loadingDiv.innerText = "Typing...";
  chatBox.appendChild(loadingDiv);
  chatBox.scrollTop = chatBox.scrollHeight;

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: msg }),
    });
    const data = await response.json();

    // Remove loading and show response
    chatBox.removeChild(loadingDiv);
    chatBox.innerHTML += `<div class="message bot-msg">${data.response}</div>`;
    chatBox.scrollTop = chatBox.scrollHeight;
  } catch (error) {
    loadingDiv.innerText = "Error connecting to HealthAI server.";
  }
}

// Disease Prediction
async function getPrediction() {
  const symptoms = document.getElementById("symptoms-input").value;
  const resultBox = document.getElementById("prediction-result");

  resultBox.classList.remove("hidden");
  resultBox.innerHTML = "Analyzing symptoms with Granite AI...";

  const response = await fetch("/api/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ symptoms: symptoms }),
  });
  const data = await response.json();
  resultBox.innerHTML = `<strong>Analysis:</strong><br>${data.prediction}`;
}

// Treatment Plan
async function getTreatment() {
  const condition = document.getElementById("condition-input").value;
  const details = document.getElementById("patient-details").value;
  const resultBox = document.getElementById("treatment-result");

  resultBox.classList.remove("hidden");
  resultBox.innerHTML = "Generating Treatment Plan...";

  const response = await fetch("/api/treatment", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ condition: condition, patient_details: details }),
  });
  const data = await response.json();
  resultBox.innerHTML = `<strong>Suggested Plan:</strong><br>${data.plan}`;
}

// Analytics (Plotly)
async function loadAnalytics() {
  const response = await fetch("/api/analytics");
  const data = await response.json();

  document.getElementById("analytics-insight").innerText = data.insight;

  const trace1 = {
    x: data.dates,
    y: data.heart_rate,
    type: "scatter",
    mode: "lines+markers",
    name: "Heart Rate",
    line: { color: "#ff4d4d" },
  };

  const trace2 = {
    x: data.dates,
    y: data.bp_systolic,
    type: "scatter",
    mode: "lines+markers",
    name: "BP (Systolic)",
    line: { color: "#0f62fe" },
  };

  const layout = {
    title: "Weekly Vitals Trend",
    xaxis: { title: "Date" },
    yaxis: { title: "Value" },
  };

  Plotly.newPlot("hr-chart", [trace1, trace2], layout);
}
