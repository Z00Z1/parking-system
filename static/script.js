const socket = io();
const parkingDiv = document.getElementById("parking");

socket.on("update", (data) => {
    parkingDiv.innerHTML = "";

    let free = 0;
    let occupied = 0;

    for (let zone in data) {
        const zoneTitle = document.createElement("h3");
        zoneTitle.innerText = zone;
        parkingDiv.appendChild(zoneTitle);

        for (let slot in data[zone]) {
            const status = data[zone][slot];

            const btn = document.createElement("button");
            btn.innerText = `${slot} - ${status}`;

            if (status === "free") {
                btn.style.backgroundColor = "lightgreen";
                free++;
            } else {
                btn.style.backgroundColor = "red";
                occupied++;
            }

            btn.onclick = () => {
                if (currentUser !== "admin") {
                    alert("Only admin can update!");
                    return;
                }

                const newStatus = status === "free" ? "occupied" : "free";

                socket.emit("update_slot", {
                    zone: zone,
                    slot: slot,
                    status: newStatus
                });
            };

            parkingDiv.appendChild(btn);
        }
    }

    // Analytics
    const stats = document.createElement("h3");
    stats.innerText = `Free: ${free} | Occupied: ${occupied}`;
    parkingDiv.appendChild(stats);
});
