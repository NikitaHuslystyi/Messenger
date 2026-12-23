let usersTotal = document.querySelector("#users-total")
let usersOnline = document.querySelector("#users-online")
let usersList = document.querySelector("#users-list")
let userItemTemplate = document.querySelector("#user-item-template")
let userCard = document.querySelector("#user-card")

let members = []
let selectedUserId = null

socket.on("members", function(data) {
    members = data.members
    showMembers()
    showUserCard()
})

function usersWord(count) {
    let last = count % 10
    let lastTwo = count % 100

    if (last == 1 && lastTwo != 11) {
        return "користувач"
    }
    if (last >= 2 && last <= 4 && (lastTwo < 12 || lastTwo > 14)) {
        return "користувачі"
    }
    return "користувачів"
}

function fillAvatar(avatar, user) {
    avatar.textContent = user.initials
    avatar.classList.add("chat-color-" + (user.id - 1) % 8)
}


function showStatus(dot, user) {
    dot.classList.toggle("status-online", user.is_online)
    dot.title = user.is_online ? "Онлайн" : "Офлайн"
}


function showMembers() {
    let onlineCount = members.filter(function(user) {
        return user.is_online
    }).length

    usersTotal.textContent = members.length + " " + usersWord(members.length)
    usersOnline.textContent = onlineCount + " online"

    usersList.innerHTML = ""

    members.forEach(function(user) {
        let item = userItemTemplate.content.firstElementChild.cloneNode(true)

        fillAvatar(item.querySelector(".avatar"), user)
        showStatus(item.querySelector(".status-dot"), user)
        item.querySelector(".user-name").textContent = user.name
        item.classList.toggle("user-item-active", user.id == selectedUserId)

        item.addEventListener("click", function() {
            selectedUserId = user.id
            showMembers()
            showUserCard()
        })

        usersList.append(item)
    })
}


function showUserCard() {
    let user = members.find(function(member) {
        return member.id == selectedUserId
    })

    if (!user) {
        userCard.hidden = true
        return
    }

    let avatar = document.querySelector("#card-avatar")
    avatar.className = "avatar avatar-big"
    fillAvatar(avatar, user)
    showStatus(document.querySelector("#card-status"), user)

    document.querySelector("#card-name").textContent = user.name
    document.querySelector("#card-username").textContent = user.username ? "@" + user.username : ""

    let birthDate = "Не вказано"

    if (user.birth_date) {
        birthDate = formatBirthDate(user.birth_date)
    }

    let gender = "Не вказано"

    if (user.gender === true) {
        gender = "Чоловік"
    } else if (user.gender === false) {
        gender = "Жінка"
    }

    document.querySelector("#card-birth-date").textContent = birthDate
    document.querySelector("#card-gender").textContent = gender

    userCard.hidden = false
}


document.querySelector("#user-card-close").addEventListener("click", function() {
    selectedUserId = null
    showMembers()
    showUserCard()
})
