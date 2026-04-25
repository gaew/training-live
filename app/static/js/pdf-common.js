import * as pdfjsLib from 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/4.3.136/pdf.min.mjs';
pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/4.3.136/pdf.worker.min.mjs';

export async function createPdfRenderer(canvasId, pdfUrl) {
  const canvas = document.getElementById(canvasId);
  const ctx = canvas.getContext('2d');
  const pdf = await pdfjsLib.getDocument(pdfUrl).promise;

  async function renderPage(pageNumber) {
    const page = await pdf.getPage(pageNumber);
    const desiredWidth = canvas.parentElement.clientWidth - 16;
    const viewport1 = page.getViewport({ scale: 1 });
    const scale = desiredWidth / viewport1.width;
    const viewport = page.getViewport({ scale });
    canvas.width = viewport.width;
    canvas.height = viewport.height;
    await page.render({ canvasContext: ctx, viewport }).promise;
  }

  return { renderPage, pageCount: pdf.numPages };
}

export function initSocket(slug) {
  const socket = io();
  socket.emit('join_room', { slug });
  return socket;
}
