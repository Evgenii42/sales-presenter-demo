/* Local binary drafts are separate from the small presentation document. */
(() => {
  'use strict';
  let connection;
  function database(){if(!connection)connection=new Promise((resolve,reject)=>{if(!window.indexedDB){reject(Error('Браузер не разрешил локальное хранение видео.'));return;}const request=indexedDB.open('samolet.presenter.media',1);request.onupgradeneeded=()=>request.result.createObjectStore('assets');request.onsuccess=()=>resolve(request.result);request.onerror=()=>reject(Error('Не удалось открыть локальное хранилище медиа.'));});return connection;}
  const key=src=>PresenterWorkspace.id+':'+src;
  async function get(src){const db=await database();return new Promise((resolve,reject)=>{const transaction=db.transaction('assets','readonly'),request=transaction.objectStore('assets').get(key(src));request.onsuccess=()=>resolve(request.result);request.onerror=()=>reject(Error('Не удалось прочитать локальное медиа.'));});}
  async function put(src,data){const db=await database();return new Promise((resolve,reject)=>{const transaction=db.transaction('assets','readwrite');transaction.objectStore('assets').put(data,key(src));transaction.oncomplete=()=>resolve();transaction.onerror=transaction.onabort=()=>reject(Error('Не хватило места для локального медиа. Скачайте черновик или выберите меньший файл.'));});}
  window.PresenterMediaStore={get,put};
})();
