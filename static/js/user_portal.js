document.addEventListener('DOMContentLoaded', function () {
    const searchInput = document.getElementById('searchInput');
    const categoryFilter = document.getElementById('categoryFilter');
    const books = Array.from(document.querySelectorAll('.book-item'));

    function applyFilters() {
        const query = (searchInput.value || '').toLowerCase().trim();
        const selectedCategory = (categoryFilter.value || '').toLowerCase().trim();

        books.forEach((book) => {
            const title = book.dataset.title || '';
            const author = book.dataset.author || '';
            const isbn = book.dataset.isbn || '';
            const category = book.dataset.category || '';

            const matchesSearch = !query || title.includes(query) || author.includes(query) || isbn.includes(query);
            const matchesCategory = !selectedCategory || category === selectedCategory;
            book.style.display = matchesSearch && matchesCategory ? '' : 'none';
        });
    }

    searchInput?.addEventListener('input', applyFilters);
    categoryFilter?.addEventListener('change', applyFilters);
});
