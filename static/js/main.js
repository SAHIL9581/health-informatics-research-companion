document.addEventListener("DOMContentLoaded", function () {
    const sidebar = document.getElementById("sidebar");
    const menuBtn = document.getElementById("menuBtn");
    const sidebarToggle = document.getElementById("sidebarToggle");

    function openSidebar() {
        sidebar.classList.add("open");
    }

    function closeSidebar() {
        sidebar.classList.remove("open");
    }

    if (menuBtn) {
        menuBtn.addEventListener("click", openSidebar);
    }

    if (sidebarToggle) {
        sidebarToggle.addEventListener("click", closeSidebar);
    }

    document.addEventListener("click", function (e) {
        if (window.innerWidth <= 900 && sidebar && sidebar.classList.contains("open")) {
            if (!sidebar.contains(e.target) && !menuBtn.contains(e.target)) {
                closeSidebar();
            }
        }
    });

    const navItems = document.querySelectorAll(".nav-item");
    const currentPath = window.location.pathname;
    navItems.forEach(function (item) {
        const href = item.getAttribute("href");
        if (href && currentPath.startsWith(href) && href !== "/") {
            item.classList.add("active");
        } else if (href === "/" && currentPath === "/") {
            item.classList.add("active");
        }
    });

    window.addEventListener("resize", function () {
        if (window.innerWidth > 900 && sidebar) {
            sidebar.classList.remove("open");
        }
    });
});
