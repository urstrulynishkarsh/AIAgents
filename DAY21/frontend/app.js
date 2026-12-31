const button = document.getElementById("researchButton");
const buttonLabel = document.getElementById("buttonLabel");
const topicInput = document.getElementById("topic");
const topicCount = document.getElementById("topicCount");
const topicError = document.getElementById("topicError");
const activityPanel = document.getElementById("activityPanel");
const activityTitle = document.getElementById("activityTitle");
const reportPanel = document.getElementById("reportPanel");
const status = document.getElementById("status");
const result = document.getElementById("result");
const activity = document.getElementById("activity");

// Heading of the activity panel for each state
const TITLES = {
    loading: "Working on your research",
    success: "Research complete",
    error: "Research stopped"
};

// state is "loading", "success" or "error" (the colours are in style.css)
function showStatus(state, message) {
    activityPanel.hidden = false;
    activityPanel.dataset.state = state;
    activityTitle.textContent = TITLES[state];
    status.textContent = message;
}

function updateCount() {
    const count = topicInput.value.length;
    topicCount.textContent = `${count} ${count === 1 ? "character" : "characters"}`;
}

// Adds one line to the activity list and scrolls down to it
function addActivity(message) {
    const item = document.createElement("div");
    item.textContent = message;
    activity.appendChild(item);
    activity.scrollTop = activity.scrollHeight;
}

async function fetchReport(topic) {
    let response;

    try {
        response = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: topic })
        });
    } catch {
        throw new Error("Cannot reach the server. Check that it is running.");
    }

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(
            typeof data.detail === "string"
                ? data.detail
                : "The research failed. Please try again."
        );
    }

    return data.response;
}

topicInput.addEventListener("input", () => {
    updateCount();
    topicError.textContent = "";
});

// Some browsers keep the typed topic after a refresh, so count it at the start too
updateCount();

button.addEventListener("click", async () => {
    const topic = topicInput.value.trim();

    if (!topic) {
        topicError.textContent = "Please enter a research topic.";
        topicInput.focus();
        return;
    }

    button.disabled = true;
    buttonLabel.textContent = "Researching...";
    reportPanel.hidden = true;
    result.textContent = "";
    activity.textContent = "";
    showStatus("loading", "Researching your topic. This can take a few minutes.");
    activityPanel.scrollIntoView({ block: "nearest" });

    try {
        const report = await startResearch(topic);

        // The report is Markdown built from web pages, so clean the HTML before showing it
        result.innerHTML = DOMPurify.sanitize(marked.parse(report));

        // Open papers in a new tab, or the visitor loses the report
        for (const link of result.querySelectorAll("a[href]")) {
            link.target = "_blank";
            link.rel = "noopener noreferrer";
        }

        reportPanel.hidden = false;
        showStatus("success", "Your report is ready below.");
    } catch (error) {
        showStatus("error", error.message);
    } finally {
        button.disabled = false;
        buttonLabel.textContent = "Start Research";
    }
});


async function startResearch(topic) {
    return new Promise((resolve, reject) => {
        const source = new EventSource(
            `/research?topic=${encodeURIComponent(topic)}`
        );

        source.onmessage = (message) => {
            const event = JSON.parse(message.data);

            if (event.type === "result") {
                source.close();
                resolve(event.report);
            } else if (event.type === "error") {
                source.close();
                reject(new Error(event.message));
            } else {
                // "papers", "gap", "plan", "step", "tool" and "tool_complete" are progress updates
                showStatus("loading", event.message);
                addActivity(event.message);
            }
        };

        // Close here too, or the browser reconnects and starts the research again
        source.onerror = () => {
            source.close();
            reject(new Error("Lost connection to the server. Please try again."));
        };
    });
}