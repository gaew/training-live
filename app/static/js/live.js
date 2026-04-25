import { createPdfRenderer, initSocket } from './pdf-common.js';

const cfg = window.APP_CONFIG;
const pageInfo = document.getElementById('pageInfo');
const reactionLayer = document.getElementById('reactionLayer');
const commentList = document.getElementById('commentList');
let currentPage = cfg.currentPage;

const renderer = await createPdfRenderer('pdfCanvas', cfg.pdfUrl);
const socket = initSocket(cfg.slug);
await renderer.renderPage(currentPage);

function addComment(item) {
  const div = document.createElement('div');
  div.className = 'comment-item';
  div.dataset.commentId = item.id;
  div.innerHTML = `<div class="small text-muted">${item.nickname || 'ผู้เข้าร่วม'}</div><div>${item.message}</div>`;
  commentList.prepend(div);
  while (commentList.children.length > 20) commentList.removeChild(commentList.lastChild);
}

function floatReaction(emoji) {
  const el = document.createElement('div');
  el.className = 'floating-reaction';
  el.textContent = emoji;
  el.style.left = `${10 + Math.random() * 70}%`;
  reactionLayer.appendChild(el);
  setTimeout(() => el.remove(), 2800);
}

pageInfo.textContent = `หน้า ${currentPage} / ${cfg.pageCount}`;

fetch(`/api/room/${cfg.slug}/state`).then(r => r.json()).then(data => {
  (data.comments || []).reverse().forEach(addComment);
});

socket.on('slide_changed', async (data) => {
  currentPage = data.current_page;
  pageInfo.textContent = `หน้า ${currentPage} / ${cfg.pageCount}`;
  await renderer.renderPage(currentPage);
});

socket.on('reaction_received', (data) => {
  floatReaction(data.reaction_type);
});

socket.on('comment_received', (data) => {
  if (data.is_visible) addComment(data);
});

socket.on('comment_toggled', (data) => {
  const el = commentList.querySelector(`[data-comment-id="${data.comment_id}"]`);
  if (!data.is_visible && el) el.remove();
});
