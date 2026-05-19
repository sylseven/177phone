from pathlib import Path
import re
base = Path(r'C:/Users/HP/Desktop/iphone-app')

# ---------- index.html ----------
idx = base / 'index.html'
s = idx.read_text(encoding='utf-8')
# fix placeholder quote
s = s.replace('placeholder="例如：拍了拍 {我} 说"快回我啊""', 'placeholder="例如：拍了拍 {我} 说‘快回我啊’"')
# inject video/offline pages if missing
if 'id="pageVideoMeeting"' not in s:
    insert = '''

      <!-- 视频例会（占位） -->
      <div class="page page-video-meeting" id="pageVideoMeeting">
        <div class="nav-bar">
          <span class="nav-back" data-back>返回</span>
          <span class="nav-title">视频例会</span>
          <span class="nav-right" id="openCamBtn">开摄像头</span>
        </div>
        <div class="form-list">
          <div class="form-section-title">我的画面</div>
          <div class="form-section"><div class="form-row" style="display:block"><video id="myVideo" autoplay playsinline muted style="width:100%;border-radius:12px;background:#000"></video></div></div>
          <div class="form-section-title">对方画面</div>
          <div class="form-section"><div class="form-row"><label>对方视频流</label><span class="set-arrow">占位 ›</span></div></div>
          <div class="hint" id="videoHint">后续将接入实时音视频。</div>
        </div>
        <div class="home-indicator"></div>
      </div>

      <!-- 线下模式 -->
      <div class="page page-offline" id="pageOffline">
        <div class="nav-bar">
          <span class="nav-back" data-back>返回</span>
          <span class="nav-title">线下模式</span>
          <span class="nav-right" id="saveOfflineBtn">保存</span>
        </div>
        <div class="form-list">
          <div class="form-section-title">线下设置</div>
          <div class="form-section">
            <div class="form-row"><label>文风设置</label><select id="offTone"><option>自然</option><option>克制</option><option>热情</option><option>理性</option></select></div>
            <div class="form-row"><label>回复字数</label><input type="number" id="offLen" min="10" value="60" /></div>
            <div class="form-row"><label>世界书绑定</label><select id="offWorld"></select></div>
          </div>
          <div class="hint" id="offlineHint"></div>
        </div>
        <div class="home-indicator"></div>
      </div>
'''
    s = s.replace('      <!-- 美化（占位） -->', insert + '      <!-- 美化（占位） -->')
idx.write_text(s, encoding='utf-8')

# ---------- style.css ----------
css = base / 'style.css'
cs = css.read_text(encoding='utf-8')
if '.battery-shell' not in cs:
    cs = cs.replace('.status-right .dot{width:5px;height:5px;border-radius:50%;background:var(--text);opacity:.45}',
                    '.status-right .dot{width:5px;height:5px;border-radius:50%;background:var(--text);opacity:.45}\n\n.battery{display:flex;align-items:center;gap:6px}\n.battery-text{font-size:12px;color:var(--text-2)}\n.battery-shell{width:24px;height:12px;border:1px solid var(--text-2);border-radius:3px;position:relative;display:inline-block}\n.battery-shell::after{content:"";position:absolute;right:-3px;top:3px;width:2px;height:4px;background:var(--text-2);border-radius:1px}\n.battery-fill{display:block;height:100%;width:50%;background:var(--primary);border-radius:2px}')
css.write_text(cs, encoding='utf-8')

# ---------- app.js ----------
js = base / 'app.js'
j = js.read_text(encoding='utf-8')

# 右上角更多 -> 直接聊天设置
j = re.sub(r"// 聊天右上角 …[\s\S]*?\n\n// ============== 聊天设置页", "$('#chatroomMore').addEventListener('click',()=>{ if(!currentChatId) return; openChatSettings(); });\n\n// ============== 聊天设置页", j)

# +面板逻辑调整：memory不跳记忆App，其他占位含线下/视频
j = j.replace("if(act==='memory'){ openMemoryDetail(chat.id); return; }", "if(act==='memory'){ openChatSettings(); setTimeout(()=>{const el=document.getElementById('goMemoryRow'); if(el) el.scrollIntoView({block:'center'});},80); return; }")

# 更新占位map（去掉recall）
j = j.replace("const map={\n    recall:'撤回（占位）',", "const map={")
j = j.replace("    offline:'转为线下（占位）'", "    offline:'转为线下（占位）',\n    voice:'语音通话（MiniMax 占位）',\n    video:'视频通话（占位）'")

# 对方拍我默认值与行为
if "patTextOther" not in j:
    j = j.replace("patText:'拍了拍 {对方} 的头',", "patText:'拍了拍 {对方} 的头',\n    patTextOther:'拍了拍 {我} 说“快回我啊”',")

# openChatSettings 读写新增字段与入口
j = j.replace("$('#patText').value=s.patText;", "$('#patText').value=s.patText; if($('#patTextOther')) $('#patTextOther').value=s.patTextOther||'拍了拍 {我} 说“快回我啊”';")
j = j.replace("s.patText=$('#patText').value;", "s.patText=$('#patText').value; if($('#patTextOther')) s.patTextOther=$('#patTextOther').value;")

