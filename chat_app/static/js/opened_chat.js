let openedChat = document.querySelector("#opened-chat")
let chatId = Number(openedChat.dataset.chatId)
let userId = Number(openedChat.dataset.userId)

let messagesBox = document.querySelector("#messages")
let messageForm = document.querySelector("#message-form")
let messageInput = document.querySelector("#message-input")

let leaveDialog = document.querySelector("#leave-dialog")
let leaveOpen = document.querySelector("#leave-open")
let leaveConfirm = document.querySelector("#leave-confirm")

let socket = io()

socket.on("connect", function() {
    socket.emit("join_group_room", {chat_id: chatId})
})


function scrollToBottom() {
    messagesBox.scrollTop = messagesBox.scrollHeight
}

scrollToBottom()

function resizeInput() {
    messageInput.style.height = "auto"
    messageInput.style.height = messageInput.scrollHeight + "px"
}

messageInput.addEventListener("input", resizeInput)


function sendMessage() {
    let text = messageInput.value.trim()

    if (text == "") {
        return
    }

    socket.emit("message", {
        message: text,
        chat_id: chatId
    })

    messageInput.value = ""
    resizeInput()
}

messageForm.addEventListener("submit", function(event) {
    event.preventDefault()
    sendMessage()
})

messageInput.addEventListener("keydown", function(event) {
    if (event.key == "Enter" && !event.shiftKey) {
        event.preventDefault()
        sendMessage()
    }
})


socket.on("message", function(data) {
    let message = document.createElement("div")
    message.className = "message"

    if (data.user_id == userId) {
        message.classList.add("message-own")
    }

    let avatar = document.createElement("div")
    avatar.className = "message-avatar"
    avatar.textContent = data.initials

    let body = document.createElement("div")
    body.className = "message-body"

    let info = document.createElement("div")
    info.className = "message-info"

    let author = document.createElement("span")
    author.className = "message-author"
    author.textContent = data.name

    let time = document.createElement("span")
    time.className = "message-time"
    time.textContent = data.time

    let text = document.createElement("div")
    text.className = "message-text"
    text.textContent = data.content

    info.append(author, time)
    body.append(info, text)
    message.append(avatar, body)
    messagesBox.append(message)

    scrollToBottom()
})


leaveOpen?.addEventListener("click", function() {
    leaveDialog.showModal()
})

leaveConfirm?.addEventListener("click", function() {
    socket.emit("leave_chat", {chat_id: chatId})
})

socket.on("user_left", function(data) {
    if (data.user_id == userId) {
        window.location.href = "/chat"
        return
    }

    let notice = document.createElement("div")
    notice.className = "message-notice"
    notice.textContent = data.name + " вийшов(-ла) з чату"
    messagesBox.append(notice)

    scrollToBottom()
})
