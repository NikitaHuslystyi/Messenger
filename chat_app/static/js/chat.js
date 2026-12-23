let socket = io()

socket.on("members_count", function(data) {
    document.querySelectorAll('[data-members-of="' + data.chat_id + '"]').forEach(function(element) {
        element.textContent = "Учасників: " + data.total
    })
})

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

let settingsDialog = document.querySelector("#settings-dialog")
let settingsForm = document.querySelector("#settings-form")
let settingsButton = document.querySelector("#settings-open")
let usernameInput = document.querySelector("#settings-username")
let birthDateInput = document.querySelector("#birth-date")
let dateText = document.querySelector("#date-text")

let MONTHS = ["січ.", "лют.", "бер.", "квіт.", "трав.", "черв.", "лип.", "серп.", "вер.", "жовт.", "лист.", "груд."]

settingsButton.addEventListener("click", function() {
    settingsDialog.showModal()
})

settingsDialog.addEventListener("click", function(event) {
    if (event.target == settingsDialog) {
        settingsDialog.close()
    }
})

if (settingsDialog.hasAttribute("data-open")) {
    settingsDialog.showModal()
}

settingsDialog.addEventListener("close", function() {
    settingsForm.reset()
    showBirthDate()
})

usernameInput.addEventListener("input", function() {
    let text = usernameInput.value.replace(/[^A-Za-z0-9_]/g, "")

    if (text) {
        usernameInput.value = "@" + text
    } else {
        usernameInput.value = ""
    }
})


function yearsWord(age) {
    let last = age % 10
    let lastTwo = age % 100

    if (lastTwo >= 11 && lastTwo <= 14) {
        return "років"
    }
    if (last == 1) {
        return "рік"
    }
    if (last >= 2 && last <= 4) {
        return "роки"
    }
    return "років"
}

function getAge(birth) {
    let today = new Date()
    let age = today.getFullYear() - birth.getFullYear()

    if (today.getMonth() < birth.getMonth() ||
        (today.getMonth() == birth.getMonth() && today.getDate() < birth.getDate())) {
        age -= 1
    }

    return age
}

function formatBirthDate(value) {
    let parts = value.split("-")
    let birth = new Date(parts[0], parts[1] - 1, parts[2])
    let age = getAge(birth)

    return birth.getDate() + " " + MONTHS[birth.getMonth()] + " " + birth.getFullYear() +
        " (" + age + " " + yearsWord(age) + ")"
}

function showBirthDate() {
    if (!birthDateInput.value) {
        dateText.textContent = "Оберіть дату народження"
        dateText.classList.add("date-text-empty")
        return
    }

    dateText.textContent = formatBirthDate(birthDateInput.value)
    dateText.classList.remove("date-text-empty")
}

let now = new Date()
birthDateInput.max = now.getFullYear() + "-" +
    String(now.getMonth() + 1).padStart(2, "0") + "-" +
    String(now.getDate()).padStart(2, "0")

birthDateInput.addEventListener("change", showBirthDate)

birthDateInput.addEventListener("click", function() {
    try {
        birthDateInput.showPicker()
    } catch (error) {}
})

showBirthDate()
