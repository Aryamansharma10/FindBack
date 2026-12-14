
document.addEventListener("DOMContentLoaded", function () {

    const root = document.getElementById("findback-chatbot");

    if (!root || root.dataset.initialized === "true") {
        return;
    }

    root.dataset.initialized = "true";

    const toggleBtn = root.querySelector("#chat-toggle");
    const closeBtn = root.querySelector("#chat-close");
    const chatWindow = root.querySelector("#chat-window");
    const sendBtn = root.querySelector("#chat-send");
    const chatInput = root.querySelector("#chat-input");
    const messages = root.querySelector("#chat-messages");

    const csrfInput = root.querySelector(
        '#chat-csrf-form [name="csrfmiddlewaretoken"]'
    );

    // Django chatbot URL
    const chatbotUrl = root.dataset.chatbotUrl || "/chatbot/";

    if (
        !toggleBtn ||
        !closeBtn ||
        !chatWindow ||
        !sendBtn ||
        !chatInput ||
        !messages ||
        !csrfInput
    ) {
        console.error("FindBack Chatbot: Required elements missing.");
        return;
    }

    // OPEN CHAT
    function openChat() {
        chatWindow.classList.remove("chat-hidden");
        toggleBtn.setAttribute("aria-expanded", "true");
        chatInput.focus();
    }

    // CLOSE CHAT
    function closeChat() {
        chatWindow.classList.add("chat-hidden");
        toggleBtn.setAttribute("aria-expanded", "false");
    }

    toggleBtn.addEventListener("click", function () {
        if (chatWindow.classList.contains("chat-hidden")) {
            openChat();
        } else {
            closeChat();
        }
    });

    closeBtn.addEventListener("click", closeChat);


    // ADD MESSAGE
    function addMessage(message, className) {
        const div = document.createElement("div");

        div.className = className;
        div.textContent = message;

        messages.appendChild(div);
        messages.scrollTop = messages.scrollHeight;

        return div;
    }


    // SEND MESSAGE
    async function sendMessage() {

        const message = chatInput.value.trim();

        if (!message || sendBtn.disabled) {
            return;
        }

        if (message.length > 2000) {
            addMessage(
                "Message must be under 2000 characters.",
                "bot-message"
            );
            return;
        }

        addMessage(message, "user-message");

        chatInput.value = "";
        sendBtn.disabled = true;
        chatInput.disabled = true;

        const loading = addMessage(
            "FindBack AI is thinking...",
            "bot-message"
        );

        try {

            const response = await fetch(chatbotUrl, {
                method: "POST",
                credentials: "same-origin",

                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfInput.value,
                    "X-Requested-With": "XMLHttpRequest"
                },

                body: JSON.stringify({
                    message: message
                })
            });

            const contentType = response.headers.get("content-type") || "";

            if (!contentType.includes("application/json")) {
                throw new Error(
                    response.redirected
                        ? "Please login to use FindBack AI."
                        : "Server returned an invalid response. Check Django logs."
                );
            }

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || "Server error: " + response.status
                );
            }

            if (!data.reply) {
                throw new Error(
                    data.error || "AI returned an empty response."
                );
            }

            loading.remove();

            addMessage(data.reply, "bot-message");

        } catch (error) {

            loading.remove();

            console.error("FindBack Chatbot Error:", error);

            addMessage(
                error.message || "Unable to connect. Please try again.",
                "bot-message"
            );

        } finally {

            sendBtn.disabled = false;
            chatInput.disabled = false;
            chatInput.focus();

        }
    }


    // SEND BUTTON
    sendBtn.addEventListener("click", sendMessage);


    // ENTER KEY
    chatInput.addEventListener("keydown", function (event) {

        if (event.key === "Enter") {
            event.preventDefault();
            sendMessage();
        }

    });


    // QUICK SUGGESTION BUTTONS
    const suggestionButtons = root.querySelectorAll(".chat-suggestion");

    suggestionButtons.forEach(function (button) {

        button.addEventListener("click", function () {

            if (sendBtn.disabled) return;

            chatInput.value = button.textContent.trim();

            sendMessage();

        });

    });


    console.log("FindBack Chatbot initialized successfully!");

});
