
/* =========================================================
   UK CLIMATE INTELLIGENCE
   AI CLIMATE ASSISTANT
   Markdown Rendering + Secure Response Handling
========================================================= */

(function () {
    "use strict";

    // -----------------------------------------------------
    // CONFIGURATION
    // -----------------------------------------------------

    const API_URL = "/api/assistant/chat/";

    const form = document.getElementById("assistantForm");
    const questionInput = document.getElementById("assistantQuestion");
    const messages = document.getElementById("assistantMessages");
    const sendButton = document.getElementById("assistantSend");
    const errorBox = document.getElementById("assistantError");

    if (!form || !questionInput || !messages || !sendButton) {
        console.warn("Climate assistant elements not found.");
        return;
    }

    // -----------------------------------------------------
    // MARKDOWN CONFIGURATION
    // -----------------------------------------------------

    function configureMarkdown() {
        if (typeof marked !== "undefined") {
            marked.setOptions({
                gfm: true,
                breaks: true,
                headerIds: false
            });
        }
    }

    configureMarkdown();

    // -----------------------------------------------------
    // CSRF TOKEN
    // -----------------------------------------------------

    function getCSRFToken() {
        const input = form.querySelector(
            'input[name="csrfmiddlewaretoken"]'
        );

        if (input && input.value) {
            return input.value;
        }

        const cookie = document.cookie
            .split("; ")
            .find(row => row.startsWith("csrftoken="));

        return cookie
            ? decodeURIComponent(cookie.split("=")[1])
            : "";
    }

    // -----------------------------------------------------
    // UI HELPERS
    // -----------------------------------------------------

    function scrollToBottom() {
        messages.scrollTop = messages.scrollHeight;
    }

    function showError(message) {
        if (!errorBox) return;

        errorBox.textContent = message;
        errorBox.hidden = false;
    }

    function clearError() {
        if (!errorBox) return;

        errorBox.textContent = "";
        errorBox.hidden = true;
    }

    // -----------------------------------------------------
    // MARKDOWN RENDERING
    // -----------------------------------------------------

    function renderMarkdown(element, text) {
        const content = String(text || "");

        // Fallback if Markdown libraries are unavailable.
        if (
            typeof marked === "undefined" ||
            typeof DOMPurify === "undefined"
        ) {
            console.warn(
                "Marked.js or DOMPurify is missing. Using plain text."
            );

            element.textContent = content;
            return;
        }

        try {
            const html = marked.parse(content);

            // Sanitize generated HTML before inserting it.
            const safeHTML = DOMPurify.sanitize(html, {
                USE_PROFILES: {
                    html: true
                }
            });

            element.innerHTML = safeHTML;

        } catch (error) {
            console.error("Markdown rendering error:", error);
            element.textContent = content;
        }
    }

    // -----------------------------------------------------
    // SOURCE RENDERING
    // -----------------------------------------------------

    function appendSources(content, sources) {
        if (!Array.isArray(sources) || sources.length === 0) {
            return;
        }

        const sourceContainer = document.createElement("div");
        sourceContainer.className = "assistant-sources";

        const heading = document.createElement("strong");
        heading.textContent = "Knowledge sources";

        const list = document.createElement("ul");

        // Avoid duplicate source titles.
        const uniqueSources = [
            ...new Map(
                sources
                    .filter(source => source && source.title)
                    .map(source => [source.title, source])
            ).values()
        ];

        uniqueSources.forEach(source => {
            const item = document.createElement("li");
            item.textContent = source.title;
            list.appendChild(item);
        });

        sourceContainer.appendChild(heading);
        sourceContainer.appendChild(list);

        content.appendChild(sourceContainer);
    }

    // -----------------------------------------------------
    // MESSAGE CREATION
    // -----------------------------------------------------

    function createMessage(text, type, sources = []) {
        const wrapper = document.createElement("div");

        wrapper.className = `assistant-message ${type}`;

        // Avatar
        const avatar = document.createElement("div");

        avatar.className = "assistant-message-avatar";

        avatar.textContent =
            type === "user-message" ? "U" : "✧";

        // Message content
        const content = document.createElement("div");

        content.className = "assistant-message-content";

        if (type === "assistant-response") {
            // Render AI response as formatted Markdown.
            renderMarkdown(content, text);

            // Add knowledge sources separately.
            appendSources(content, sources);

        } else {
            // User messages remain plain text.
            content.textContent = text;
        }

        wrapper.appendChild(avatar);
        wrapper.appendChild(content);

        messages.appendChild(wrapper);

        scrollToBottom();

        return wrapper;
    }

    // -----------------------------------------------------
    // TYPING INDICATOR
    // -----------------------------------------------------

    function showTyping() {
        const typing = document.createElement("div");

        typing.className = "assistant-typing";
        typing.id = "assistantTyping";

        typing.textContent = "Analysing climate data...";

        messages.appendChild(typing);

        scrollToBottom();

        return typing;
    }

    // -----------------------------------------------------
    // API REQUEST
    // -----------------------------------------------------

    async function sendQuestion(question) {
        question = question.trim();

        if (!question) {
            return;
        }

        if (question.length > 2000) {
            showError(
                "Question must be 2000 characters or fewer."
            );
            return;
        }

        clearError();

        // Display user message.
        createMessage(question, "user-message");

        // Reset input and disable controls.
        questionInput.value = "";
        questionInput.disabled = true;

        sendButton.disabled = true;
        sendButton.textContent = "Thinking...";

        const typing = showTyping();

        try {
            const response = await fetch(API_URL, {
                method: "POST",

                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": getCSRFToken()
                },

                credentials: "same-origin",

                body: JSON.stringify({
                    question: question
                })
            });

            // Handle non-JSON responses safely.
            const responseText = await response.text();

            let data;

            try {
                data = JSON.parse(responseText);
            } catch {
                throw new Error(
                    response.ok
                        ? "The server returned an invalid response."
                        : `Server error (${response.status}). Please try again.`
                );
            }

            if (!response.ok) {
                throw new Error(
                    data.error ||
                    `Request failed with status ${response.status}.`
                );
            }

            if (!data.answer || !data.answer.trim()) {
                throw new Error(
                    "The assistant returned an empty response."
                );
            }

            // Display formatted assistant response.
            createMessage(
                data.answer,
                "assistant-response",
                data.sources || []
            );

        } catch (error) {
            console.error(
                "Climate assistant error:",
                error
            );

            showError(
                error.message ||
                "Something went wrong. Please try again."
            );

        } finally {
            typing.remove();

            questionInput.disabled = false;
            sendButton.disabled = false;

            sendButton.textContent = "Send ↑";

            questionInput.focus();
            scrollToBottom();
        }
    }

    // -----------------------------------------------------
    // FORM SUBMISSION
    // -----------------------------------------------------

    form.addEventListener("submit", function (event) {
        event.preventDefault();

        sendQuestion(questionInput.value);
    });

    // -----------------------------------------------------
    // SUGGESTED QUESTIONS
    // -----------------------------------------------------

    document.querySelectorAll(".suggestion-chip").forEach(button => {
        button.addEventListener("click", function () {
            if (questionInput.disabled) return;

            const question = button.dataset.question || "";

            sendQuestion(question);
        });
    });

    // -----------------------------------------------------
    // ENTER TO SEND
    // SHIFT + ENTER FOR NEW LINE
    // -----------------------------------------------------

    questionInput.addEventListener("keydown", function (event) {
        if (
            event.key === "Enter" &&
            !event.shiftKey &&
            !event.isComposing
        ) {
            event.preventDefault();

            if (form.requestSubmit) {
                form.requestSubmit();
            } else {
                sendQuestion(questionInput.value);
            }
        }
    });

    console.log(
        "UK Climate Assistant initialized successfully."
    );

})();
