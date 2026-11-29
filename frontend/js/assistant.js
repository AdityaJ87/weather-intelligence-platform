
/* =========================================================
   UK CLIMATE INTELLIGENCE
   GEMINI AI CLIMATE ASSISTANT
========================================================= */

(function () {
    "use strict";

    const API_URL = "/api/assistant/chat/";

    const form = document.getElementById("assistantForm");
    const questionInput = document.getElementById("assistantQuestion");
    const messages = document.getElementById("assistantMessages");
    const sendButton = document.getElementById("assistantSend");
    const errorBox = document.getElementById("assistantError");

    if (!form || !questionInput || !messages || !sendButton) {
        return;
    }

    function getCSRFToken() {
        const input = form.querySelector(
            'input[name="csrfmiddlewaretoken"]'
        );

        return input ? input.value : "";
    }

    function scrollToBottom() {
        messages.scrollTop = messages.scrollHeight;
    }

    function showError(message) {
        errorBox.textContent = message;
        errorBox.hidden = false;
    }

    function clearError() {
        errorBox.textContent = "";
        errorBox.hidden = true;
    }

    function createMessage(text, type, sources = []) {
        const wrapper = document.createElement("div");

        wrapper.className = `assistant-message ${type}`;

        const avatar = document.createElement("div");
        avatar.className = "assistant-message-avatar";
        avatar.textContent =
            type === "user-message" ? "U" : "✧";

        const content = document.createElement("div");
        content.className = "assistant-message-content";
        content.textContent = text;

        if (sources.length > 0) {
            const sourceContainer = document.createElement("div");
            sourceContainer.className = "assistant-sources";

            const heading = document.createElement("strong");
            heading.textContent = "Knowledge sources";

            const list = document.createElement("ul");

            sources.forEach(source => {
                const item = document.createElement("li");
                item.textContent = source.title;
                list.appendChild(item);
            });

            sourceContainer.appendChild(heading);
            sourceContainer.appendChild(list);
            content.appendChild(sourceContainer);
        }

        wrapper.appendChild(avatar);
        wrapper.appendChild(content);

        messages.appendChild(wrapper);
        scrollToBottom();
    }

    function showTyping() {
        const typing = document.createElement("div");

        typing.className = "assistant-typing";
        typing.id = "assistantTyping";
        typing.textContent = "Analysing climate data...";

        messages.appendChild(typing);
        scrollToBottom();

        return typing;
    }

    async function sendQuestion(question) {
        question = question.trim();

        if (!question) {
            return;
        }

        if (question.length > 2000) {
            showError("Question must be 2000 characters or fewer.");
            return;
        }

        clearError();

        createMessage(question, "user-message");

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

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || "Unable to process your question."
                );
            }

            if (!data.answer) {
                throw new Error("The assistant returned an empty response.");
            }

            createMessage(
                data.answer,
                "assistant-response",
                data.sources || []
            );

        } catch (error) {
            console.error("Climate assistant error:", error);
            showError(error.message || "Something went wrong.");

        } finally {
            typing.remove();

            questionInput.disabled = false;
            sendButton.disabled = false;
            sendButton.textContent = "Send ↑";

            questionInput.focus();
        }
    }

    form.addEventListener("submit", function (event) {
        event.preventDefault();
        sendQuestion(questionInput.value);
    });

    document.querySelectorAll(".suggestion-chip").forEach(button => {
        button.addEventListener("click", function () {
            sendQuestion(button.dataset.question || "");
        });
    });

    questionInput.addEventListener("keydown", function (event) {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            form.requestSubmit();
        }
    });

})();
