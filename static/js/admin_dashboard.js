function showAdminAlert(message, type) {
    const box = document.getElementById('adminAlert');
    box.innerHTML = `
        <div class="alert alert-${type} alert-dismissible fade show" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        </div>`;
}

function toPayload(formElement) {
    const data = new FormData(formElement);
    return Object.fromEntries(data.entries());
}

function statusBadge(status) {
    if (status === 'Available') {
        return '<span class="badge text-bg-success">Available</span>';
    }
    return '<span class="badge text-bg-warning">Borrowed</span>';
}

function escapeAttr(value) {
    return String(value || '')
        .replaceAll('&', '&amp;')
        .replaceAll('<', '&lt;')
        .replaceAll('>', '&gt;')
        .replaceAll('"', '&quot;')
        .replaceAll("'", '&#39;');
}

function rowClass(book) {
    return book.overdue ? 'table-danger' : '';
}

function rowHtml(book) {
    const safeId = escapeAttr(book._id);
    const safeTitle = escapeAttr(book.title);
    const safeAuthor = escapeAttr(book.author);
    const safeIsbn = escapeAttr(book.isbn);
    const safeCategory = escapeAttr(book.category);
    const safeStatus = escapeAttr(book.status);
    const safeImage = escapeAttr(book.image_url || '');
    const safeDueDate = escapeAttr(book.due_date || '-');

    return `
        <tr id="book-row-${safeId}" class="${rowClass(book)}">
            <td>${safeTitle}</td>
            <td>${safeAuthor}</td>
            <td>${safeIsbn}</td>
            <td>${safeCategory}</td>
            <td>${statusBadge(book.status)}</td>
            <td>${safeDueDate}</td>
            <td class="text-end">
                <button
                    class="btn btn-sm btn-outline-secondary edit-book-btn"
                    data-id="${safeId}"
                    data-title="${safeTitle}"
                    data-author="${safeAuthor}"
                    data-isbn="${safeIsbn}"
                    data-category="${safeCategory}"
                    data-status="${safeStatus}"
                    data-image-url="${safeImage}"
                >Edit</button>
                <button class="btn btn-sm btn-outline-primary toggle-status-btn" data-id="${safeId}" data-status="${safeStatus}">Toggle Status</button>
                <button class="btn btn-sm btn-outline-danger delete-book-btn" data-id="${safeId}">Delete</button>
            </td>
        </tr>`;
}

function wireTableActions() {
    const tableBody = document.getElementById('booksTableBody');

    tableBody.querySelectorAll('.edit-book-btn').forEach((button) => {
        button.addEventListener('click', () => {
            document.getElementById('editBookId').value = button.dataset.id;
            document.getElementById('editTitle').value = button.dataset.title || '';
            document.getElementById('editAuthor').value = button.dataset.author || '';
            document.getElementById('editIsbn').value = button.dataset.isbn || '';
            document.getElementById('editCategory').value = button.dataset.category || '';
            document.getElementById('editStatus').value = button.dataset.status || 'Available';
            document.getElementById('editImageUrl').value = button.dataset.imageUrl || '';
            const modal = new bootstrap.Modal(document.getElementById('editBookModal'));
            modal.show();
        });
    });

    tableBody.querySelectorAll('.delete-book-btn').forEach((button) => {
        button.addEventListener('click', async () => {
            const id = button.dataset.id;
            const confirmed = window.confirm('Delete this book?');
            if (!confirmed) {
                return;
            }

            const response = await fetch(`/admin/books/${id}`, { method: 'DELETE' });
            const result = await response.json();
            if (!response.ok) {
                showAdminAlert(result.message || 'Could not delete the book.', 'danger');
                return;
            }

            document.getElementById(`book-row-${id}`)?.remove();
            showAdminAlert(result.message, 'success');
        });
    });

    tableBody.querySelectorAll('.toggle-status-btn').forEach((button) => {
        button.addEventListener('click', async () => {
            const id = button.dataset.id;
            const currentStatus = button.dataset.status;
            const nextStatus = currentStatus === 'Available' ? 'Borrowed' : 'Available';

            const response = await fetch(`/admin/books/${id}/status`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ status: nextStatus })
            });

            const result = await response.json();
            if (!response.ok) {
                showAdminAlert(result.message || 'Status update failed.', 'danger');
                return;
            }

            const row = document.getElementById(`book-row-${id}`);
            row.outerHTML = rowHtml(result.book);
            wireTableActions();
            showAdminAlert(result.message, 'success');
        });
    });
}

document.addEventListener('DOMContentLoaded', function () {
    const addForm = document.getElementById('addBookForm');
    const editForm = document.getElementById('editBookForm');
    const tableBody = document.getElementById('booksTableBody');

    wireTableActions();

    addForm.addEventListener('submit', async function (event) {
        event.preventDefault();
        const payload = toPayload(addForm);

        const response = await fetch('/admin/books', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const result = await response.json();
        if (!response.ok) {
            showAdminAlert(result.message || 'Could not add the book.', 'danger');
            return;
        }

        tableBody.insertAdjacentHTML('beforeend', rowHtml(result.book));
        addForm.reset();
        bootstrap.Modal.getInstance(document.getElementById('addBookModal')).hide();
        wireTableActions();
        showAdminAlert(result.message, 'success');
    });

    editForm.addEventListener('submit', async function (event) {
        event.preventDefault();
        const bookId = document.getElementById('editBookId').value;
        const payload = toPayload(editForm);

        const response = await fetch(`/admin/books/${bookId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const result = await response.json();
        if (!response.ok) {
            showAdminAlert(result.message || 'Could not update the book.', 'danger');
            return;
        }

        const row = document.getElementById(`book-row-${bookId}`);
        row.outerHTML = rowHtml(result.book);
        bootstrap.Modal.getInstance(document.getElementById('editBookModal')).hide();
        wireTableActions();
        showAdminAlert(result.message, 'success');
    });
});
