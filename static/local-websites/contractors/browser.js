"use strict";
// Static HTML keeps navigation, calls, provider links and full catalog content usable without JS.
const all = (selector, root = document) => Array.from(root.querySelectorAll(selector));
const toggle = document.querySelector(".toggle");
const menu = document.querySelector("nav");
function expand(open) {
    toggle?.setAttribute("aria-expanded", String(open));
    menu?.classList.toggle("open", open);
}
toggle?.addEventListener("click", () => expand(toggle.getAttribute("aria-expanded") !== "true"));
menu?.addEventListener("click", () => expand(false));
document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && menu?.classList.contains("open")) {
        expand(false);
        toggle?.focus();
    }
});
for (const group of all("[data-collection]")) {
    const search = group.querySelector("input");
    const buttons = all("button", group);
    let category = "";
    function update() {
        const query = search?.value.trim().toLowerCase() ?? "";
        let hits = 0;
        for (const card of all(".card", group)) {
            card.hidden =
                !!(category && category !== card.dataset.group) ||
                    !card.textContent?.toLowerCase().includes(query);
            if (!card.hidden)
                hits++;
        }
        for (const button of buttons)
            button.setAttribute("aria-pressed", String(button.dataset.filter === category));
        for (const message of all('[role="status"]', group))
            message.hidden = hits > 0;
    }
    search?.addEventListener("input", update);
    for (const button of buttons)
        button.onclick = () => {
            category = button.dataset.filter ?? "";
            update();
        };
}
for (const range of all(".compare input"))
    range.oninput = () => range.closest("figure")?.style.setProperty("--cut", range.value + "%");
const modal = document.querySelector("dialog");
if (modal) {
    const title = modal.querySelector("h2");
    const result = modal.querySelector("#result");
    const closeButton = modal.querySelector("#close");
    const forms = all("form", modal);
    if (closeButton)
        closeButton.onclick = () => modal.close();
    // A closed dialog discards all entries. No serialisation, network calls or browser storage.
    modal.onclose = () => {
        for (const form of forms) {
            form.reset();
            form.hidden = true;
        }
    };
    for (const button of all("[data-flow],[data-preview]")) {
        button.onclick = () => {
            if (title)
                title.textContent = button.textContent?.replace("↗", "").trim() ?? "";
            if (result)
                result.textContent = button.dataset.preview
                    ? "Preview only. A live site would open this destination."
                    : "";
            const form = forms.find((f) => f.dataset.form === button.dataset.flow);
            if (form) {
                form.hidden = false;
                for (const select of all("select", form)) {
                    if (button.dataset.item &&
                        Array.from(select.options).some((o) => o.value === button.dataset.item))
                        select.value = button.dataset.item;
                }
                // Use local calendar dates. UTC dates can reject today's requests in the evening.
                const now = new Date();
                const today = new Date(now.getTime() - now.getTimezoneOffset() * 60000)
                    .toISOString()
                    .slice(0, 10);
                const [start, end] = all('input[type="date"]', form);
                if (start)
                    start.min = today;
                if (start && end) {
                    const sync = () => {
                        end.min = start.value || today;
                        end.setCustomValidity(end.value && end.value <= start.value
                            ? "Choose a departure after arrival."
                            : "");
                    };
                    start.oninput = end.oninput = sync;
                    sync();
                }
                form.onsubmit = (event) => {
                    event.preventDefault();
                    for (const field of all("input,textarea", form)) {
                        if (field.required && !field.value.trim()) {
                            field.setCustomValidity("Enter a value.");
                            field.oninput = () => field.setCustomValidity("");
                            field.reportValidity();
                            return;
                        }
                    }
                    form.hidden = true;
                    form.reset();
                    if (result)
                        result.textContent =
                            "Simulation complete. Nothing was sent, charged or reserved.";
                    closeButton?.focus();
                };
            }
            modal.showModal();
            modal.scrollTop = 0;
        };
    }
}
// Optional production-only page event. Never include URL parameters, form values or identifiers.
const endpoint = document.body.dataset.analytics;
if (endpoint)
    fetch(endpoint, {
        method: "POST",
        credentials: "omit",
        referrerPolicy: "no-referrer",
        body: "pageview",
    }).catch(() => { });
