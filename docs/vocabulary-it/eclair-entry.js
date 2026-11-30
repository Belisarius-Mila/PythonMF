/* Show the entry only on an address with its own compatible Italian service. */
(function(root){
  'use strict';
  function privateOrigin(value){
    try{const url=new URL(value);return /^https:\/\/(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+ts\.net:8444$/.test(value)&&url.origin===value?value:null;}catch(_){return null;}
  }
  async function activate(doc,fetcher,win){
    const entry=doc.getElementById('eclairEntry');if(!entry)return false;
    if(win){
      const key='vocabulary-it.online-origin.v1',params=new URLSearchParams(new URL(win.location.href).hash.slice(1));let origin=null;
      try{
        if(params.has('onlineOrigin')){origin=privateOrigin(params.get('onlineOrigin'));if(origin)win.sessionStorage.setItem(key,origin);else win.sessionStorage.removeItem(key);}
        else origin=privateOrigin(win.sessionStorage.getItem(key));
      }catch(_){}
      if(origin){entry.href=origin+'/vocabulary-it/eclair.html?solo=1';entry.hidden=false;return true;}
    }
    try{
      const response=await fetcher('/api/vocabulary-it/rooms/health',{cache:'no-store',credentials:'omit'});
      if(!response.ok)return false;
      const health=await response.json();
      if(health.protocol!==1||health.available!==true||!health.games?.includes('eclair')||!health.eclair?.solo)return false;
      entry.hidden=false;return true;
    }catch(_){return false;}
  }
  if(typeof module==='object'&&module.exports)module.exports={activate,privateOrigin};
  else if(root.document)void activate(root.document,root.fetch.bind(root),root);
})(typeof globalThis!=='undefined'?globalThis:this);
