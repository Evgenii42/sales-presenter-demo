/* Versioned recovery metadata; binary media stays in the existing IndexedDB media store. */
(() => {
  let opened;
  function db(){return opened||=new Promise((resolve,reject)=>{const r=indexedDB.open('samolet.presenter.recovery',1);r.onupgradeneeded=()=>r.result.createObjectStore('archives',{keyPath:'id'});r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(Error('Не удалось открыть хранилище восстановления. Черновик не сброшен.'));});}
  async function save(doc,pending=[],completeBase=true){
    const database=await db(),id=PresenterWorkspace.id+':'+Date.now()+':'+crypto.randomUUID();
    const value={id,workspace:PresenterWorkspace.id,at:new Date().toISOString(),doc:structuredClone(doc),pending:[...pending],completeBase};
    await new Promise((resolve,reject)=>{const tx=database.transaction('archives','readwrite');tx.objectStore('archives').put(value);tx.oncomplete=resolve;tx.onerror=tx.onabort=()=>reject(Error('Архив не сохранен. Освободите место или скачайте JSON; черновик не сброшен.'));});return value;
  }
  async function get(id){const database=await db();return new Promise((resolve,reject)=>{const r=database.transaction('archives').objectStore('archives').get(id);r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(Error('Архив недоступен.'));});}
  async function list(){const database=await db();return new Promise((resolve,reject)=>{const r=database.transaction('archives').objectStore('archives').getAll();r.onsuccess=()=>resolve(r.result.filter(x=>x.workspace===PresenterWorkspace.id).sort((a,b)=>b.at.localeCompare(a.at)));r.onerror=()=>reject(Error('Список архивов недоступен.'));});}
  window.PresenterRecovery={save,get,list};
})();
