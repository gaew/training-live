import { createPdfRenderer, initSocket } from './pdf-common.js';

const cfg = window.APP_CONFIG;
const pageInfo = document.getElementById('pageInfo');
const prevBtn = document.getElementById('prevBtn');
const nextBtn = document.getElementById('nextBtn');
const jumpBtn = document.getElementById('jumpBtn');
const jumpPage = document.getElementById('jumpPage');
let currentPage = cfg.currentPage;

const renderer = await createPdfRenderer('pdfCanvas', cfg.pdfUrl);
const socket = initSocket(cfg.slug);
await renderer.renderPage(currentPage);

function updateInfo() {
  pageInfo.textContent = `หน้า ${currentPage} / ${cfg.pageCount}`;
  jumpPage.value = currentPage;
}
updateInfo();

function sendPage(page) {
  currentPage = Math.max(1, Math.min(page, cfg.pageCount));
  renderer.renderPage(currentPage);
  updateInfo();
  socket.emit('change_slide', { token: cfg.token, page: currentPage });
}

prevBtn.onclick = () => sendPage(currentPage - 1);
nextBtn.onclick = () => sendPage(currentPage + 1);
jumpBtn.onclick = () => sendPage(Number(jumpPage.value || 1));

socket.on('slide_changed', async (data) => {
  currentPage = data.current_page;
  await renderer.renderPage(currentPage);
  updateInfo();
});
