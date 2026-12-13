#!/usr/bin/env python3
# Remote STB - Deki_niswara
import socket,threading,subprocess,json,os,time,shutil
CFG=os.environ.get('REMOTE_STB_CFG','/etc/remote-stb')
PORT=int(os.environ.get('REMOTE_STB_PORT','8787'))
def default_iface():
 for l in subprocess.getoutput('ip -o route show default').splitlines():
  q=l.split()
  if 'dev' in q:return q[q.index('dev')+1]
 return ''
def ifaces():
 try:return [x for x in sorted(os.listdir('/sys/class/net')) if x!='lo']
 except:return []
def wan_lan():
 w=default_iface(); eth=[x for x in ifaces() if x.startswith(('eth','en'))]
 if not w:w=eth[0] if eth else ''
 lan=next((x for x in eth if x!=w),'')
 return w,lan
def wlan_iface():
 return next((x for x in ifaces() if os.path.exists(f'/sys/class/net/{x}/wireless') or x.startswith('wlan')),'')

def read(p,d=''):
 try:return open(p).read().strip()
 except:return d
def iface(n):
 ip=''
 for l in subprocess.getoutput("ip -o -4 a").splitlines():
  p=l.split()
  if p[1]==n:ip=p[3].split('/')[0]
 return {"name":n,"ip":ip,"carrier":read(f"/sys/class/net/{n}/carrier",'0')=='1',"speed":read(f"/sys/class/net/{n}/speed",''),"rx":int(read(f"/sys/class/net/{n}/statistics/rx_bytes",'0') or 0),"tx":int(read(f"/sys/class/net/{n}/statistics/tx_bytes",'0') or 0),"mac":read(f"/sys/class/net/{n}/address",'')}
def stats():
 m={}
 for l in open('/proc/meminfo'):
  p=l.split()
  if p[0] in ('MemTotal:','MemAvailable:'):m[p[0]]=int(p[1])
 cpu=[int(x) for x in open('/proc/stat').readline().split()[1:]]
 temp=''
 for i in range(6):
  t=read(f'/sys/class/thermal/thermal_zone{i}/temp')
  if t:temp=round(int(t)/1000);break
 st=os.statvfs('/')
 svc={s:subprocess.getoutput(f"systemctl is-active {s}")=='active' for s in ['AdGuardHome','cloudflared-remote-stb','remote-stb-terminal','remote-stb']}; w,l=wan_lan()
 return {"wan":iface(w),"lan":iface(l),"uptime":int(float(open('/proc/uptime').read().split()[0])),"ram":round(100*(m['MemTotal:']-m['MemAvailable:'])/m['MemTotal:']),"cpu_total":sum(cpu),"cpu_idle":cpu[3]+cpu[4],"temp":temp,"disk":round(100*(st.f_blocks-st.f_bavail)/st.f_blocks),"svc":svc,"wifi":wifi_status(),"time":time.time()}
