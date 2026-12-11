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


// ---------- Налаштування користувача ----------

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

// Клік по затемненню (за межами вікна) теж закриває вікно
settingsDialog.addEventListener("click", function(event) {
    if (event.target == settingsDialog) {
        settingsDialog.close()
    }
})

// Якщо сервер повернув помилку - відкриваємо вікно знову
if (settingsDialog.hasAttribute("data-open")) {
    settingsDialog.showModal()
}

// Під час закриття повертаємо у форму початкові значення
settingsDialog.addEventListener("close", function() {
    settingsForm.reset()
    showBirthDate()
})


// Ім'я користувача завжди починається з @ і містить лише допустимі символи
usernameInput.addEventListener("input", function() {
    let text = usernameInput.value.replace(/[^A-Za-z0-9_]/g, "")

    if (text) {
        usernameInput.value = "@" + text
    } else {
        usernameInput.value = ""
    }
})


// Правильне слово: 1 рік, 2 роки, 5 років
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

    // Якщо день народження в цьому році ще не настав - віднімаємо рік
    if (today.getMonth() < birth.getMonth() ||
        (today.getMonth() == birth.getMonth() && today.getDate() < birth.getDate())) {
        age -= 1
    }

    return age
}

// Показуємо обрану дату та вік: «14 квіт. 1995 (30 років)»
function showBirthDate() {
    if (!birthDateInput.value) {
        dateText.textContent = "Оберіть дату народження"
        dateText.classList.add("date-text-empty")
        return
    }

    let parts = birthDateInput.value.split("-")
    let birth = new Date(parts[0], parts[1] - 1, parts[2])
    let age = getAge(birth)

    dateText.textContent = birth.getDate() + " " + MONTHS[birth.getMonth()] + " " + birth.getFullYear() +
        " (" + age + " " + yearsWord(age) + ")"
    dateText.classList.remove("date-text-empty")
}

// Не даємо обрати дату з майбутнього (сервер перевіряє це ще раз)
let now = new Date()
birthDateInput.max = now.getFullYear() + "-" +
    String(now.getMonth() + 1).padStart(2, "0") + "-" +
    String(now.getDate()).padStart(2, "0")

birthDateInput.addEventListener("change", showBirthDate)

// Деякі браузери відкривають календар лише по кліку на іконку - відкриваємо по кліку на все поле
birthDateInput.addEventListener("click", function() {
    try {
        birthDateInput.showPicker()
    } catch (error) {}
})

showBirthDate()
