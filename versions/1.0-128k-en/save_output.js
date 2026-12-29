// Save only a successfully generated/verified result. Cancellation is not failure.
async function saveOutput(data,filename){
 const ext=filename.slice(filename.lastIndexOf(".")).toLowerCase();
 const type=ext===".wav"?"audio/wav":"application/octet-stream";
 const description=ext===".wav"?"WAV audio":ext===".rom"?"Dandanator ROMSET":"DanSnap snapshot";
 const blob=new Blob([data],{type});
 if(typeof window!=="undefined"&&typeof window.showSaveFilePicker==="function"){
  let handle;
  try{
   handle=await window.showSaveFilePicker({suggestedName:filename,types:[{description,accept:{[type]:[ext]}}]});
  }catch(e){
   if(e?.name==="AbortError")return "Save cancelled. Use the button to save later.";
   // Local file URLs or an expired user gesture can block the native picker.
   // Fall back to the browser's regular download / Save As behaviour.
   if(!["SecurityError","NotAllowedError","NotSupportedError","TypeError"].includes(e?.name))return "Unable to open Save As: "+(e?.message||e)+". Use the button to retry.";
  }
  if(handle){
   let writer;
   try{writer=await handle.createWritable();await writer.write(blob);await writer.close();return "File saved: "+(handle.name||filename);}
   catch(e){if(writer)try{await writer.abort()}catch{}return "Unable to save: "+(e?.message||e)+". Use the button to retry."}
  }
 }
 let url;
 try{
  url=URL.createObjectURL(blob);let a=document.createElement("a");a.href=url;a.download=filename;
  a.style.display="none";document.body.appendChild(a);a.click();a.remove();
  return "Download requested: "+filename+".";
 }catch(e){return "Unable to start download: "+(e?.message||e)+". Use the button to retry."}
 finally{if(url)setTimeout(()=>URL.revokeObjectURL(url),30000)}
}