HTML=r'''<!doctype html><html lang=id><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Remote STB</title><style>
*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,sans-serif;background:radial-gradient(900px 500px at 50% -10%,#164e63,transparent),#050816;color:#eef6ff;min-height:100vh}.w{max-width:980px;margin:auto;padding:26px 16px 40px}h1{margin:0;font-size:34px;letter-spacing:-1px}.sub{color:#8ea6c7;margin:5px 0 22px}.live{color:#34d399}.card{background:linear-gradient(145deg,#111a33dd,#0a1024dd);border:1px solid #26365e;border-radius:24px;padding:20px;box-shadow:0 20px 60px #0008}.flow{display:grid;grid-template-columns:1fr 34px 1.35fr 34px 1fr;align-items:center;gap:6px;text-align:center}.node{padding:16px 8px;border:1px solid #2b3d68;border-radius:18px;background:#0d1730}.node b{display:block;font-size:14px}.node span{font-size:11px;color:#8ea6c7}.arrow{color:#22d3ee;font-size:24px;text-shadow:0 0 14px #22d3ee}.stb{background:linear-gradient(160deg,#1e293b,#090f22);border:1px solid #3b82f6;border-radius:20px;padding:14px 10px;box-shadow:0 0 35px #0ea5e955}.ports{display:flex;justify-content:center;gap:22px;margin-top:12px}.port{width:92px}.jack{height:58px;border:3px solid #94a3b8;border-radius:7px;background:linear-gradient(#020617,#172033);position:relative;box-shadow:inset 0 0 18px #000}.jack:before{content:"";position:absolute;left:12px;right:12px;top:7px;height:17px;background:repeating-linear-gradient(90deg,#facc15 0 4px,transparent 4px 8px);opacity:.9}.jack:after{content:"";position:absolute;left:24px;right:24px;bottom:0;height:12px;border:2px solid #64748b;border-bottom:0;border-radius:5px 5px 0 0}.led{position:absolute;top:-8px;width:11px;height:11px;border-radius:50%;background:#334155;z-index:2}.l{left:5px}.r{right:5px}.on .l{background:#22c55e;box-shadow:0 0 16px #22c55e}.on .r{background:#f59e0b;box-shadow:0 0 16px #f59e0b;animation:blink .55s infinite alternate}@keyframes blink{to{opacity:.25}}.plabel{font-size:11px;font-weight:800;margin-top:8px}.pstate{font-size:10px;color:#8ea6c7}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin-top:14px}.k{font-size:11px;text-transform:uppercase;letter-spacing:1.5px;color:#7dd3fc}.big{font-size:29px;font-weight:850;margin:8px 0;word-break:break-all}.mut{color:#8ea6c7;font-size:13px}button,a.btn{border:0;background:linear-gradient(90deg,#06b6d4,#3b82f6);color:white;padding:12px 18px;border-radius:13px;font-weight:800;text-decoration:none;display:inline-block;cursor:pointer}.bar{height:8px;background:#1e293b;border-radius:9px;overflow:hidden}.bar i{display:block;height:100%;background:linear-gradient(90deg,#22d3ee,#34d399);width:0;transition:.5s}.row{display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px solid #1e2b4d;font-size:14px}.dot{width:10px;height:10px;border-radius:50%;background:#475569;display:inline-block}.dot.on{background:#22c55e;box-shadow:0 0 12px #22c55e}.actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}@media(max-width:650px){.flow{grid-template-columns:1fr}.arrow{transform:rotate(90deg);height:24px}h1{font-size:30px}}
.router{width:150px;margin:4px auto 10px;position:relative;padding-top:48px}.ant{position:absolute;top:0;width:7px;height:58px;background:linear-gradient(90deg,#334155,#cbd5e1,#334155);border-radius:6px;transform-origin:bottom}.ant:before{content:"";position:absolute;top:-5px;left:0;width:7px;height:12px;border-radius:6px;background:#e2e8f0}.a1{left:18px;transform:rotate(-18deg)}.a2{left:72px}.a3{right:18px;transform:rotate(18deg)}.rbody{height:58px;border-radius:16px 16px 20px 20px;background:linear-gradient(165deg,#475569,#111827 55%,#020617);border:1px solid #64748b;box-shadow:0 14px 25px #0009,inset 0 2px 3px #ffffff55;position:relative}.rbody:before{content:"";position:absolute;left:18px;right:18px;top:12px;height:5px;border-radius:5px;background:repeating-linear-gradient(90deg,#020617 0 8px,transparent 8px 13px)}.rleds{position:absolute;left:0;right:0;bottom:12px;display:flex;justify-content:center;gap:12px}.rleds i{width:8px;height:8px;border-radius:50%;background:#334155}.ron .rleds i{background:#22c55e;box-shadow:0 0 12px #22c55e}.ron .rleds i:nth-child(3){background:#22d3ee;box-shadow:0 0 12px #22d3ee;animation:blink .5s infinite alternate}.wifi{position:absolute;top:2px;left:50%;transform:translateX(-50%);color:#22d3ee;font-size:22px;text-shadow:0 0 14px #22d3ee;opacity:.25}.ron .wifi{opacity:1}.wifitop{display:flex;align-items:center;gap:18px;flex-wrap:wrap}.switch{position:relative;width:104px;height:54px;flex:none;cursor:pointer}.switch input{display:none}.track{position:absolute;inset:0;border-radius:40px;background:#1e293b;border:1px solid #334155;transition:.3s}.track:before{content:"OFF";position:absolute;right:13px;top:17px;font-size:11px;font-weight:900;color:#8ea6c7}.knob{position:absolute;top:5px;left:5px;width:44px;height:44px;border-radius:50%;background:linear-gradient(145deg,#cbd5e1,#64748b);transition:.3s;box-shadow:0 4px 14px #0009}.switch input:checked~.track{background:linear-gradient(90deg,#065f46,#059669);border-color:#34d399;box-shadow:0 0 26px #10b98188}.switch input:checked~.track:before{content:"ON";left:15px;right:auto;color:#d1fae5}.switch input:checked~.knob{left:55px;background:linear-gradient(145deg,#fff,#6ee7b7)}.wform{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}.wform input{flex:1;min-width:160px;padding:13px;border-radius:13px;border:1px solid #2b3d68;background:#070d20;color:#eef6ff;font-size:15px}.logout{float:right;color:#8ea6c7;text-decoration:none;font-size:13px;border:1px solid #26365e;padding:9px 14px;border-radius:11px}</style></head><body><div class=w><h1>Remote STB <span class=live>●</span></h1><div class=sub>Gateway AdGuard · live tiap 2 detik <a class=logout href=/logout>Keluar</a></div>
<div class=card><div class=flow><div class=node><div class=router id=rmain><div class=wifi>≋</div><i class="ant a1"></i><i class="ant a2"></i><i class="ant a3"></i><div class=rbody><div class=rleds><i></i><i></i><i></i><i></i><i></i></div></div></div><b>Router Utama</b><span>internet masuk</span></div><div class=arrow>➜</div><div class=stb><b>STB</b><div class=ports><div class=port id=pwan><div class=jack><i class="led l"></i><i class="led r"></i></div><div class=plabel>WAN</div><div class=pstate id=swan>-</div></div><div class=port id=plan><div class=jack><i class="led l"></i><i class="led r"></i></div><div class=plabel>LAN · KELUAR</div><div class=pstate id=slan>-</div></div></div></div><div class=arrow>➜</div><div class=node><div class=router id=rdist><div class=wifi>≋</div><i class="ant a1"></i><i class="ant a2"></i><i class="ant a3"></i><div class=rbody><div class=rleds><i></i><i></i><i></i><i></i><i></i></div></div></div><b>Router Penyebaran</b><span>wifi no iklan</span></div></div></div>
<div class=card style="margin-top:14px"><div class=wifitop><div style="flex:1;min-width:220px"><div class=k>WiFi STB · Hotspot</div><div class=big id=wifistate>-</div><div class=mut id=wifiinfo></div></div><label class=switch><input type=checkbox id=wifiswitch onchange=toggleWifi(this)><span class=track></span><span class=knob></span></label></div><div class=wform><input id=ssid maxlength=32 placeholder="Nama WiFi"><input id=wpass type=password placeholder="Sandi hotspot (min. 8)"><button onclick=saveWifi()>Simpan</button></div><div class=mut id=wifimsg style="margin-top:10px"></div></div>
<div class=grid><div class=card><div class=k>DNS untuk HP</div><div class=big id=dns>-</div><button onclick="navigator.clipboard.writeText(dns.textContent);this.textContent='Tersalin ✓'">Salin DNS</button><div class=mut id=waninfo style="margin-top:10px"></div></div>
<div class=card><div class=k>LAN keluar</div><div class=big id=lanip>-</div><div class=mut id=laninfo></div><div class=actions><a class=btn href=/terminal/>Terminal</a><a class=btn href=/adguard/>AdGuard</a></div></div>
<div class=card><div class=k>Traffic WAN</div><div class=big id=down>-</div><div class=mut id=up></div></div>
<div class=card><div class=k>Sistem</div><div id=sys></div></div>
<div class=card><div class=k>Layanan</div><div id=svc></div></div></div><style>details.card{margin-top:14px}details summary{cursor:pointer;font-weight:850;font-size:18px;list-style:none}details summary::-webkit-details-marker{display:none}.fgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin-top:16px}.fbox{border:1px solid #26365e;border-radius:18px;padding:16px;background:#0a1228}.fbox button{padding:9px 13px;font-size:13px;margin:3px 2px}.fbox input,.fbox select{padding:10px;border-radius:11px;border:1px solid #2b3d68;background:#070d20;color:#eef6ff;max-width:100%}pre.log{white-space:pre-wrap;word-break:break-all;max-height:240px;overflow:auto;font-size:11px;color:#a5c4e8;background:#050a18;border-radius:12px;padding:12px}.danger{background:linear-gradient(90deg,#dc2626,#f97316)!important}.ghost{background:#1e293b!important}</style>
<details class=card id=fitur><summary>⚙ Kontrol &amp; Fitur <span class=mut>— ketuk untuk buka</span></summary><div class=fgrid>
<div class=fbox><div class=k>Perangkat nyambung</div><div id=devices class=mut style="margin-top:8px">Memuat…</div><button class=ghost onclick=loadFeatures()>Muat ulang</button></div>
<div class=fbox><div class=k>Internet</div><div style="margin-top:10px"><input id=pinghost value=1.1.1.1 size=14> <button onclick=doPing()>Ping</button><button onclick=doSpeed()>Speedtest</button></div><div id=netmsg class=mut style="margin-top:8px">Speedtest ringan lewat Cloudflare, bukan aplikasi berat.</div><canvas id=tgraph width=300 height=80 style="width:100%;margin-top:10px"></canvas><div class=mut>Grafik traffic WAN, sampel tiap 30 detik.</div></div>
<div class=fbox><div class=k>Layanan</div><div id=svcbtns style="margin-top:8px"></div><div style="margin-top:10px"><select id=logsvc></select> <button class=ghost onclick=doLogs()>Lihat log</button></div><pre class=log id=logbox style="display:none"></pre></div>
<div class=fbox><div class=k>Backup &amp; daya</div><div style="margin-top:10px"><a class=btn style="padding:9px 13px;font-size:13px" href=/api/backup>Unduh backup</a> <label class=mut>Restore <input type=file id=restorefile accept=.json onchange=doRestore(this)></label></div><div class=mut style="margin:8px 0">Backup tanpa sandi admin dan sandi WiFi.</div><button class=danger onclick=doPower('reboot')>Reboot STB</button><button class=danger onclick=doPower('shutdown')>Matikan</button><div id=fmsg class=mut style="margin-top:8px"></div></div>
</div></details>
</div><script>
let prev=null,csrf='',wbusy=false;const $=id=>document.getElementById(id),fmt=n=>n>1048576?(n/1048576).toFixed(1)+' MB/s':(n/1024).toFixed(0)+' KB/s';

async function post(u,o){let r=await fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...o,csrf})});return r.json()}
async function toggleWifi(el){if(wbusy)return;wbusy=true;$('wifimsg').textContent=el.checked?'Menyalakan WiFi…':'Mematikan WiFi…';try{let d=await post('/api/wifi',{on:el.checked});$('wifimsg').textContent=d.ok?(el.checked?'WiFi nyala ✓':'WiFi mati'):(d.error||'Gagal')}catch(e){$('wifimsg').textContent='Gagal nyambung'}wbusy=false;tick()}
async function saveWifi(){let d=await post('/api/wifi/config',{ssid:$('ssid').value,password:$('wpass').value});$('wifimsg').textContent=d.ok?'Tersimpan ✓ Sekarang geser switch ke ON.':(d.error||'Gagal');if(d.ok)$('wpass').value='';tick()}
async function tick(){try{let d=await(await fetch('/api')).json();
csrf=d.csrf||csrf;let wf=d.wifi;if(wf&&!wbusy){$('wifiswitch').checked=wf.on;$('wifiswitch').disabled=!wf.supported;$('wifistate').textContent=wf.on?'≋ '+wf.ssid:'WiFi Mati';$('wifistate').style.color=wf.on?'#34d399':'#eef6ff';$('wifiinfo').textContent=(wf.supported?(wf.iface+' siap'):(wf.reason||'WiFi tidak mendukung hotspot'))+' · AP '+(wf.ap_supported?'bisa':'tidak')+(wf.on?' · '+wf.clients+' perangkat · DNS AdGuard':'')+(wf.configured?'':' · atur sandi hotspot dulu');if(document.activeElement.id!=='ssid')$('ssid').value=wf.ssid}

$('pwan').className='port '+(d.wan.carrier?'on':'');$('plan').className='port '+(d.lan.carrier?'on':'');
$('rmain').className='router '+(d.wan.carrier?'ron':'');$('rdist').className='router '+(d.lan.carrier?'ron':'');$('swan').textContent=d.wan.carrier?'● nancep '+(d.wan.speed>0?d.wan.speed+' Mbps':''):'kosong';$('slan').textContent=d.lan.carrier?'● nancep '+(d.lan.speed>0?d.lan.speed+' Mbps':''):'belum nancep';
$('dns').textContent=d.wan.ip||'-';$('waninfo').textContent=(d.wan.name||'WAN')+' · '+d.wan.mac;$('lanip').textContent=d.lan.ip||'-';$('laninfo').textContent=d.lan.name?(d.lan.carrier?d.lan.name+' nancep':d.lan.name+' belum nancep'):'tidak ada LAN kedua';
let cpu='-';if(prev){let dt=d.time-prev.time;$('down').textContent='↓ '+fmt(Math.max(0,d.wan.rx-prev.wan.rx)/dt);$('up').textContent='↑ '+fmt(Math.max(0,d.wan.tx-prev.wan.tx)/dt);let t=d.cpu_total-prev.cpu_total,i=d.cpu_idle-prev.cpu_idle;cpu=t?Math.round(100*(t-i)/t):0}
let u=d.uptime,up=Math.floor(u/3600)+'j '+Math.floor(u%3600/60)+'m';
$('sys').innerHTML=[['CPU',cpu],['RAM',d.ram],['SD',d.disk]].map(x=>`<div class=row><span>${x[0]}</span><b>${x[1]}%</b></div><div class=bar><i style="width:${x[1]}%"></i></div>`).join('')+`<div class=row><span>Suhu</span><b>${d.temp||'-'}°C</b></div><div class=row><span>Hidup</span><b>${up}</b></div>`;
$('svc').innerHTML=Object.entries(d.svc).map(x=>`<div class=row><span>${{AdGuardHome:'AdGuard','cloudflared-remote-stb':'Tunnel','remote-stb-terminal':'Terminal','remote-stb':'Dashboard'}[x[0]]}</span><i class="dot ${x[1]?'on':''}"></i></div>`).join('');prev=d}catch(e){}}
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function act(o){return post('/api/action',o)}
async function loadFeatures(){try{let d=await(await fetch('/api/features')).json();
$('devices').innerHTML=d.devices.length?d.devices.map(x=>`<div class=row><span><b>${esc(x.name||x.ip||x.mac)}</b><br><small>${esc(x.ip)} · ${esc(x.mac)} · ${esc(x.iface)}</small></span>${x.wifi?`<button class=ghost onclick="kick('${esc(x.mac)}')">Tendang</button>`:''}</div>`).join(''):'Belum ada perangkat terdeteksi di hotspot/LAN.';
$('svcbtns').innerHTML=d.services.map(s=>`<button class=ghost onclick="restartSvc('${s.id}','${esc(s.label)}')">↻ ${esc(s.label)}</button>`).join('')||'<span class=mut>Layanan tidak terdeteksi.</span>';
let cur=$('logsvc').value;$('logsvc').innerHTML=d.services.map(s=>`<option value=${s.id}>${esc(s.label)}</option>`).join('');if(cur)$('logsvc').value=cur;
drawGraph(d.traffic)}catch(e){}}
function drawGraph(t){let c=$('tgraph'),g=c.getContext('2d');g.clearRect(0,0,300,80);if(!t||t.length<2){g.fillStyle='#8ea6c7';g.fillText('Data grafik lagi dikumpulkan…',8,42);return}let m=Math.max(...t.map(x=>Math.max(x[1],x[2])),1);
[[1,'#22d3ee'],[2,'#34d399']].forEach(([i,col])=>{g.strokeStyle=col;g.lineWidth=2;g.beginPath();t.forEach((x,j)=>{let px=j/(t.length-1)*292+4,py=74-x[i]/m*66;j?g.lineTo(px,py):g.moveTo(px,py)});g.stroke()})}
async function kick(mac){if(!confirm('Tendang '+mac+' dari WiFi?'))return;let d=await act({action:'kick',mac});$('fmsg').textContent=d.ok?'Perangkat ditendang ✓':(d.error||'Gagal');loadFeatures()}
async function restartSvc(id,label){if(!confirm('Restart '+label+'?'))return;$('fmsg').textContent='Restart '+label+'…';try{let d=await act({action:'restart',service:id});$('fmsg').textContent=d.ok?label+' direstart ✓':(d.error||'Gagal')}catch(e){$('fmsg').textContent='Koneksi sempat putus, cek lagi sebentar.'}setTimeout(()=>{tick();loadFeatures()},2500)}
async function doPing(){$('netmsg').textContent='Ping…';let d=await act({action:'ping',host:$('pinghost').value});$('netmsg').textContent=d.ok?d.result:(d.error||'Gagal')}
async function doSpeed(){$('netmsg').textContent='Speedtest jalan, tunggu…';try{let d=await act({action:'speedtest'});$('netmsg').textContent=d.ok?`↓ ${d.down} Mbps · ↑ ${d.up} Mbps (${d.method})`:(d.error||'Gagal')}catch(e){$('netmsg').textContent='Speedtest gagal nyambung.'}}
async function doLogs(){let d=await act({action:'logs',service:$('logsvc').value});$('logbox').style.display='block';$('logbox').textContent=d.ok?d.log:(d.error||'Gagal')}
async function doRestore(el){if(!el.files[0])return;try{let b=JSON.parse(await el.files[0].text());if(!confirm('Restore setting dari backup ini?'))return;let d=await act({action:'restore',backup:b});$('fmsg').textContent=d.ok?(d.message||'Restore beres ✓'):(d.error||'Gagal')}catch(e){$('fmsg').textContent='File backup tidak valid.'}el.value='';tick()}
async function doPower(a){let word=a=='reboot'?'REBOOT':'MATIKAN';let v=prompt(a=='reboot'?'STB akan reboot dan putus sebentar. Ketik REBOOT:':'STB akan mati dan harus dinyalakan manual. Ketik MATIKAN:');if(v!==word)return;let d=await act({action:a,confirm:v});$('fmsg').textContent=d.ok?'Perintah dikirim.':(d.error||'Gagal')}
loadFeatures();setInterval(loadFeatures,30000);
tick();setInterval(tick,2000)
</script></body></html>'''
import hashlib,secrets,urllib.parse,hmac,re,signal,http.client
SESSIONS={};FAILS={};LOCK=threading.Lock()
def jload(p,d=None):
 try:return json.load(open(p))
 except:return d or {}
