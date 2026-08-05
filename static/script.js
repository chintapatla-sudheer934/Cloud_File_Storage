function confirmDelete() {
    return confirm("Are you sure you want to delete this file?");
}

document.addEventListener("DOMContentLoaded", function () {
    const fileInput = document.getElementById("file");
    const fileName = document.getElementById("file-name");

    if (fileInput && fileName) {
        fileInput.addEventListener("change", function () {
            fileName.textContent = this.files.length
                ? this.files[0].name
                : "No file selected";
        });
    }

    const flashes = document.querySelectorAll(".flash");
    if (flashes.length) {
        setTimeout(() => {
            flashes.forEach(item => {
                item.style.transition = "opacity .4s";
                item.style.opacity = "0";
            });
        }, 3500);
    }
});
