document.addEventListener('DOMContentLoaded', () => {
    const chatForm = document.getElementById('chat-form');
    const userInput = document.getElementById('user-input');
    const chatBox = document.getElementById('chat-box');

    // Generate a simple, unique session ID for this chat session
    const sessionId = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;

    // Add an initial greeting from the agent
    appendMessage("Hello! How can I help you analyze your road maintenance data today?", "agent");

    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const question = userInput.value.trim();

        if (!question) {
            return;
        }

        // Display user's message
        appendMessage(question, 'user');
        userInput.value = '';

        // Show loading indicator
        const loadingIndicator = showLoadingIndicator();

        try {
            // Send question to the backend
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ question, session_id: sessionId }),
            });

            // Remove loading indicator
            hideLoadingIndicator(loadingIndicator);

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            
            // Display agent's answer
            appendMessage(data.answer, 'agent');

        } catch (error) {
            console.error('Error fetching chat response:', error);
            // Remove loading indicator on error as well
            hideLoadingIndicator(loadingIndicator);
            appendMessage("Sorry, I'm having trouble connecting to the server. Please try again later.", 'agent');
        }
    });

    function appendMessage(text, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message', `${sender}-message`);
        messageDiv.textContent = text;
        chatBox.appendChild(messageDiv);
        // Scroll to the bottom of the chat box
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    function showLoadingIndicator() {
        const loadingDiv = document.createElement('div');
        loadingDiv.classList.add('message', 'loading-indicator');
        loadingDiv.innerHTML = `
            <div class="dot"></div>
            <div class="dot"></div>
            <div class="dot"></div>
        `;
        chatBox.appendChild(loadingDiv);
        chatBox.scrollTop = chatBox.scrollHeight;
        return loadingDiv;
    }

    function hideLoadingIndicator(indicator) {
        if (indicator) {
            chatBox.removeChild(indicator);
        }
    }
});
