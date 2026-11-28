// The page learns it runs as the desktop program and can bring its window forward (a click on a reminder).
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('__VINDICA_DESKTOP', {
  show: () => ipcRenderer.send('vindica:show'),
  /* «Книги»: the books lying in the folder «Загрузки», and one of them read when chosen */
  books: { list: () => ipcRenderer.invoke('vindica:books:list'), read: (name) => ipcRenderer.invoke('vindica:books:read', name) },
  platform: process.platform
});
