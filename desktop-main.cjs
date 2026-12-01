'use strict';
const {app,BrowserWindow,dialog,shell}=require('electron');
const http=require('node:http'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto'),{spawn}=require('node:child_process');
const HOST='127.0.0.1',WEB_ROOT=path.resolve(__dirname,'03_WINDOWS_DESKTOP'),ALLOWED_PORTS=new Set([8080,1234,11434,4891,1337,5001,5000]);
const MIME={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json; charset=utf-8','.svg':'image/svg+xml','.png':'image/png','.ico':'image/x-icon'};
let server,lanSyncServer,mainWindow,appOrigin,setupChild=null;
const SYNC_PORT=47832,syncFile=path.join(app.getPath('userData'),'shared-conversation.json'),syncTokenFile=path.join(app.getPath('userData'),'sync-token.txt');
function getSyncToken(){try{const t=fs.readFileSync(syncTokenFile,'utf8').trim();if(/^[a-f0-9]{48}$/.test(t))return t}catch{}const t=crypto.randomBytes(24).toString('hex');fs.mkdirSync(path.dirname(syncTokenFile),{recursive:true});fs.writeFileSync(syncTokenFile,t,{mode:0o600});return t}
const syncToken=getSyncToken();
function readSyncState(){try{const x=JSON.parse(fs.readFileSync(syncFile,'utf8'));return x&&x.schema==='aura-conversation-v1'&&Array.isArray(x.messages)?{...x,memories:Array.isArray(x.memories)?x.memories:[]}:{schema:'aura-conversation-v1',productId:'aura-ai',updatedAt:0,messages:[],memories:[]}}catch{return{schema:'aura-conversation-v1',productId:'aura-ai',updatedAt:0,messages:[],memories:[]}}}
function writeSyncState(x){if(!x||x.schema!=='aura-conversation-v1'||x.productId!=='aura-ai'||!Array.isArray(x.messages)||x.messages.length>500||x.messages.some(m=>!m||!['user','assistant'].includes(m.role)||typeof m.content!=='string'||m.content.length>100000))throw Error('Formato de conversación inválido');const memories=Array.isArray(x.memories)?x.memories.filter(m=>m&&typeof m.text==='string'&&m.text.trim()&&m.text.length<=5000).slice(0,100).map(m=>({text:m.text.trim(),createdAt:typeof m.createdAt==='string'?m.createdAt:new Date().toISOString(),...(typeof m.deletedAt==='string'?{deletedAt:m.deletedAt}:{})})):[];const safe={schema:'aura-conversation-v1',productId:'aura-ai',updatedAt:Number(x.updatedAt)||Date.now(),messages:x.messages,memories};fs.mkdirSync(path.dirname(syncFile),{recursive:true});fs.writeFileSync(syncFile,JSON.stringify(safe),'utf8');return safe}
function isPrivateLanAddress(value){const ip=String(value||'').replace(/^::ffff:/,'');return ip.startsWith('10.')||ip.startsWith('192.168.')||/^172\.(1[6-9]|2[0-9]|3[01])\./.test(ip)}
function lanAddresses(){const out=[];for(const list of Object.values(os.networkInterfaces()))for(const n of list||[])if(n.family==='IPv4'&&!n.internal&&isPrivateLanAddress(n.address))out.push(n.address);return out}
const setupDir=app.getPath('userData'),setupStateFile=path.join(setupDir,'engine-setup-state.json'),setupLogFile=path.join(setupDir,'engine-setup.log');
function getSetupState(){try{return JSON.parse(fs.readFileSync(setupStateFile,'utf8').replace(/^\\uFEFF/,''))}catch{return{state:'idle',message:'Preparación no iniciada.'}}}
function startOllamaSetup(){const current=getSetupState();if(current.state==='running')return{started:true,message:'La preparación ya está en marcha.'};fs.mkdirSync(setupDir,{recursive:true});fs.writeFileSync(setupLogFile,'AURA AI - preparación del motor local\r\n');const script=String.raw`$ErrorActionPreference='Stop'
$state=Join-Path $PSScriptRoot 'engine-setup-state.json'
$log=Join-Path $PSScriptRoot 'engine-setup.log'
function Set-State([string]$s,[string]$m){@{state=$s;message=$m;updatedAt=(Get-Date).ToString('o')}|ConvertTo-Json|Set-Content -Encoding UTF8 $state}
try {
 Set-State 'running' 'Comprobando Ollama…'
 $ollama=(Get-Command ollama.exe -ErrorAction SilentlyContinue).Source
 if(-not $ollama){$paths=@((Join-Path $env:LOCALAPPDATA 'Programs\\Ollama\\ollama.exe'),(Join-Path $env:ProgramFiles 'Ollama\\ollama.exe'));$ollama=$paths|Where-Object{Test-Path $_}|Select-Object -First 1}
 if(-not $ollama){
  Set-State 'running' 'Descargando instalador oficial de Ollama…'
  $installer=Join-Path $env:TEMP 'AURA-OllamaInstall.ps1'
  Invoke-WebRequest -Uri 'https://ollama.com/install.ps1' -OutFile $installer
  Set-State 'running' 'Ejecutando instalador oficial de Ollama…'
  & ([scriptblock]::Create((Get-Content -Raw $installer))) *>> $log
  Remove-Item $installer -Force -ErrorAction SilentlyContinue
  $env:Path += ';'+(Join-Path $env:LOCALAPPDATA 'Programs\Ollama')+';'+(Join-Path $env:ProgramFiles 'Ollama')
  $ollama=(Get-Command ollama.exe -ErrorAction SilentlyContinue).Source
 }
 if(-not $ollama){$paths=@((Join-Path $env:LOCALAPPDATA 'Programs\Ollama\ollama.exe'),(Join-Path $env:ProgramFiles 'Ollama\ollama.exe'));$ollama=$paths|Where-Object{Test-Path $_}|Select-Object -First 1}
 if(-not $ollama){throw 'No se encontró ollama.exe después de la instalación.'}
 $ready=$false
 for($i=0;$i -lt 20;$i++){try{$null=Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/tags' -TimeoutSec 2;$ready=$true;break}catch{Start-Sleep -Seconds 2}}
 if(-not $ready){Start-Process -FilePath $ollama -ArgumentList 'serve' -WindowStyle Hidden;for($i=0;$i -lt 30;$i++){try{$null=Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/tags' -TimeoutSec 2;$ready=$true;break}catch{Start-Sleep -Seconds 2}}}
 if(-not $ready){throw 'Ollama se instaló, pero su servidor local no respondió en el puerto 11434.'}
 Set-State 'running' 'Descargando Qwen2.5 1.5B (aprox. 986 MB)…'
 & $ollama pull 'qwen2.5:1.5b' *>> $log
 if($LASTEXITCODE -ne 0){throw "ollama pull terminó con código $LASTEXITCODE"}
 Set-State 'completed' 'Ollama y Qwen2.5 1.5B están instalados y listos.'
} catch {($_|Out-String)|Add-Content $log;Set-State 'failed' $_.Exception.Message}
`;
const scriptFile=path.join(setupDir,'prepare-ollama.ps1');fs.writeFileSync(scriptFile,script,'utf8');fs.writeFileSync(setupStateFile,JSON.stringify({state:'running',message:'Preparación iniciada…'}));setupChild=spawn('powershell.exe',['-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File',scriptFile],{windowsHide:true,stdio:'ignore'});setupChild.on('exit',(code)=>{const s=getSetupState();if(s.state==='running')fs.writeFileSync(setupStateFile,JSON.stringify({state:'failed',message:'El proceso de instalación terminó inesperadamente (código '+code+').' }));setupChild=null});return{started:true,message:'Preparación iniciada. Puedes consultar el progreso aquí.'};}
function setupStatus(){const s=getSetupState();let log='';try{log=fs.readFileSync(setupLogFile,'utf8').slice(-2500)}catch{}return{...s,log};}
function csp(){return ["default-src 'self'","script-src 'self'","style-src 'self' 'unsafe-inline'","connect-src 'self' https://duckduckgo.com","img-src 'self' data:","object-src 'none'","base-uri 'none'","form-action 'none'","frame-ancestors 'none'"].join('; ')}
function json(res,status,obj){res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});res.end(JSON.stringify(obj))}
function body(req,limit=1048576){return new Promise((resolve,reject)=>{let n=0,a=[];req.on('data',b=>{n+=b.length;if(n>limit){reject(Error('Body too large'));req.destroy()}else a.push(b)});req.on('end',()=>resolve(Buffer.concat(a).toString('utf8')));req.on('error',reject)})}
function proxy(req,res){(async()=>{let x;try{x=JSON.parse(await body(req))}catch{return json(res,400,{error:'Invalid request'})}const port=Number(x.port),p=String(x.path||''),method=String(x.method||'GET').toUpperCase();if(!ALLOWED_PORTS.has(port)||!/^\/(v1\/(models|chat\/completions)|api\/(tags|chat))$/.test(p)||!['GET','POST'].includes(method))return json(res,400,{error:'Target not allowed'});const payload=method==='POST'?JSON.stringify(x.body||{}):null,headers={Accept:'application/json'};if(payload)headers['Content-Type']='application/json';if(typeof x.authorization==='string'&&x.authorization.length<=512&&x.authorization)headers.Authorization='Bearer '+x.authorization;const up=http.request({host:'127.0.0.1',port,path:p,method,headers,timeout:method==='POST'?125000:2500},r=>{let n=0,a=[];r.on('data',b=>{n+=b.length;if(n>5242880){up.destroy(Error('Response too large'));return}a.push(b)});r.on('end',()=>{res.writeHead(r.statusCode||502,{'Content-Type':r.headers['content-type']||'application/json','Cache-Control':'no-store'});res.end(Buffer.concat(a))})});up.on('timeout',()=>up.destroy(Error('Engine timeout')));up.on('error',e=>{if(!res.headersSent)json(res,502,{error:e.message})});if(payload)up.write(payload);up.end()})().catch(e=>{if(!res.headersSent)json(res,500,{error:e.message})})}
function searchWeb(req,res){(async()=>{try{
 const x=JSON.parse(await body(req,16384)),q=typeof x.query==='string'?x.query.trim():'';
 if(q.length<2||q.length>300)return json(res,400,{error:'Escribe una búsqueda de 2 a 300 caracteres.'});
 const target='https://html.duckduckgo.com/html/?q='+encodeURIComponent(q);
 const response=await fetch(target,{headers:{'User-Agent':'AURA-AI/0.5.12 (web search)','Accept':'text/html'},signal:AbortSignal.timeout(12000),redirect:'follow'});
 if(!response.ok)throw Error('El buscador respondió HTTP '+response.status);
 const markup=(await response.text()).slice(0,2_000_000);
 const decode=s=>String(s||'').replace(/<[^>]*>/g,' ').replace(/&amp;/g,'&').replace(/&quot;/g,'"').replace(/&#x27;|&#39;/g,"'").replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/\s+/g,' ').trim();
 const results=[],re=/<a[^>]*class=["'][^"']*result__a[^"']*["'][^>]*href=["']([^"']+)["'][^>]*>([\s\S]*?)<\/a>/gi;
 let match;
 while((match=re.exec(markup))&&results.length<8){
  let url=match[1].replace(/&amp;/g,'&');
  try{const parsed=new URL(url,'https://html.duckduckgo.com');if(parsed.hostname.endsWith('duckduckgo.com')&&parsed.searchParams.has('uddg'))url=decodeURIComponent(parsed.searchParams.get('uddg'));}catch{}
  try{const u=new URL(url);if(!['http:','https:'].includes(u.protocol))continue;
   const tail=markup.slice(re.lastIndex,re.lastIndex+1800),sm=tail.match(/class=["'][^"']*result__snippet[^"']*["'][^>]*>([\s\S]*?)<\/(?:a|div|td)/i);
   results.push({title:decode(match[2]).slice(0,240),url:u.href,snippet:decode(sm?.[1]||'').slice(0,600)});
  }catch{}
 }
 return json(res,200,{query:q,provider:'DuckDuckGo HTML',results,checkedAt:new Date().toISOString(),notice:'Resultados externos; comprueba la fecha y la fuente original antes de tomar decisiones.'});
 }catch(e){return json(res,502,{error:'No se pudo completar la búsqueda: '+e.message})}})()}
function auditProject(req,res){(async()=>{try{
 const x=JSON.parse(await body(req,10485760));
 if(!x||!Array.isArray(x.files)||x.files.length<1||x.files.length>25)return json(res,400,{error:'Proyecto inválido: se permiten de 1 a 25 archivos.'});
 const issues=[],seen=new Set();let total=0;
 const patterns=[
  ['Posible clave API',/\\b(?:api[_-]?key|secret[_-]?key)\\s*[:=]\\s*['"][^'"]{8,}/i],
  ['Posible token',/\\b(?:access[_-]?token|refresh[_-]?token)\\s*[:=]\\s*['"][^'"]{8,}/i],
  ['Clave privada',/-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----/]
 ];
 for(let i=0;i<x.files.length;i++){const f=x.files[i];if(!f||typeof f.path!=='string'||typeof f.content!=='string'){issues.push('Archivo '+i+': formato inválido');continue}
  const rel=f.path.replace(/\\\\/g,'/'),parts=rel.split('/'),key=rel.toLowerCase();
  if(!rel||rel.startsWith('/')||/^[A-Za-z]:/.test(rel)||parts.some(s=>!s||s==='.'||s==='..'||/[<>:"|?*]/.test(s)||/[\\u0000-\\u001f]/.test(s)||/[. ]$/.test(s)||/^(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\\..*)?$/i.test(s)))issues.push(rel+': ruta no permitida');
  if(/\\.(exe|dll|msi|bat|cmd|ps1|com|scr|lnk)$/i.test(rel))issues.push(rel+': tipo ejecutable o instalador bloqueado');
  if(seen.has(key))issues.push(rel+': ruta duplicada');seen.add(key);
  const bytes=Buffer.byteLength(f.content,'utf8');total+=bytes;if(bytes>500000)issues.push(rel+': supera 500 KB');
  for(const [label,re] of patterns)if(re.test(f.content))issues.push(rel+': '+label+' detectada');
 }
 if(total>8000000)issues.push('Proyecto superior a 8 MB');
 return json(res,200,{ok:issues.length===0,files:x.files.length,totalBytes:total,issues,notice:'Auditoría estática heurística: no ejecuta código y no garantiza detectar todos los riesgos.'});
 }catch(e){return json(res,400,{error:'No se pudo revisar el proyecto: '+e.message})}})()}
function exportProject(req,res){(async()=>{let staging=null;try{
 const x=JSON.parse(await body(req,10485760));
 if(!x||typeof x.name!=='string'||!Array.isArray(x.files)||x.files.length<1||x.files.length>25)return json(res,400,{error:'Proyecto inválido: se permiten de 1 a 25 archivos.'});
 const safeName=x.name.normalize('NFKD').replace(/[^a-zA-Z0-9_-]+/g,'-').replace(/^-+|-+$/g,'').slice(0,48)||'AURA-Proyecto';
 const root=path.resolve(app.getPath('documents'),'AURA AI Projects'),dest=path.resolve(root,safeName);
 if(!dest.startsWith(root+path.sep))return json(res,400,{error:'Nombre de proyecto inválido.'});
 const prepared=[],seen=new Set();let total=0;
 for(const f of x.files){
  if(!f||typeof f.path!=='string'||typeof f.content!=='string'||Buffer.byteLength(f.content,'utf8')>500000)return json(res,400,{error:'Archivo inválido o supera 500 KB.'});
  const rel=f.path.replace(/\\/g,'/'),parts=rel.split('/');
  if(!rel||rel.startsWith('/')||/^[A-Za-z]:/.test(rel)||parts.some(s=>!s||s==='.'||s==='..'||/[<>:"|?*]/.test(s)||/[\u0000-\u001f]/.test(s)||/[. ]$/.test(s)||/^(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?$/i.test(s)))return json(res,400,{error:'Ruta de archivo no permitida: '+rel});
  if(/\.(exe|dll|msi|bat|cmd|ps1|com|scr|lnk)$/i.test(rel))return json(res,400,{error:'No se permiten ejecutables ni scripts de instalación: '+rel});
  const key=rel.toLowerCase();if(seen.has(key))return json(res,400,{error:'Ruta duplicada: '+rel});seen.add(key);
  total+=Buffer.byteLength(f.content,'utf8');if(total>8000000)return json(res,413,{error:'El proyecto supera 8 MB.'});
  prepared.push({rel,content:f.content});
 }
 if(fs.existsSync(dest))return json(res,409,{error:'Ya existe una carpeta con ese nombre. Cambia el nombre del proyecto para evitar sobrescribir archivos.'});
 fs.mkdirSync(root,{recursive:true});staging=fs.mkdtempSync(path.join(root,'.aura-staging-'));
 for(const f of prepared){const out=path.resolve(staging,f.rel);if(!out.startsWith(staging+path.sep))throw Error('Ruta fuera del proyecto.');fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,f.content,'utf8')}
 if(typeof x.instructions==='string')fs.writeFileSync(path.join(staging,'AURA-INSTRUCCIONES.txt'),x.instructions.slice(0,20000),'utf8');
 if(typeof x.tests==='string')fs.writeFileSync(path.join(staging,'AURA-PRUEBAS.txt'),x.tests.slice(0,20000),'utf8');
 fs.renameSync(staging,dest);staging=null;
 return json(res,200,{directory:dest,files:prepared.length});
 }catch(e){if(staging)try{fs.rmSync(staging,{recursive:true,force:true})}catch{}return json(res,400,{error:e.message})}})()}
function startLanSync(){return new Promise((resolve)=>{lanSyncServer=http.createServer(async(req,res)=>{if(!isPrivateLanAddress(req.socket.remoteAddress))return json(res,403,{error:'Solo se permiten conexiones desde redes privadas.'});if(req.method==='OPTIONS'){res.writeHead(204,{'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'Authorization,Content-Type','Access-Control-Allow-Methods':'GET,PUT,OPTIONS'});return res.end()}if(req.headers.authorization!=='Bearer '+syncToken)return json(res,401,{error:'Código de vinculación incorrecto'});if(req.url!=='/state')return json(res,404,{error:'Not found'});if(req.method==='GET')return json(res,200,readSyncState());if(req.method==='PUT'){try{const x=JSON.parse(await body(req,5*1024*1024));return json(res,200,writeSyncState(x))}catch(e){return json(res,400,{error:e.message})}}return res.writeHead(405).end()});lanSyncServer.once('error',()=>resolve(false));lanSyncServer.listen(SYNC_PORT,'0.0.0.0',()=>resolve(true))})}
function startServer(){return new Promise((resolve,reject)=>{server=http.createServer((req,res)=>{let p;try{p=decodeURIComponent(new URL(req.url,appOrigin).pathname)}catch{return res.writeHead(400).end()}if(p==='/api/sync/info'&&req.method==='GET')return json(res,200,{port:SYNC_PORT,addresses:lanAddresses(),token:syncToken,available:!!lanSyncServer?.listening});if(p==='/api/sync/state'&&req.method==='GET')return json(res,200,readSyncState());if(p==='/api/sync/state'&&req.method==='POST'){(async()=>{try{return json(res,200,writeSyncState(JSON.parse(await body(req,5*1024*1024))))}catch(e){return json(res,400,{error:e.message})}})();return}if(p==='/api/engine'&&req.method==='POST')return proxy(req,res);if(p==='/api/search'&&req.method==='POST')return searchWeb(req,res);if(p==='/api/setup/status'&&req.method==='GET')return json(res,200,setupStatus());if(p==='/api/project/audit'&&req.method==='POST')return auditProject(req,res);if(p==='/api/project/export'&&req.method==='POST')return exportProject(req,res);if(p==='/api/setup/ollama'&&req.method==='POST'){if(process.platform!=='win32')return json(res,400,{error:'La instalación automática de Ollama está disponible en Windows.'});try{return json(res,202,startOllamaSetup())}catch(e){return json(res,500,{error:e.message})}}if(req.method!=='GET'&&req.method!=='HEAD')return res.writeHead(405,{Allow:'GET, HEAD, POST'}).end();if(p==='/health')return json(res,200,{app:'AURA AI',status:'ok'});if(p==='/')p='/index.html';const f=path.resolve(WEB_ROOT,'.'+p);if(!f.startsWith(WEB_ROOT+path.sep)||!fs.existsSync(f)||!fs.statSync(f).isFile())return res.writeHead(404).end();res.writeHead(200,{'Content-Type':MIME[path.extname(f).toLowerCase()]||'application/octet-stream','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Content-Security-Policy':csp()});if(req.method==='HEAD')return res.end();fs.createReadStream(f).pipe(res)});server.once('error',reject);server.listen(0,HOST,()=>{appOrigin='http://'+HOST+':'+server.address().port;resolve()})})}
async function createWindow(){mainWindow=new BrowserWindow({width:1440,height:940,minWidth:900,minHeight:640,title:'AURA AI',backgroundColor:'#10131d',autoHideMenuBar:true,webPreferences:{nodeIntegration:false,contextIsolation:true,sandbox:true,webviewTag:false,devTools:!app.isPackaged}});mainWindow.webContents.setWindowOpenHandler(({url})=>{try{const u=new URL(url);if(['https:','http:'].includes(u.protocol))shell.openExternal(u.href)}catch{}return{action:'deny'}});mainWindow.webContents.on('will-navigate',(e,url)=>{if(!url.startsWith(appOrigin+'/'))e.preventDefault()});await mainWindow.loadURL(appOrigin+'/');mainWindow.on('closed',()=>mainWindow=null)}
app.whenReady().then(async()=>{try{await startLanSync();await startServer();await createWindow()}catch(e){await dialog.showMessageBox({type:'error',title:'AURA AI no pudo iniciar',message:'No se pudo iniciar el servidor local.',detail:e.message});app.quit()}});
app.on('activate',()=>{if(BrowserWindow.getAllWindows().length===0&&server)createWindow()});app.on('before-quit',()=>{if(server)server.close();if(lanSyncServer)lanSyncServer.close()});app.on('window-all-closed',()=>{if(process.platform!=='darwin')app.quit()});