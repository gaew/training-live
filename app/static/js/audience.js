import { createPdfRenderer, initSocket } from './pdf-common.js';

const cfg = window.APP_CONFIG;
const pageInfo = document.getElementById('pageInfo');
const commentText = document.getElementById('commentText');
const nickname = document.getElementById('nickname');
const sendCommentBtn = document.getElementById('sendCommentBtn');
const reactionButtons = document.querySelectorAll('.reaction-btn');
let currentPage = cfg.currentPage;

const renderer = await createPdfRenderer('pdfCanvas', cfg.pdfUrl);
const socket = initSocket(cfg.slug);
await renderer.renderPage(currentPage);
pageInfo.textContent = `หน้า ${currentPage} / ${cfg.pageCount}`;

socket.on('slide_changed', async (data) => {
  currentPage = data.current_page;
  pageInfo.textContent = `หน้า ${currentPage} / ${cfg.pageCount}`;
  await renderer.renderPage(currentPage);
});

reactionButtons.forEach(btn => {
  btn.addEventListener('click', () => {
    socket.emit('send_reaction', { token: cfg.token, reaction_type: btn.dataset.reaction });
    btn.blur();
  });
});

sendCommentBtn.addEventListener('click', () => {
  const message = commentText.value.trim();
  if (!message) return;
  socket.emit('send_comment', {
    token: cfg.token,
    nickname: nickname.value.trim(),
    message
  });
  commentText.value = '';
});
