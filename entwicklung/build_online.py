#!/usr/bin/env python3
"""Baut aus artifact.html (Artifact-Version) die eigenständige Online-Version.

Die Online-Version läuft ohne claude.ai: Statt des Artifact-"room" verbindet sie
die Geräte über einen öffentlichen MQTT-Server (WebSocket). Aufruf:

    python3 build_online.py /pfad/zu/mqtt.min.js

Ergebnis: ../index.html (eine einzige Datei, alles eingebettet) –
das ist die Seite, die GitHub Pages ausliefert.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "artifact.html"
OUT = HERE.parent / "index.html"

SHIM = r"""
(()=>{
const BROKERS=window.QA_BROKERS||['wss://broker.emqx.io:8084/mqtt','wss://broker.hivemq.com:8884/mqtt','wss://test.mosquitto.org:8081/mqtt'];
const LET='abc',PFX='quizarena-v1/';
let pref=0;try{pref=Math.max(0,LET.indexOf(localStorage.getItem('qa-srv')||'a'))}catch{}
Object.defineProperty(window,'QA_PREF',{get:()=>LET[pref]||'a'});
window.QA_NEXT=()=>{pref=(pref+1)%Math.min(LET.length,BROKERS.length);try{localStorage.setItem('qa-srv',LET[pref])}catch{}};
const me='c'+Array.from(crypto.getRandomValues(new Uint8Array(6)),b=>b.toString(36).padStart(2,'0')).join('');
const connHs=[];let isConn=false,cur=null;
const setConn=c=>{if(c===isConn)return;isConn=c;connHs.forEach(h=>{try{h(c)}catch{}})};
function mkRoom(name){
 const code=name.replace(/^qa-/,''),bi=Math.max(0,LET.indexOf(code[0])),url=BROKERS[bi]||BROKERS[0],top=PFX+name+'/p/';
 const st={pres:{},peers:new Map(),hs:[],j:new Set(),u:new Set(),l:new Set(),t:0,closed:false};
 const snap=()=>[...st.peers.entries()].map(([peer,v])=>v.obj||(v.obj=Object.freeze({peer,by:null,isMe:peer===me,sameTab:peer===me,kind:'viewer',guest:false,presence:v.presence,updatedAt:v.updatedAt})));
 function flush(){st.t=0;if(st.closed)return;const ps=snap(),m=Object.fromEntries(ps.map(p=>[p.peer,p]));const ch={peers:ps,joined:[...st.j].map(k=>m[k]).filter(Boolean),updated:[...st.u].filter(k=>!st.j.has(k)).map(k=>m[k]).filter(Boolean),left:[...st.l].map(k=>({peer:k,presence:{},sameTab:false}))};st.j.clear();st.u.clear();st.l.clear();st.hs.forEach(h=>{try{h(ch)}catch(e){console.error(e)}})}
 const sched=()=>{if(!st.t)st.t=setTimeout(flush,16)};
 function setPeer(peer,pres,raw){const old=st.peers.get(peer);if(old&&old.raw===raw){old.seen=Date.now();return}st.peers.set(peer,{presence:Object.freeze(pres),updatedAt:Date.now(),seen:Date.now(),raw});(old?st.u:st.j).add(peer);sched()}
 function delPeer(peer){if(peer!==me&&st.peers.delete(peer)){st.l.add(peer);st.j.delete(peer);st.u.delete(peer);sched()}}
 const client=mqtt.connect(url,{clientId:me+'-'+Math.random().toString(36).slice(2,7),clean:true,keepalive:30,reconnectPeriod:2500,connectTimeout:10000,will:{topic:top+me,payload:'',retain:true,qos:0}});
 const pub=()=>{if(client.connected&&!st.closed)client.publish(top+me,JSON.stringify({p:st.pres,t:Date.now()}),{retain:true,qos:0})};
 client.on('connect',()=>{if(st.closed)return;client.subscribe(top+'+',{qos:0});pub();setConn(true)});
 client.on('close',()=>{if(cur===api)setConn(false)});
 client.on('offline',()=>{if(cur===api)setConn(false)});
 client.on('error',()=>{});
 client.on('message',(t,buf)=>{
  if(st.closed||!t.startsWith(top))return;
  const peer=t.slice(top.length);if(peer===me)return;
  const s=buf.toString();if(!s){delPeer(peer);return}
  try{const o=JSON.parse(s);if(!o||typeof o.p!=='object'||Array.isArray(o.p))return;if(Date.now()-(+o.t||0)>180000){delPeer(peer);return}setPeer(peer,o.p,JSON.stringify(o.p))}catch{}
 });
 const hb=setInterval(pub,25000);
 const prune=setInterval(()=>{const n=Date.now();for(const[k,v]of st.peers)if(k!==me&&n-v.seen>150000)delPeer(k)},10000);
 setPeer(me,{},'{}');
 const api={name,
  presence(patch){const o={...st.pres};for(const k in patch){if(patch[k]===null)delete o[k];else o[k]=patch[k]}st.pres=JSON.parse(JSON.stringify(o));setPeer(me,st.pres,JSON.stringify(st.pres));pub();return Promise.resolve()},
  onPeers(h){st.hs.push(h);setTimeout(()=>{for(const k of st.peers.keys())st.j.add(k);flush()},0);return()=>{const i=st.hs.indexOf(h);if(i>=0)st.hs.splice(i,1)}},
  peers:()=>snap(),emit:()=>Promise.resolve(),on:()=>()=>{},connected:()=>client.connected,
  onConnection(h){setTimeout(()=>h(client.connected),0);return()=>{}},
  leave(){st.closed=true;clearInterval(hb);clearInterval(prune);try{if(client.connected)client.publish(top+me,'',{retain:true,qos:0})}catch{}setTimeout(()=>{try{client.end(true)}catch{}},600);if(cur===api){cur=null;setConn(false)}return Promise.resolve()}
 };
 return api;
}
const base={
 onConnection(h){connHs.push(h);setTimeout(()=>h(isConn),0);return()=>{const i=connHs.indexOf(h);if(i>=0)connHs.splice(i,1)}},
 connected:()=>isConn,presence:()=>Promise.resolve(),onPeers:()=>()=>{},peers:()=>[],
 async join(name){if(cur){const o=cur;cur=null;await o.leave()}cur=mkRoom(name);return cur}
};
window.claude={use:async n=>n==='room'&&typeof mqtt!=='undefined'?base:null};
addEventListener('pagehide',()=>{try{cur&&cur.leave()}catch{}});
})();
"""

# (alt, neu) – jede Stelle muss genau einmal vorkommen
REPL = [
    ("const ART='https://claude.ai/artifact/25pT5CT41CbmhJz2BVrhxC';",
     "const ART=location.href.split('#')[0];"),
    ("return s};\nconst link=",
     "return (window.QA_PREF||'a')+s.slice(1)};\nconst link="),
    ("<p class=\"hint\">Wichtig: Jeder muss einmal über „Teilen“ zu diesem Artifact eingeladen sein und bei claude.ai eingeloggt sein. <claude-share></claude-share></p>",
     "<p class=\"hint\">Jeder mit dem Link kann beitreten – ohne Konto. Das Spiel läuft über einen kostenlosen öffentlichen Server: bitte keine privaten Infos in Namen oder Fragen.</p>"),
    ("Der Buzzer braucht eine Live-Verbindung zum Spielraum. Das klappt nur, wenn du bei claude.ai eingeloggt bist und der Caster dich über „Teilen“ zu diesem Artifact eingeladen hat.",
     "Der Spielserver antwortet gerade nicht. Prüf dein Internet und lade die Seite neu."),
    ("else{r='caster';c=newCode()}",
     "else{r='player';c=''}"),
    ("if(scr==='join')$('bHost').hidden=canEditV!==true;",
     "if(scr==='join')$('bHost').hidden=false;"),
    ("<button id=\"bCode\">Neuen Raum-Code erzeugen</button>",
     "<button id=\"bCode\">Neuen Raum-Code erzeugen</button><button id=\"bSrv\">Anderen Server nehmen</button>"),
    ("if(b.id==='bHandX'){hand=null;fillLobby();pushPresence()}",
     "if(b.id==='bHandX'){hand=null;fillLobby();pushPresence()}\n  if(b.id==='bSrv')confirm2(b,()=>{window.QA_NEXT();setRoleCode('caster',newCode());view='lobby';renderCaster(true);toast('Neuer Server – schick allen den neuen Link.')});"),
    (":'Verbinde …';\n $('bStart')",
     ":'Verbinde mit dem Spielserver … Klappt es nicht, nimm unten „Anderen Server nehmen“.';\n $('bStart')"),
    ("   <claude-people></claude-people>\n   <claude-share></claude-share>\n", ""),
    ("   <claude-people></claude-people>\n  </nav>", "  </nav>"),
]


def main():
    if len(sys.argv) != 2:
        sys.exit("Aufruf: python3 build_online.py /pfad/zu/mqtt.min.js")
    lib = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    if "</script" in lib.lower():
        sys.exit("mqtt.min.js enthält </script – kann nicht eingebettet werden")
    s = SRC.read_text(encoding="utf-8")
    for old, new in REPL:
        n = s.count(old)
        if n != 1:
            sys.exit(f"Stelle {n}x gefunden statt 1x: {old[:60]!r}")
        s = s.replace(old, new)
    marker = "<script>\n{\nconst $=id=>"
    if s.count(marker) != 1:
        sys.exit("Start des Haupt-Skripts nicht gefunden")
    head = ("<script>/* mqtt.js 5.17.0 – MIT License – https://github.com/mqttjs/MQTT.js */\n"
            + lib + "\n</script>\n<script>" + SHIM + "</script>\n")
    s = s.replace(marker, head + marker)
    OUT.write_text(s, encoding="utf-8")
    print(f"geschrieben: {OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
