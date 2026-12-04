
/* =========================================
   ShopEase - Main JavaScript
========================================= */

// Wishlist button
function toggleWishlist(button) {
    button.classList.toggle("active");

    if (button.classList.contains("active")) {
        button.innerHTML = "♥";
        button.setAttribute("aria-label", "Remove from wishlist");
    } else {
        button.innerHTML = "♡";
        button.setAttribute("aria-label", "Add to wishlist");
    }
}


// Show a small message when wishlist is clicked
function showMessage(message) {
    let toast = document.getElementById("shopease-toast");

    if (!toast) {
        toast = document.createElement("div");
        toast.id = "shopease-toast";
        toast.className = "shopease-toast";
        document.body.appendChild(toast);
    }

    toast.textContent = message;
    toast.classList.add("show");

    setTimeout(function () {
        toast.classList.remove("show");
    }, 2500);
}


// Update wishlist behavior

document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".toggle-password").forEach(function (button) {
        button.addEventListener("click", function () {
            const inputId = button.getAttribute("data-target");
            const passwordInput = document.getElementById(inputId);
            const icon = button.querySelector("i");

            if (!passwordInput || !icon) {
                return;
            }

            const isPassword = passwordInput.type === "password";

            passwordInput.type = isPassword ? "text" : "password";

            icon.classList.toggle("bi-eye", !isPassword);
            icon.classList.toggle("bi-eye-slash", isPassword);

            button.setAttribute(
                "aria-label",
                isPassword ? "Hide password" : "Show password"
            );
        });
    });
});

document.addEventListener("DOMContentLoaded", function () {
    const messageInput = document.getElementById("contactMessage");
    const messageCount = document.getElementById("messageCount");

    if (messageInput && messageCount) {
        function updateMessageCount() {
            messageCount.textContent = messageInput.value.length;
        }

        messageInput.addEventListener("input", updateMessageCount);
        updateMessageCount();
    }
});
