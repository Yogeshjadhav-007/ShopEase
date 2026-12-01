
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
    const wishlistButtons = document.querySelectorAll(".wishlist-btn");

    wishlistButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            if (button.classList.contains("active")) {
                showMessage("Added to your wishlist ❤️");
            } else {
                showMessage("Removed from your wishlist");
            }
        });
    });
});