def jsave(p,o):
 os.makedirs(CFG,exist_ok=True);open(p,'w').write(json.dumps(o));os.chmod(p,0o600)
def run(*a):return subprocess.run(a,capture_output=True,text=True)
def wifi_cfg():return jload(CFG+'/wifi.json',{'ssid':'Remote-STB','enabled':False})
def wifi_status():
 n=wlan_iface(); c=wifi_cfg()
 apsup=bool(n and re.search(r'^\s*\* AP\s*$',subprocess.getoutput('iw list 2>/dev/null'),re.M))
 tools=bool(shutil.which('hostapd') and shutil.which('dnsmasq') and shutil.which('iw'))
 iw=subprocess.getoutput(f'iw dev {n} info 2>/dev/null') if n else ''
 ap='type AP' in iw
 clients=len(re.findall(r'^Station ',subprocess.getoutput(f'iw dev {n} station dump 2>/dev/null'),re.M)) if ap else 0
 reason='' if (n and apsup and tools) else ('WiFi tidak terdeteksi' if not n else 'Driver WiFi tidak mendukung mode AP' if not apsup else 'hostapd/dnsmasq belum terpasang')
 return {'iface':n,'wlan':bool(n),'ap_supported':apsup,'supported':bool(n and apsup and tools),'reason':reason,'on':ap,'clients':clients,
  'ssid':c.get('ssid','Remote-STB'),'configured':bool(c.get('wpa_psk')),'ip':'192.168.60.1'}
