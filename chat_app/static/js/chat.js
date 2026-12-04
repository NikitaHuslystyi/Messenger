let searchInput = document.querySelector("#chat-search")
let chatList = document.querySelector("#chat-list")

let createDialog = document.querySelector("#create-dialog")
let deleteDialog = document.querySelector("#delete-dialog")
let joinDialog = document.querySelector("#join-dialog")


searchInput.addEventListener("input", function() {
    fetch("/chat/search?q=" + encodeURIComponent(searchInput.value))
        .then(function(response) {
            if (response.status == 401) {
                window.location.href = "/auth"
            }
            return response.text()
        })
        .then(function(html) {
            chatList.innerHTML = html
        })
})

let createButton = document.querySelector("#create-open")

if (createButton) {
    createButton.addEventListener("click", function() {
        createDialog.showModal()
    })
}

let deleteButton = document.querySelector("#delete-open")

if (deleteButton) {
    deleteButton.addEventListener("click", function() {
        deleteDialog.showModal()
    })
}

chatList.addEventListener("click", function(event) {
    let card = event.target.closest(".chat-card-join")

    if (card) {
        document.querySelector("#join-text").textContent =
            "Ви хочете приєднатися до чату «" + card.dataset.title + "»?"

        document.querySelector("#join-form").action = "/chat/" + card.dataset.id + "/join"

        joinDialog.showModal()
    }
})

document.querySelectorAll("[data-close]").forEach(function(button) {
    button.addEventListener("click", function() {
        button.closest("dialog").close()
    })
})
