const API = "http://127.0.0.1:5000";

let currentUser = null;
let currentSession = null;

async function login() {
    const userId = document.getElementById("userId").value;

    const res = await fetch(`${API}/login`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ user_id: userId })
    });

    const data = await res.json();

    if (!res.ok) return alert(data.error);

    currentUser = data.user;

    document.getElementById("login").classList.add("hidden");
    document.getElementById("panel").classList.remove("hidden");

    document.getElementById("welcome").innerText =
        `${currentUser.nombre} (${currentUser.rol})`;

    if (currentUser.rol !== "docente") {
        document.getElementById("btnSessions").style.display = "none";
    }
}

async function startSession() {
    const pc = document.getElementById("computerId").value;

    const res = await fetch(`${API}/sessions`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            user_id: currentUser.id,
            computer_id: pc
        })
    });

    const data = await res.json();

    if (!res.ok) return alert(data.error);

    currentSession = data.id;
    alert("Sesión iniciada");
}

async function endSession() {
    if (!currentSession) return alert("No activa");

    const res = await fetch(`${API}/sessions/${currentSession}/end`, {
        method: "PUT",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ user_id: currentUser.id })
    });

    const data = await res.json();

    if (!res.ok) return alert(data.error);

    currentSession = null;
    alert("Finalizada");
}

async function loadSessions() {
    const res = await fetch(`${API}/sessions?user_id=${currentUser.id}`);
    const data = await res.json();

    if (!res.ok) return alert(data.error);

    const list = document.getElementById("list");
    list.innerHTML = "";

    data.forEach(s => {
        const li = document.createElement("li");
        li.innerText = `${s.id} - ${s.estado}`;
        list.appendChild(li);
    });
}