def wifi_on():
 c=wifi_cfg()
 if not c.get('wpa_psk'):return False,'Atur sandi hotspot dulu (minimal 8 karakter).'
 st=wifi_status(); n=st['iface']; w,_=wan_lan()
 if not st['supported']:return False,st['reason']+'. Hotspot tidak bisa dinyalakan di STB ini.'
 if not w or w==n:return False,'Internet utama sedang lewat WiFi yang sama, hotspot tidak dinyalakan supaya STB tidak putus.'
 if shutil.which('nmcli'):run('nmcli','dev','set',n,'managed','no')
 run('rfkill','unblock','wifi')
 run('ip','addr','flush','dev',n);run('ip','addr','add','192.168.60.1/24','dev',n);run('ip','link','set',n,'up')
 conf=("/run/stb-hostapd.conf")
 open(conf,'w').write(f"""interface={n}
driver=nl80211
ssid={c['ssid']}
hw_mode=g
channel=6
ieee80211n=1
wmm_enabled=1
auth_algs=1
wpa=2
wpa_key_mgmt=WPA-PSK
rsn_pairwise=CCMP
wpa_psk={c['wpa_psk']}
country_code=ID
""");os.chmod(conf,0o600)
 run('pkill','-f','stb-hostapd');run('pkill','-f','stb-dnsmasq');time.sleep(.5)
 r=run('hostapd','-B','-P','/run/stb-hostapd.pid',conf)
 if r.returncode!=0:return False,(r.stdout+r.stderr)[-300:]
 open('/run/stb-dnsmasq.conf','w').write(f"port=0\ninterface={n}\nbind-interfaces\ndhcp-range=192.168.60.100,192.168.60.200,255.255.255.0,12h\ndhcp-option=3,192.168.60.1\ndhcp-option=6,192.168.60.1\n")
 run('dnsmasq','-C','/run/stb-dnsmasq.conf','--pid-file=/run/stb-dnsmasq.pid')
 for a in [['-t','nat','-C','POSTROUTING','-o',w,'-j','MASQUERADE'],
           ['-C','FORWARD','-i',n,'-o',w,'-j','ACCEPT'],
           ['-C','FORWARD','-i',w,'-o',n,'-m','conntrack','--ctstate','RELATED,ESTABLISHED','-j','ACCEPT']]:
  if run('iptables',*a).returncode!=0:
   b=list(a);b[b.index('-C')]='-A';run('iptables',*b)
 if jload(CFG+'/config.json').get('antibypass'):
  rules=[['-C','FORWARD','-i',n,'-p','udp','--dport','443','-j','DROP'],['-C','FORWARD','-i',n,'-p','tcp','--dport','853','-j','DROP'],['-C','FORWARD','-i',n,'-p','udp','--dport','853','-j','DROP']]
  if subprocess.getoutput('systemctl is-active AdGuardHome')=='active':
   rules += [['-t','nat','-C','PREROUTING','-i',n,'-p','udp','--dport','53','-j','REDIRECT','--to-ports','53'],['-t','nat','-C','PREROUTING','-i',n,'-p','tcp','--dport','53','-j','REDIRECT','--to-ports','53']]
  for a in rules:
   if run('iptables',*a).returncode!=0:
    b=list(a);b[b.index('-C')]='-I';run('iptables',*b)
 open('/proc/sys/net/ipv4/ip_forward','w').write('1')
 c['enabled']=True;jsave(CFG+'/wifi.json',c)
 time.sleep(1);return wifi_status()['on'],''
