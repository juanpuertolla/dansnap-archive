// Save only a successfully generated/verified result. Cancellation is not failure.
async function saveOutput(data,filename){
 const ext=filename.slice(filename.lastIndexOf(".")).toLowerCase();
 const type=ext===".wav"?"audio/wav":"application/octet-stream";
 const description=ext===".wav"?"Audio WAV":ext===".rom"?"ROMSET Dandanator":"Partida DanSnap";
 const blob=new Blob([data],{type});
 if(typeof window!=="undefined"&&typeof window.showSaveFilePicker==="function"){
  let handle;
  try{
   handle=await window.showSaveFilePicker({suggestedName:filename,types:[{description,accept:{[type]:[ext]}}]});
  }catch(e){
   if(e?.name==="AbortError")return "Guardado cancelado. Puedes guardarlo después con el botón.";
   // Local file URLs or an expired user gesture can block the native picker.
   // Fall back to the browser's regular download / Save As behaviour.
   if(!["SecurityError","NotAllowedError","NotSupportedError","TypeError"].includes(e?.name))return "No se pudo abrir Guardar como: "+(e?.message||e)+". Usa el botón para reintentar.";
  }
  if(handle){
   let writer;
   try{writer=await handle.createWritable();await writer.write(blob);await writer.close();return "Archivo guardado: "+(handle.name||filename);}
   catch(e){if(writer)try{await writer.abort()}catch{}return "No se pudo guardar: "+(e?.message||e)+". Usa el botón para reintentar."}
  }
 }
 let url;
 try{
  url=URL.createObjectURL(blob);let a=document.createElement("a");a.href=url;a.download=filename;
  a.style.display="none";document.body.appendChild(a);a.click();a.remove();
  return "Descarga solicitada: "+filename+".";
 }catch(e){return "No se pudo iniciar la descarga: "+(e?.message||e)+". Usa el botón para reintentar."}
 finally{if(url)setTimeout(()=>URL.revokeObjectURL(url),30000)}
}
