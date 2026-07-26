document.addEventListener("DOMContentLoaded", function () {
    const icon = document.getElementById("hhh");
    const dropdown = document.getElementById("dropdown");

    icon.addEventListener("click", (e) => {
        e.stopPropagation();
        dropdown.classList.toggle("show");
    });

    document.addEventListener("click", () => {
        dropdown.classList.remove("show");
    });
});


// 1. Run this automatically as soon as the registration page loads
document.addEventListener("DOMContentLoaded", function() {
    // Only trigger if we are actually on the registration page with our button
    const submitBtn = document.getElementById("submitBtn");
    if (submitBtn) {
        checkRegistrationLocation();
    }
});

function checkRegistrationLocation() {
    if (navigator.geolocation) {
        // Ask for permission immediately on page load
        navigator.geolocation.getCurrentPosition(onLocationSuccess, onLocationDenied);
    } else {
        alert("Your browser does not support location services.");
    }
}

function onLocationSuccess(position) {
    // User clicked 'Allow'! Send the coordinates to your backend
    fetch("/location", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            latitude: position.coords.latitude,
            longitude: position.coords.longitude
        })
    });

    // UNDISABLE THE BUTTON IMMEDIATELY
    const submitBtn = document.getElementById("submitBtn");
    if (submitBtn) {
        submitBtn.disabled = false;
    }
}

function onLocationDenied(error) {
    // User clicked 'Deny'. Keep the button disabled and alert them.
    alert("Location access is required. You cannot register without enabling it. NB your location is private and not shared with anyone");
}

// interest button

function change(){
    let button = document.querySelector("#interest").innerText;

    if (button == "INTERESTED")
    {
        document.querySelector("#interest").innerText = "UINTERESTED"
    }
    else
    {
        document.querySelector("#interest").innerText = "INTERESTED"
    }
}

// clicking unintersted
// check if strings equal
// notify uninterested ---and remove user from the list