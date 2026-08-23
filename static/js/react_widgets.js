(() => {
    const root = document.querySelector('#quick-actions-root');
    if (!root || !window.React || !window.ReactDOM) return;

    const actions = JSON.parse(root.dataset.actions || '[]');
    const h = window.React.createElement;

    function QuickActions() {
        return h('div', { className: 'quick-action-grid' }, actions.map((action) =>
            h('a', { className: 'quick-action', href: action.href, key: action.label }, [
                h('i', { className: `fa-solid ${action.icon}`, key: 'icon' }),
                h('span', { key: 'label' }, action.label),
            ])
        ));
    }

    window.ReactDOM.createRoot(root).render(h(QuickActions));
})();