def wifi_off():
 run('pkill','-f','stb-hostapd');run('pkill','-f','stb-dnsmasq');time.sleep(.5)
 n=wlan_iface()
 if n:
  run('ip','addr','flush','dev',n);run('ip','link','set',n,'down')
  if shutil.which('nmcli'):run('nmcli','dev','set',n,'managed','yes')
 c=wifi_cfg();c['enabled']=False;jsave(CFG+'/wifi.json',c);return True,''
LOGIN=r'''<!doctype html><html lang=id><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Remote STB</title><style>
*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,sans-serif;background:radial-gradient(900px 500px at 50% -10%,#164e63,transparent),#050816;color:#eef6ff;min-height:100vh;display:grid;place-items:center;padding:18px}.card{width:100%;max-width:400px;background:linear-gradient(145deg,#111a33dd,#0a1024dd);border:1px solid #26365e;border-radius:26px;padding:34px 28px;box-shadow:0 20px 60px #000a,0 0 40px #0ea5e933}h1{margin:0;font-size:32px}.sub{color:#8ea6c7;margin:6px 0 26px}.live{color:#34d399}label{font-size:11px;text-transform:uppercase;letter-spacing:1.5px;color:#7dd3fc}input{width:100%;margin:7px 0 18px;padding:15px;border-radius:14px;border:1px solid #2b3d68;background:#070d20;color:#eef6ff;font-size:16px;outline:none}input:focus{border-color:#22d3ee;box-shadow:0 0 0 3px #22d3ee33}button{width:100%;border:0;background:linear-gradient(90deg,#06b6d4,#3b82f6);color:#fff;padding:16px;border-radius:14px;font-weight:850;font-size:16px;cursor:pointer}.err{background:#450a0a;border:1px solid #ef4444;color:#fecaca;padding:12px;border-radius:12px;margin-bottom:16px;font-size:14px}.foot{text-align:center;color:#5b7194;font-size:12px;margin-top:22px}</style></head>
<body><form class=card method=post action=/login><h1>Remote STB <span class=live>●</span></h1><div class=sub>STB · Gateway AdGuard</div>__ERR__<label>Pengguna</label><input name=user autocomplete=username required autofocus><label>Kata sandi</label><input name=password type=password autocomplete=current-password required><button>Masuk</button><div class=foot>Deki_niswara</div></form></body></html>'''
def pipe(a,b):
 try:
  while True:
   x=a.recv(65536)
   if not x:break
   b.sendall(x)
 except:pass
 try:b.shutdown(socket.SHUT_WR)
 except:pass
