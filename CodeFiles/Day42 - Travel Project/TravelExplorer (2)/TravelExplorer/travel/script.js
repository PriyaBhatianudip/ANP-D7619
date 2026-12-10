
const navbar = document.getElementById("travelNavbar");
const navToggle = document.getElementById("navToggle");
const navLinks = document.getElementById("navLinks");

/* Navbar Scroll Effect */

window.addEventListener("scroll", function () {
    if (navbar) {
        navbar.classList.toggle("scrolled", window.scrollY > 40);
    }
});

/* Mobile Menu Toggle */

if (navToggle && navLinks) {

    navToggle.addEventListener("click", function () {

        const isOpen = navLinks.classList.toggle("show");

        navToggle.classList.toggle("active", isOpen);

        navToggle.setAttribute("aria-expanded", isOpen);

    });

    /* Close Menu After Clicking Link */

    navLinks.querySelectorAll("a").forEach(link => {

        link.addEventListener("click", function () {

            navLinks.classList.remove("show");
            navToggle.classList.remove("active");
            navToggle.setAttribute("aria-expanded", "false");

        });

    });

}

/* Automatically Highlight Current Page */

const currentPath = window.location.pathname;

document.querySelectorAll(".nav-link").forEach(link => {

    const linkPath = new URL(link.href).pathname;

    if (currentPath === linkPath) {
        link.classList.add("active");
    }

});


/* About Page Scroll Reveal Animation */

(function () {

    const aboutRevealItems = document.querySelectorAll(".reveal");

    if ("IntersectionObserver" in window) {

        const aboutRevealObserver = new IntersectionObserver(
            (entries, observer) => {

                entries.forEach(entry => {

                    if (entry.isIntersecting) {

                        entry.target.classList.add("visible");

                        observer.unobserve(entry.target);

                    }

                });

            },
            {
                threshold: 0.12
            }
        );

        aboutRevealItems.forEach(item => {
            aboutRevealObserver.observe(item);
        });

    } else {

        aboutRevealItems.forEach(item => {
            item.classList.add("visible");
        });

    }

})();

/* ==========================================
   DESTINATIONS PAGE FUNCTIONALITY
========================================== */

(function () {

    const searchInput = document.getElementById("destinationSearch");
    const filterButtons = document.querySelectorAll(".destination-filter");
    const destinationCards = document.querySelectorAll(".destination-card");
    const destinationCount = document.getElementById("destinationCount");
    const emptyMessage = document.getElementById("destinationEmpty");
    const resetButton = document.getElementById("resetDestinations");

    // Stop if this is not the destinations page
    if (!searchInput || !destinationCards.length) return;

    let activeFilter = "all";

    /* Search and Filter Function */

    function filterDestinations() {

        const searchValue = searchInput.value.toLowerCase().trim();

        let visibleCount = 0;

        destinationCards.forEach(card => {

            const name = card.dataset.name.toLowerCase();
            const categories = card.dataset.category.toLowerCase();

            const matchesSearch = name.includes(searchValue);

            const matchesFilter =
                activeFilter === "all" ||
                categories.split(" ").includes(activeFilter);

            const isVisible = matchesSearch && matchesFilter;

            card.hidden = !isVisible;

            if (isVisible) {
                visibleCount++;
            }

        });

        // Update destination count

        if (destinationCount) {
            destinationCount.textContent =
                `${visibleCount} DESTINATION${visibleCount !== 1 ? "S" : ""}`;
        }

        // Show empty state

        if (emptyMessage) {
            emptyMessage.hidden = visibleCount !== 0;
        }

    }

    /* Search Input */

    searchInput.addEventListener("input", filterDestinations);

    /* Category Filter Buttons */

    filterButtons.forEach(button => {

        button.addEventListener("click", function () {

            filterButtons.forEach(btn => {
                btn.classList.remove("active");
            });

            this.classList.add("active");

            activeFilter = this.dataset.filter;

            filterDestinations();

        });

    });

    /* Reset Destinations */

    if (resetButton) {

        resetButton.addEventListener("click", function () {

            searchInput.value = "";

            activeFilter = "all";

            filterButtons.forEach(btn => {
                btn.classList.toggle(
                    "active",
                    btn.dataset.filter === "all"
                );
            });

            filterDestinations();

        });

    }

    // Initial count
    filterDestinations();

})();




