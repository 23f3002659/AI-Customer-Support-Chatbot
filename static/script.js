async function sendMessage() {

    let inputField = document.getElementById("user-input");

    let message = inputField.value;

    if (message.trim() === "") {
        return;
    }

    let chatBox = document.getElementById("chat-box");

    // User Message
    let userMessage = document.createElement("div");

    userMessage.className = "user-message";

    userMessage.innerText = message;

    chatBox.appendChild(userMessage);

    inputField.value = "";

    // Loading Message
    let loadingMessage = document.createElement("div");

    loadingMessage.className = "bot-message";

    loadingMessage.innerText = "Typing...";

    chatBox.appendChild(loadingMessage);

    chatBox.scrollTop = chatBox.scrollHeight;

    // Send to Flask
    let response = await fetch("/chat", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            message: message
        })

    });

    let data = await response.json();

    // Remove loading text
    loadingMessage.remove();

    // Bot Reply
    let botMessage = document.createElement("div");

    botMessage.className = "bot-message";

    botMessage.innerText = data.reply;

    chatBox.appendChild(botMessage);

    chatBox.scrollTop = chatBox.scrollHeight;
}
async function uploadPDF(){

    let fileInput = document.getElementById("pdf-file");

    let file = fileInput.files[0];

    if(!file){
        alert("Please select a PDF file");
        return;
    }

    let formData = new FormData();

    formData.append("pdf", file);

    let response = await fetch("/upload-pdf", {

        method: "POST",

        body: formData

    });

    let data = await response.json();

    alert(data.message);
}