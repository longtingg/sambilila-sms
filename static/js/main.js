document.addEventListener('DOMContentLoaded', () => {
    const sidebar = document.querySelector('#appSidebar');
    const backdrop = document.querySelector('.sidebar-backdrop');
    const setSidebar = (open) => {
        sidebar?.classList.toggle('is-open', open);
        backdrop?.classList.toggle('is-visible', open);
        document.body.classList.toggle('nav-open', open);
    };

    document.querySelectorAll('[data-sidebar-open]').forEach((button) => {
        button.addEventListener('click', () => setSidebar(true));
    });
    document.querySelectorAll('[data-sidebar-close]').forEach((button) => {
        button.addEventListener('click', () => setSidebar(false));
    });
    document.querySelectorAll('.side-nav-link').forEach((link) => {
        const path = link.dataset.navPath;
        if (path && window.location.pathname.startsWith(path)) link.classList.add('active');
        link.addEventListener('click', () => setSidebar(false));
    });

    document.querySelectorAll('[data-dismiss-alert]').forEach((button) => {
        button.addEventListener('click', () => button.closest('.app-alert')?.remove());
    });
    window.setTimeout(() => document.querySelectorAll('.app-alert').forEach((alert) => alert.remove()), 6500);

    document.querySelectorAll('form.needs-validation').forEach((form) => {
        form.addEventListener('submit', (event) => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    document.querySelectorAll('[data-table-search]').forEach((input) => {
        input.addEventListener('input', () => {
            const query = input.value.trim().toLowerCase();
            const rows = document.querySelectorAll('table tbody tr');
            rows.forEach((row) => {
                row.hidden = query !== '' && !row.textContent.toLowerCase().includes(query);
            });
        });
    });

    document.querySelectorAll('a.btn-danger, button.btn-danger, [data-confirm]').forEach((button) => {
        button.addEventListener('click', (event) => {
            const prompt = button.dataset.confirm || 'Are you sure you want to continue? This action cannot be undone.';
            if (!window.confirm(prompt)) event.preventDefault();
        });
    });

    const commandSearch = document.querySelector('.topbar-search input');
    document.addEventListener('keydown', (event) => {
        if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
            event.preventDefault();
            commandSearch?.focus();
        }
        if (event.key === 'Escape' && sidebar?.classList.contains('is-open')) setSidebar(false);
    });
});