/* ==========================================
   TRAVEL EXPLORER - CONTACT FORM
========================================== */

(function () {

    const contactForm = document.getElementById("travelContactForm");
    const formStatus = document.getElementById("contactFormStatus");

    // Run only on Contact page
    if (!contactForm) return;

    contactForm.addEventListener("submit", function (event) {

        event.preventDefault();

        // Get form values
        const name = document.getElementById("contactName").value.trim();
        const email = document.getElementById("contactEmail").value.trim();
        const phone = document.getElementById("contactPhone").value.trim();
        const subject = document.getElementById("contactSubject").value;
        const message = document.getElementById("contactMessage").value.trim();

        // Reset status
        formStatus.textContent = "";
        formStatus.classList.remove("success");

        // Validate fields
        if (!name || !email || !subject || !message) {

            formStatus.textContent = "Please fill in all required fields.";
            return;

        }

        // Validate email
        const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

        if (!emailPattern.test(email)) {

            formStatus.textContent = "Please enter a valid email address.";
            return;

        }

        // Prepare email content
        const recipient = "hello@travelexplorer.example";

        const emailSubject = `Travel Explorer - ${subject}`;

        const emailBody = `
Hello Travel Explorer Team,

I would like to contact you.

Name: ${name}
Email: ${email}
Phone: ${phone || "Not provided"}
Subject: ${subject}

Message:
${message}

Regards,
${name}
        `;

        // Create mailto link
        const mailtoLink =
            `mailto:${recipient}?subject=${encodeURIComponent(emailSubject)}&body=${encodeURIComponent(emailBody)}`;

        // Show success instruction
        formStatus.textContent =
            "Your email application will open. Please send the prepared message.";

        formStatus.classList.add("success");

        // Open user's email application
        window.location.href = mailtoLink;

    });

})();


/* ==========================================
   CONTACT FAQ ACCORDION
========================================== */

(function () {

    const faqItems = document.querySelectorAll(".contact-faq-item");

    faqItems.forEach(item => {

        item.addEventListener("toggle", function () {

            if (this.open) {

                faqItems.forEach(otherItem => {

                    if (otherItem !== this) {
                        otherItem.open = false;
                    }

                });

            }

        });

    });

})();

/* ==========================================
   TRAVEL EXPLORER - CONTACT PAGE JS
========================================== */

(function () {

    const contactForm = document.getElementById("contactForm");
    const formMessage = document.getElementById("contactFormMessage");

    if (!contactForm) return;

    /* Contact Form Validation */

    contactForm.addEventListener("submit", function (event) {

        event.preventDefault();

        if (!contactForm.checkValidity()) {
            contactForm.reportValidity();
            return;
        }

        const name = document.getElementById("contactName").value.trim();
        const email = document.getElementById("contactEmail").value.trim();
        const message = document.getElementById("contactMessage").value.trim();

        if (!name || !email || message.length < 10) {

            showMessage(
                "Please enter valid details and a message of at least 10 characters.",
                "error"
            );

            return;
        }

        /*
          Frontend demo only.
          Connect a Django backend to actually send and save messages.
        */

        showMessage(
            "Your form is validated successfully! Connect the Django backend to submit your enquiry.",
            "success"
        );

    });

    /* Display Form Message */

    function showMessage(message, type) {

        formMessage.textContent = message;

        formMessage.className = "contact-form-message " + type;

        formMessage.hidden = false;

        formMessage.scrollIntoView({
            behavior: "smooth",
            block: "nearest"
        });

    }

})();


/* ==========================================
   CONTACT FAQ ACCORDION
========================================== */

(function () {

    const faqItems = document.querySelectorAll(".contact-faq-item");

    faqItems.forEach(item => {

        item.addEventListener("toggle", function () {

            if (this.open) {

                faqItems.forEach(otherItem => {

                    if (otherItem !== this) {
                        otherItem.open = false;
                    }

                });

            }

        });

    });

})();