def send(c,code,body='',typ='text/html; charset=utf-8',extra=''):
 b=body.encode() if isinstance(body,str) else body
 c.sendall(f"HTTP/1.1 {code}\r\nContent-Type: {typ}\r\nContent-Length: {len(b)}\r\nCache-Control: no-store\r\nX-Content-Type-Options: nosniff\r\nX-Frame-Options: SAMEORIGIN\r\n{extra}Connection: close\r\n\r\n".encode()+b)
import urllib.request
_SVC_GROUPS=[('adguard','AdGuard',['AdGuardHome']),('tunnel','Tunnel',['cloudflared-remote-stb','cloudflared']),('terminal','Terminal',['remote-stb-terminal','ttyd']),('gateway','Gateway',['stb-gateway']),('dashboard','Dashboard',['remote-stb','stb-web'])]
_SVC_CACHE=[0,[]]
def f_services():
 if time.time()-_SVC_CACHE[0]<60:return _SVC_CACHE[1]
 out=[]
 for i,label,units in _SVC_GROUPS:
  for u in units:
   if run('systemctl','cat',u).returncode==0:out.append({'id':i,'label':label,'unit':u});break
 _SVC_CACHE[:]=[time.time(),out];return out
def f_ifaces():
 w=''
 for l in subprocess.getoutput('ip -o route show default').splitlines():
  q=l.split()
  if 'dev' in q:w=q[q.index('dev')+1];break
 try:names=[x for x in sorted(os.listdir('/sys/class/net')) if x!='lo']
 except:names=[]
 wlan=next((x for x in names if os.path.exists(f'/sys/class/net/{x}/wireless') or x.startswith('wlan')),'')
 lan=next((x for x in names if x.startswith(('eth','en')) and x!=w),'')
 return w,lan,wlan
def f_devices():
 w,lan,wlan=f_ifaces(); allowed={x for x in (lan,wlan) if x}; names={}
 for p in ('/var/lib/misc/dnsmasq.leases','/var/lib/dnsmasq/dnsmasq.leases','/run/dnsmasq.leases'):
  for l in read(p).splitlines():
   q=l.split()
   if len(q)>=4 and q[3]!='*':names[q[1].lower()]=q[3]
 try:
  for x in json.load(open('/opt/AdGuardHome/data/leases.json')):
   if isinstance(x,dict) and x.get('hostname'):names[str(x.get('mac','')).lower()]=x['hostname']
 except:pass
 stations=set()
 if wlan:stations={m.lower() for m in re.findall(r'^Station ([0-9a-fA-F:]{17})',subprocess.getoutput(f'iw dev {wlan} station dump 2>/dev/null'),re.M)}
 out={}; 
 for l in subprocess.getoutput('ip -o neigh show').splitlines():
  q=l.split()
  if len(q)<5 or 'dev' not in q or 'lladdr' not in q:continue
  dev=q[q.index('dev')+1]; mac=q[q.index('lladdr')+1].lower()
  if dev not in allowed or q[-1] in ('FAILED','INCOMPLETE'):continue
  out[mac]={'ip':q[0],'mac':mac,'iface':dev,'name':names.get(mac,''),'wifi':mac in stations}
 for mac in stations:
  out.setdefault(mac,{'ip':'','mac':mac,'iface':wlan,'name':names.get(mac,''),'wifi':True})
 return sorted(out.values(),key=lambda x:(x['iface'],x['ip']))
def f_traffic_thread():
 prev=None
 while True:
  try:
   w,_,_=f_ifaces()
   if w:
    rx=int(read(f'/sys/class/net/{w}/statistics/rx_bytes','0') or 0);tx=int(read(f'/sys/class/net/{w}/statistics/tx_bytes','0') or 0);now=time.time()
    if prev and now>prev[0]:
     h=jload(CFG+'/traffic.json',[]); h=h if isinstance(h,list) else []
     h.append([int(now),max(0,round((rx-prev[1])/(now-prev[0]))),max(0,round((tx-prev[2])/(now-prev[0])))])
     jsave(CFG+'/traffic.json',h[-2880:])
    prev=(now,rx,tx)
  except:pass
  time.sleep(30)
