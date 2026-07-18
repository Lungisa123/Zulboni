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
