/* Show the entry only on an address with its own compatible Italian service. */
(function(root){
  'use strict';
  async function activate(doc,fetcher){
    const entry=doc.getElementById('eclairEntry');if(!entry)return false;
    try{
      const response=await fetcher('/api/vocabulary-it/rooms/health',{cache:'no-store',credentials:'omit'});
      if(!response.ok)return false;
      const health=await response.json();
      if(health.protocol!==1||health.available!==true||!health.games?.includes('eclair')||!health.eclair?.solo)return false;
      entry.hidden=false;return true;
    }catch(_){return false;}
  }
  if(typeof module==='object'&&module.exports)module.exports={activate};
  else if(root.document)void activate(root.document,root.fetch.bind(root));
})(typeof globalThis!=='undefined'?globalThis:this);