threading.Thread(target=f_traffic_thread,daemon=True).start()
def f_json(c,obj,code='200 OK'):return send(c,code,json.dumps(obj),'application/json')
def feature_handle(c,method,p,body,sess):
 if p=='/api/features':
  h=jload(CFG+'/traffic.json',[])
  return f_json(c,{'services':[{'id':s['id'],'label':s['label']} for s in f_services()],'devices':f_devices(),'traffic':(h[-240:] if isinstance(h,list) else [])})
 if p=='/api/backup':
  cfg={k:v for k,v in jload(CFG+'/config.json').items() if k in ('antibypass','adguard')}
  wf=wifi_cfg()
  b={'app':'remote-stb','version':1,'created':int(time.time()),'config':cfg,'wifi':{'ssid':wf.get('ssid',''),'enabled':bool(wf.get('enabled'))},'note':'Tanpa sandi admin dan sandi WiFi.'}
  return send(c,'200 OK',json.dumps(b,indent=2),'application/json','Content-Disposition: attachment; filename="remote-stb-backup.json"\r\n')
 try:q=json.loads(body or b'{}')
 except:q={}
 if method!='POST' or not hmac.compare_digest(str(q.get('csrf','')),sess['csrf']):
  return f_json(c,{'ok':False,'error':'CSRF'},'403 Forbidden')
 a=q.get('action'); svcs={s['id']:s for s in f_services()}
 if a=='restart':
  s=svcs.get(q.get('service'))
  if not s:return f_json(c,{'ok':False,'error':'Layanan tidak terdeteksi.'},'400 Bad Request')
  if s['id'] in ('dashboard','tunnel'):
   threading.Thread(target=lambda:(time.sleep(1),run('systemctl','restart',s['unit'])),daemon=True).start()
   return f_json(c,{'ok':True})
  r=run('systemctl','restart',s['unit'])
  return f_json(c,{'ok':r.returncode==0,'error':(r.stderr or r.stdout)[-300:]},'200 OK' if r.returncode==0 else '400 Bad Request')
 if a in ('reboot','shutdown'):
  if q.get('confirm')!=('REBOOT' if a=='reboot' else 'MATIKAN'):return f_json(c,{'ok':False,'error':'Konfirmasi tidak cocok.'},'400 Bad Request')
  threading.Thread(target=lambda:(time.sleep(1),run('systemctl','reboot' if a=='reboot' else 'poweroff')),daemon=True).start()
  return f_json(c,{'ok':True})
 if a=='kick':
  mac=str(q.get('mac','')).lower(); _,_,wlan=f_ifaces()
  if not wlan or not re.fullmatch(r'[0-9a-f]{2}(:[0-9a-f]{2}){5}',mac):return f_json(c,{'ok':False,'error':'MAC/WiFi tidak valid.'},'400 Bad Request')
  r=run('iw','dev',wlan,'station','del',mac)
  return f_json(c,{'ok':r.returncode==0,'error':(r.stderr or r.stdout)[-300:] or 'Driver tidak mendukung tendang klien.'},'200 OK' if r.returncode==0 else '400 Bad Request')
 if a=='ping':
  host=str(q.get('host','1.1.1.1')).strip()
  if not re.fullmatch(r'[A-Za-z0-9.-]{1,253}',host):return f_json(c,{'ok':False,'error':'Host tidak valid.'},'400 Bad Request')
  r=subprocess.run(['ping','-c','4','-W','2',host],capture_output=True,text=True,timeout=15)
  loss=re.search(r'([\d.]+)% packet loss',r.stdout); avg=re.search(r'= [\d.]+/([\d.]+)/',r.stdout)
  if not avg:return f_json(c,{'ok':False,'error':f'{host} tidak menjawab.'},'400 Bad Request')
  return f_json(c,{'ok':True,'result':f"{host}: rata-rata {avg.group(1)} ms, hilang {loss.group(1) if loss else '?'}%"})
 if a=='speedtest':
  try:
   ua={'User-Agent':'RemoteSTB/1.0'}; t=time.time(); n=0
   with urllib.request.urlopen(urllib.request.Request('https://speed.cloudflare.com/__down?bytes=10000000',headers=ua),timeout=30) as r:
    while True:
     x=r.read(262144)
     if not x:break
     n+=len(x)
   down=n*8/(time.time()-t)/1e6; data=os.urandom(2000000); t=time.time()
   urllib.request.urlopen(urllib.request.Request('https://speed.cloudflare.com/__up',data=data,headers=ua,method='POST'),timeout=30).read()
   up=len(data)*8/(time.time()-t)/1e6
   return f_json(c,{'ok':True,'down':round(down,1),'up':round(up,1),'method':'Cloudflare 10 MB turun / 2 MB naik'})
  except Exception as e:return f_json(c,{'ok':False,'error':'Speedtest gagal: '+str(e)[:160]},'400 Bad Request')
 if a=='logs':
  s=svcs.get(q.get('service'))
  if not s:return f_json(c,{'ok':False,'error':'Layanan tidak terdeteksi.'},'400 Bad Request')
  r=run('journalctl','-u',s['unit'],'-n','60','--no-pager','-o','short-iso')
  return f_json(c,{'ok':True,'log':(r.stdout or r.stderr or 'Log kosong.')[-8000:]})
 if a=='restore':
  b=q.get('backup')
  if not isinstance(b,dict) or b.get('app')!='remote-stb' or b.get('version')!=1:return f_json(c,{'ok':False,'error':'Bukan backup Remote STB yang valid.'},'400 Bad Request')
  cfg=jload(CFG+'/config.json')
  for k in ('antibypass','adguard'):
   if isinstance((b.get('config') or {}).get(k),bool):cfg[k]=b['config'][k]
  if cfg:jsave(CFG+'/config.json',cfg)
  wf=wifi_cfg(); ssid=str((b.get('wifi') or {}).get('ssid','')).strip()[:32]; msg='Restore beres ✓'
  if ssid and ssid!=wf.get('ssid'):
   wf={'ssid':ssid,'enabled':False};msg='Restore beres. Nama WiFi berubah, isi sandi hotspot lagi sebelum dinyalakan.'
  jsave(CFG+'/wifi.json',wf)
  return f_json(c,{'ok':True,'message':msg})
 return f_json(c,{'ok':False,'error':'Aksi tidak dikenal.'},'400 Bad Request')
def adguard_proxy(c,method,path,lines,body):
 # AdGuard Home di subpath /adguard/ (di belakang login admin). Redirect dan
 # cookie ditulis ulang: AdGuard menjawab 302 Location: /login.html yang
 # absolut dari root, jadi pipe mentah akan melempar browser keluar dari
 # /adguard/. Aset dan API UI-nya sendiri relatif (control/...,
 # login.<hash>.js), jadi cukup header ini.
 prefix=path.startswith('/adguard')
 up=(path[len('/adguard'):] or '/') if prefix else path
 if not up.startswith('/'):up='/'+up
 hop={'connection','content-length','transfer-encoding','keep-alive','upgrade','te','trailer','proxy-authorization','proxy-connection','host'}
 H={}
 for l in lines[1:]:
  if ': ' in l:
   k,v=l.split(': ',1)
   if k.lower() in hop:continue
   if k.lower()=='cookie':
    v='; '.join(x for x in v.split('; ') if not x.startswith('stb_session='))
    if not v:continue
   H[k]=v
 conn=http.client.HTTPConnection('127.0.0.1',3000,timeout=60)
 try:
  conn.request(method,up,body=body or None,headers=H)
  r=conn.getresponse(); data=r.read()
 except Exception:
  return send(c,'502 Bad Gateway','AdGuard belum terpasang atau belum jalan.','text/plain; charset=utf-8')
 finally:
  conn.close()
 out=[]
 for k,v in r.getheaders():
  lk=k.lower()
  if lk in hop:continue
  if lk=='location':
   u=urllib.parse.urlparse(v)
   if u.netloc and u.hostname in ('127.0.0.1','localhost'):
    v=u.path+('?'+u.query if u.query else '')
   if v.startswith('/') and not v.startswith('/adguard/'):v='/adguard'+v
  elif lk=='set-cookie' and prefix:
   v=re.sub(r';\s*Path=[^;]*','',v,flags=re.I)+'; Path=/adguard/'
  out.append(f"{k}: {v}\r\n")
 if 300<=r.status<400 and b'href="/' in data and b'href="/adguard/' not in data:
  data=data.replace(b'href="/',b'href="/adguard/')
 head=f"HTTP/1.1 {r.status} {r.reason}\r\n"+''.join(out)+f"Content-Length: {len(data)}\r\nConnection: close\r\n\r\n"
 c.sendall(head.encode('latin-1','replace')+data)
