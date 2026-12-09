(() => {
    const texts = JSON.parse(document.querySelector('#skill-texts').textContent);

    function reportGoal(goal, skillId) {
        if (typeof window.ym === 'function') {
            window.ym(114861440, 'reachGoal', goal, { skill_id: skillId });
        }
    }

    for (const card of document.querySelectorAll('.skill-entry')) {
        const button = card.querySelector('[data-skill-copy]');
        const status = card.querySelector('.skill-status');
        const fallback = card.querySelector('.skill-fallback');
        const field = fallback.querySelector('textarea');
        let resetTimer;
        let copying = false;

        button.hidden = false;
        button.addEventListener('click', async () => {
            if (copying) return;
            copying = true;
            clearTimeout(resetTimer);

            try {
                await navigator.clipboard.writeText(texts[card.id]);
            } catch {
                button.textContent = 'Копировать скилл';
                status.textContent = 'Автокопирование недоступно. Скопируйте выделенный текст вручную.';
                field.value = texts[card.id];
                fallback.hidden = false;
                field.focus();
                field.select();
                return;
            } finally {
                copying = false;
            }

            fallback.hidden = true;
            button.textContent = 'Скопировано ✓';
            status.textContent = 'Инструкция скопирована.';
            resetTimer = setTimeout(() => {
                button.textContent = 'Копировать скилл';
                status.textContent = '';
            }, 2400);
            reportGoal('skill_copy', card.id);
        });

        for (const link of card.querySelectorAll('[data-skill-goal]')) {
            const onActivate = () => reportGoal(link.dataset.skillGoal, card.id);
            link.addEventListener('click', onActivate);
            link.addEventListener('auxclick', (event) => {
                if (event.button === 1) onActivate();
            });
        }
    }
})();