# row handlers
if "doPatMeRow" not in j:
    j += "\n\n// 拍一拍快捷\nconst doPatRow=document.getElementById('doPatRow');\nif(doPatRow) doPatRow.addEventListener('click',()=>{ const chat=loadContacts().find(x=>x.id===currentChatId); if(chat) doPat(chat); });\nconst doPatMeRow=document.getElementById('doPatMeRow');\nif(doPatMeRow) doPatMeRow.addEventListener('click',()=>{ const chat=loadContacts().find(x=>x.id===currentChatId); if(!chat) return; const s=getChatSettings(chat); const t=(s.patTextOther||'拍了拍 {我}').replace('{我}', loadMe().name||'我').replace('{对方}', chat.name||'对方'); pushMessage(chat,{type:'system',text:(chat.name||'对方')+' '+t}); renderMessages(chat); scrollBottom(); });\n"

# 视频例会/线下入口
if "rowVideoMeeting" not in j:
    j += "\nconst rowVideoMeeting=document.getElementById('rowVideoMeeting');\nif(rowVideoMeeting) rowVideoMeeting.addEventListener('click',()=>go('pageVideoMeeting'));\nconst openCamBtn=document.getElementById('openCamBtn');\nif(openCamBtn) openCamBtn.addEventListener('click', async ()=>{ try{ const st=await navigator.mediaDevices.getUserMedia({video:true,audio:false}); const v=document.getElementById('myVideo'); if(v) v.srcObject=st; const h=document.getElementById('videoHint'); if(h) h.textContent='摄像头已开启（本地预览）。'; }catch(e){ const h=document.getElementById('videoHint'); if(h) h.textContent='摄像头权限失败：'+e.message; }});\n"

if "act==='offline'" in j:
    j = j.replace("const txt=map[act]; if(!txt) return;\n  pushMessage(chat,{type:'system', text:`[${txt}] 该功能即将上线`});", "if(act==='offline'){ go('pageOffline'); return; }\n  const txt=map[act]; if(!txt) return;\n  pushMessage(chat,{type:'system', text:`[${txt}] 该功能即将上线`});")

# 世界书分类管理（最小可用）
if "WORLD_CATS_KEY" not in j:
    j += "\n\nconst WORLD_CATS_KEY='phone_world_categories_v1';\nconst loadWorldCats=()=>LS.get(WORLD_CATS_KEY,['默认']);\nconst saveWorldCats=v=>LS.set(WORLD_CATS_KEY,v);\nlet activeWorldCat='默认';\nfunction renderWorldCatList(){ const wrap=document.getElementById('worldCatsList'); if(!wrap) return; const cats=loadWorldCats(); wrap.innerHTML=cats.map(c=>`<div class=\"contact-item\" data-cat=\"${c}\"><div class=\"contact-avatar\">${(c||'?').slice(0,1)}</div><div class=\"contact-meta\"><div class=\"contact-name\">${c}</div><div class=\"contact-desc\">点击进入</div></div><div class=\"contact-arrow\">›</div></div>`).join(''); }\nconst wc=document.getElementById('worldCatsList'); if(wc) wc.addEventListener('click',e=>{ const it=e.target.closest('[data-cat]'); if(!it) return; activeWorldCat=it.dataset.cat; const t=document.getElementById('worldListTitle'); if(t) t.textContent=activeWorldCat; renderWorldsList(); go('pageWorldList'); });\nconst addCat=document.getElementById('addWorldCatBtn'); if(addCat) addCat.addEventListener('click',()=>{ const n=prompt('分类名'); if(!n) return; const cs=loadWorldCats(); if(!cs.includes(n)){ cs.push(n); saveWorldCats(cs);} renderWorldCatList(); });\n"

# renderWorldsList 按分类过滤
j = j.replace("const list=loadWorlds(); const wrap=$('#worldsList');", "const list=loadWorlds().filter(w=> (w.category||'默认')===activeWorldCat); const wrap=$('#worldsList');")

# openWorldEdit category fields
j = j.replace("$('#wName').value=w?.name||''; $('#wDesc').value=w?.desc||'';", "$('#wName').value=w?.name||''; $('#wDesc').value=w?.desc||''; const cats=loadWorldCats(); const ws=document.getElementById('wCategory'); if(ws){ ws.innerHTML=cats.map(c=>`<option ${w?.category===c?'selected':''}>${c}</option>`).join(''); }")
j = j.replace("w.name=name; w.desc=$('#wDesc').value.trim();", "w.name=name; w.desc=$('#wDesc').value.trim(); const nc=(document.getElementById('wNewCategory')||{}).value||''; if(nc.trim()){ const cs=loadWorldCats(); if(!cs.includes(nc.trim())){cs.push(nc.trim()); saveWorldCats(cs);} w.category=nc.trim(); } else { const ws=document.getElementById('wCategory'); w.category= ws && ws.value ? ws.value : (w.category||activeWorldCat||'默认'); }")

# 电量读取
if "navigator.getBattery" not in j:
    j += "\n\nfunction initBattery(){ const bt=document.getElementById('batteryText'); const bf=document.getElementById('batteryFill'); if(!bt||!bf) return; const set=(lv,ch)=>{ const p=Math.round((lv||0)*100); bt.textContent=p+'%'; bf.style.width=Math.max(4,Math.min(100,p))+'%'; bf.style.background = ch ? '#34c759' : (p<20 ? '#ff3b30' : 'var(--primary)'); }; if(navigator.getBattery){ navigator.getBattery().then(b=>{ set(b.level,b.charging); b.addEventListener('levelchange',()=>set(b.level,b.charging)); b.addEventListener('chargingchange',()=>set(b.level,b.charging)); }).catch(()=>{bt.textContent='--';}); } else { bt.textContent='--'; } }\n"

# init add
j = j.replace("init();", "init();\nrenderWorldCatList();\ninitBattery();")

js.write_text(j, encoding='utf-8')
print('done')
