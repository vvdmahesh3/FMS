const modal = document.getElementById("codeModal");
const animatedCode = document.getElementById("animatedCode");
const form = document.getElementById("hodForm");
const copyStatus = document.getElementById("copyStatus");

/* ✅ CSRF TOKEN */
const csrfTokenInput = document.querySelector("input[name='csrf_token']");
const csrfToken = csrfTokenInput ? csrfTokenInput.value : null;

let finalCode = "";
let animationInterval = null;

// ---------------- FORM SUBMIT ----------------
form.addEventListener("submit", async (e) => {
    e.preventDefault();

    copyStatus.textContent = "";
    animatedCode.textContent = "••••••";

    const formData = new FormData(form);
    const submitBtn = form.querySelector("button[type='submit']");
    submitBtn.disabled = true;
    submitBtn.textContent = "Generating…";

    try {
        const res = await fetch("/hod/onboarding", {
            method: "POST",
            headers: {
                "X-CSRFToken": csrfToken   // ✅ REQUIRED FOR FLASK-WTF
            },
            body: formData
        });

        const data = await res.json();

        if (data.status === "success") {
            finalCode = data.access_code;
            openModal();
            animateCode(finalCode);
        } else {
            alert(data.message || "Failed to generate code");
            submitBtn.disabled = false;
            submitBtn.textContent = "Generate HOD Access Code →";
        }

    } catch (err) {
        console.error(err);
        alert("Something went wrong. Please try again.");
        submitBtn.disabled = false;
        submitBtn.textContent = "Generate HOD Access Code →";
    }
});

// ---------------- MODAL ----------------
function openModal() {
    modal.classList.remove("hidden");
}

function closeModal() {
    modal.classList.add("hidden");
    stopAnimation();
}

// ---------------- ANIMATION ----------------
function animateCode(code) {
    const chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
    let iterations = 0;

    stopAnimation(); // safety

    animationInterval = setInterval(() => {
        animatedCode.textContent = code
            .split("")
            .map((char, index) => {
                if (index < iterations) return char;
                return chars[Math.floor(Math.random() * chars.length)];
            })
            .join("");

        if (iterations >= code.length) {
            stopAnimation();
        }

        iterations += 0.5;
    }, 60);
}

function stopAnimation() {
    if (animationInterval) {
        clearInterval(animationInterval);
        animationInterval = null;
    }
}

// ---------------- COPY ----------------
function copyCode() {
    navigator.clipboard.writeText(finalCode);
    copyStatus.textContent = "Copied successfully ✔";
}

// ---------------- REDIRECT ----------------
function goToHodLogin() {
    window.location.href = "/login/hod";
}
