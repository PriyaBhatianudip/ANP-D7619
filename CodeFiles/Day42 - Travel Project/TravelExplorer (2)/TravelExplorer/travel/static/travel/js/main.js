/* ==========================================
   TRAVEL EXPLORER - SHARED INTERACTIONS
========================================== */

document.addEventListener("DOMContentLoaded", function () {
    const navbar = document.getElementById("travelNavbar");
    const navToggle = document.getElementById("navToggle");
    const navLinks = document.getElementById("navLinks");

    // Sticky navbar scroll effect
    if (navbar) {
        const updateNavbar = () => {
            navbar.classList.toggle("scrolled", window.scrollY > 40);
        };
        updateNavbar();
        window.addEventListener("scroll", updateNavbar, { passive: true });
    }

    // Mobile hamburger menu toggle
    if (navToggle && navLinks) {
        navToggle.addEventListener("click", function () {
            const isOpen = navLinks.classList.toggle("show");
            navToggle.classList.toggle("active", isOpen);
            navToggle.setAttribute("aria-expanded", String(isOpen));
        });

        navLinks.querySelectorAll("a").forEach((link) => {
            link.addEventListener("click", function () {
                navLinks.classList.remove("show");
                navToggle.classList.remove("active");
                navToggle.setAttribute("aria-expanded", "false");
            });
        });
    }

    // Highlight active navigation link
    const currentPath = window.location.pathname;
    document.querySelectorAll(".nav-link[href]").forEach((link) => {
        try {
            const linkPath = new URL(link.href).pathname;
            if (currentPath === linkPath || (linkPath !== "/" && currentPath.startsWith(linkPath))) {
                link.classList.add("active");
            }
        } catch (err) {
            // ignore non-standard hrefs
        }
    });

    // Scroll reveal animation
    const revealItems = document.querySelectorAll(".reveal");
    if (revealItems.length) {
        if ("IntersectionObserver" in window) {
            const observer = new IntersectionObserver(
                (entries, obs) => {
                    entries.forEach((entry) => {
                        if (entry.isIntersecting) {
                            entry.target.classList.add("visible");
                            obs.unobserve(entry.target);
                        }
                    });
                },
                { threshold: 0.08 }
            );
            revealItems.forEach((item) => observer.observe(item));
        } else {
            revealItems.forEach((item) => item.classList.add("visible"));
        }
    }

    // Back to top button
    const backToTop = document.getElementById("backToTop");
    if (backToTop) {
        backToTop.addEventListener("click", function () {
            window.scrollTo({ top: 0, behavior: "smooth" });
        });
    }

    // Footer year
    const footerYear = document.getElementById("footer-year");
    if (footerYear) {
        footerYear.textContent = new Date().getFullYear();
    }

    // Close flash alerts
    document.querySelectorAll(".te-alert-close").forEach((btn) => {
        btn.addEventListener("click", function () {
            const alertBox = this.closest(".te-alert");
            if (alertBox) alertBox.remove();
        });
    });

    // FAQ accordion (single open)
    const faqItems = document.querySelectorAll(".contact-faq-item");
    faqItems.forEach((item) => {
        item.addEventListener("toggle", function () {
            if (this.open) {
                faqItems.forEach((other) => {
                    if (other !== this) other.open = false;
                });
            }
        });
    });

    // Copy coupon code buttons
    document.querySelectorAll("[data-copy-code]").forEach((btn) => {
        btn.addEventListener("click", function () {
            const code = this.getAttribute("data-copy-code");
            if (!code) return;
            if (navigator.clipboard) {
                navigator.clipboard.writeText(code).catch(() => {});
            }
            const originalText = this.textContent;
            this.textContent = "Copied: " + code;
            setTimeout(() => {
                this.textContent = originalText;
            }, 1800);
        });
    });
});
