document.addEventListener('DOMContentLoaded', () => {
    const deleteButtons = document.querySelectorAll(
        '.notification .delete'
    );

    deleteButtons.forEach(button => {
        button.addEventListener('click', () => {
            const notification = button.closest('.notification');
            if (notification) {
                notification.remove();
            }
        });
    });

    const notifications = document.querySelectorAll('.notification');
    notifications.forEach(notification => {
        const deleteButton = notification.querySelector('.delete');
        if (deleteButton) {
            deleteButton.addEventListener('click', () => {
                notification.remove();
            });
        }

        setTimeout(() => {
            notification.remove();
        }, 5000);
    });
});