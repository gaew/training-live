document.querySelectorAll('.toggle-comment-btn').forEach(btn => {
  btn.addEventListener('click', async () => {
    const tr = btn.closest('tr');
    const id = tr.dataset.commentId;
    const res = await fetch(`${window.MODERATE_URL_BASE}${id}/toggle`, { method: 'POST' });
    const data = await res.json();
    tr.querySelector('.status-cell').textContent = data.is_visible ? 'แสดง' : 'ซ่อน';
  });
});