def handle(c,addr):
 try:
  data=b''
  while b'\r\n\r\n' not in data and len(data)<65536:
   x=c.recv(65536)
   if not x:return
   data+=x
  head,_,body=data.partition(b'\r\n\r\n')
  lines=head.decode(errors='ignore').split('\r\n')
  method,path=(lines[0].split(' ')+['/','/'])[:2]
  H={}
  for l in lines[1:]:
   if ': ' in l:k,v=l.split(': ',1);H[k.lower()]=v
  n=int(H.get('content-length',0) or 0)
  while len(body)<n:body+=c.recv(65536)
  ip=H.get('cf-connecting-ip',addr[0])
  cookies={}
  for x in H.get('cookie','').split(';'):
   if '=' in x:k,v=x.strip().split('=',1);cookies[k]=v
  tok=cookies.get('stb_session','');sess=SESSIONS.get(tok)
  if sess and sess['exp']<time.time():SESSIONS.pop(tok,None);sess=None
  p=urllib.parse.urlparse(path).path
  if p=='/login' and method=='POST':
   now=time.time();f=[t for t in FAILS.get(ip,[]) if now-t<600];FAILS[ip]=f
   if len(f)>=5:return send(c,'429 Too Many Requests',LOGIN.replace('__ERR__','<div class=err>Terlalu banyak percobaan. Coba lagi beberapa menit.</div>'))
   q=urllib.parse.parse_qs(body.decode());u=q.get('user',[''])[0];pw=q.get('password',[''])[0]
   a=jload(CFG+'/admin.json')
   ok=False
   if a:
    h=hashlib.pbkdf2_hmac('sha256',pw.encode(),bytes.fromhex(a['salt']),a['iterations']).hex()
    ok=hmac.compare_digest(u,a['user']) and hmac.compare_digest(h,a['hash'])
   if not ok:
    f.append(now);time.sleep(1)
    return send(c,'401 Unauthorized',LOGIN.replace('__ERR__','<div class=err>Pengguna atau kata sandi salah.</div>'))
   FAILS.pop(ip,None);tok=secrets.token_urlsafe(32)
   SESSIONS[tok]={'exp':now+7*86400,'csrf':secrets.token_urlsafe(24)}
   sec='; Secure' if H.get('x-forwarded-proto')=='https' or 'cf-connecting-ip' in H else ''
   return send(c,'303 See Other','','text/plain',f"Location: /\r\nSet-Cookie: stb_session={tok}; HttpOnly; SameSite=Lax; Path=/; Max-Age=604800{sec}\r\n")
  if p=='/login':
   if sess:return send(c,'303 See Other','','text/plain',"Location: /\r\n")
   return send(c,'200 OK',LOGIN.replace('__ERR__',''))
  if not sess:
   if p.startswith('/api'):return send(c,'401 Unauthorized',json.dumps({'error':'login'}),'application/json')
   return send(c,'303 See Other','','text/plain',"Location: /login\r\n")
  if p=='/logout':
   SESSIONS.pop(tok,None)
   return send(c,'303 See Other','','text/plain',"Location: /login\r\nSet-Cookie: stb_session=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0\r\n")
  if p.startswith('/terminal'):
   s=socket.create_connection(('127.0.0.1',7681));s.sendall(head+b'\r\n\r\n'+body)
   threading.Thread(target=pipe,args=(c,s),daemon=True).start();pipe(s,c);return
  if p=='/adguard':
   q=urllib.parse.urlparse(path).query
   return send(c,'303 See Other','','text/plain',"Location: /adguard/"+('?'+q if q else '')+"\r\n")
  if p.startswith('/adguard/') or p.startswith('/control/'):return adguard_proxy(c,method,path,lines,body)
  if p in ('/api/features','/api/backup','/api/action'):return feature_handle(c,method,p,body,sess)
  if p.startswith('/api/wifi') and method=='POST':
   try:q=json.loads(body or b'{}')
   except:q={}
   if not hmac.compare_digest(str(q.get('csrf','')),sess['csrf']):
    return send(c,'403 Forbidden',json.dumps({'ok':False,'error':'CSRF'}),'application/json')
   if p=='/api/wifi/config':
    ssid=str(q.get('ssid','')).strip()[:32];pw=str(q.get('password',''))
    if not ssid or len(pw)<8:return send(c,'400 Bad Request',json.dumps({'ok':False,'error':'SSID wajib, sandi minimal 8 karakter.'}),'application/json')
    c2=wifi_cfg();c2['ssid']=ssid
    c2['wpa_psk']=hashlib.pbkdf2_hmac('sha1',pw.encode(),ssid.encode(),4096,32).hex()
    jsave(CFG+'/wifi.json',c2);return send(c,'200 OK',json.dumps({'ok':True,'wifi':wifi_status()}),'application/json')
   with LOCK:ok,err=wifi_on() if q.get('on') else wifi_off()
   return send(c,'200 OK' if ok else '400 Bad Request',json.dumps({'ok':ok,'error':err,'wifi':wifi_status()}),'application/json')
  if p.startswith('/api'):
   d=stats();d['csrf']=sess['csrf']
   return send(c,'200 OK',json.dumps(d),'application/json')
  return send(c,'200 OK',HTML)
 except Exception as e:
  try:send(c,'500 Internal Server Error','Error','text/plain')
  except:pass
 finally:
  try:c.close()
  except:pass
def boot_wifi():
 time.sleep(8)
 try:
  if wifi_cfg().get('enabled'):wifi_on()
 except:pass
threading.Thread(target=boot_wifi,daemon=True).start()
s=socket.socket();s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);s.bind(('127.0.0.1',PORT));s.listen(50)
while True:
 c,a=s.accept();threading.Thread(target=handle,args=(c,a),daemon=True).start()
