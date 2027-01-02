window.Pulse=(()=>{
const tones=['Positive','Neutral','Negative'],colors=['#27846a','#8292a6','#bb4841']
function el(parent,tag,cls='',txt=''){
 const n=document.createElement(tag);n.className=cls;n.textContent=txt;parent.append(n);return n
}
function btn(p,label,fn,cls=''){
 const b=el(p,'button',cls,label);b.type='button';b.onclick=fn;return b
}
function dialog(label){
 const d=el(document.body,'dialog','rpDialog');d.setAttribute('aria-label',label)
 const h=el(d,'div','rpTop');el(h,'strong','',label)
 btn(h,'×',()=>d.close()).setAttribute('aria-label','Close')
 d.onclose=()=>d.remove();d.onclick=e=>{if(e.target===d)d.close()}
 d.showModal();return el(d,'div','rpInside')
}
const date=r=>r.d?new Date(r.d+'T12:00:00').toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'}):'Undated'
function stars(p,r){
 const v=r.r
 const s=el(p,'span','rpStars',!v?'Unrated':Number.isInteger(v)?'★'.repeat(v):v+'/5')
 if(v&&Number.isInteger(v))el(s,'i','','★'.repeat(5-v))
 if(v)s.setAttribute('aria-label',v+' out of 5')
}
function read(r){
 const p=dialog(date(r)+' · '+(r.tags.join(' · ')||'Store review'))
 stars(p,r);el(p,'p','rpFull',r.q)
 for(const [url,label,icon] of [[r.link,'Google review ↗','M4 11V20H20V12 M12 4H20V12 M20 4L8 16'],[r.image,'Photo','M3 4H21V20H3Z M3 18L10 10L15 15L18 12L21 15'],[r.video,'Video','M4 4H20V20H4Z M10 9L15 12L10 15Z']]){
  if(!url)continue
  try{
   const u=new URL(url)
   if(u.protocol!=='https:'||!/(^|\.)(google\.com|goo\.gl|googleusercontent\.com|googleapis\.com|googlevideo\.com)$/i.test(u.hostname))continue
   const a=el(p,'a','rpLink',label);a.href=u.href;a.target='_blank';a.rel='noopener noreferrer'
   a.insertAdjacentHTML('afterbegin','\x3csvg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">\x3cpath d="'+icon+'"/>\x3c/svg>')
  }catch{}
 }
}
function table(root,rows,field='tags'){
 let page=0
 function paint(){
  root.replaceChildren()
  const area=el(root,'div','rpRows'),header=el(area,'div','rpRow rpHeader')
  const key=['topics','staff','period'].includes(field)?field:'tags'
  for(const h of ['Date','Review',({topics:'Topic',staff:'Staff',period:'Period'})[key]||'Department','Rating','Customer Experience'])el(header,'span','',h)
  for(const r of rows.slice(page,page+10)){
   const row=btn(area,'',()=>read(r),'rpRow')
   el(row,'time','',date(r));el(row,'span','rpText',r.q);el(row,'span','',[r[key]].flat().join(' · ')||'—');stars(row,r)
   const t=el(row,'span','',r.t);t.style.color=colors[tones.indexOf(r.t)]==colors[1]?'#536172':colors[tones.indexOf(r.t)]
  }
  const nav=el(root,'div','rpNav')
  el(nav,'span','',rows.length?(page+1)+'–'+Math.min(page+10,rows.length)+' of '+rows.length:'No matching reviews')
  if(rows.length>10)for(const [text,n] of [['Previous',-10],['Next',10]]){
   btn(nav,text,()=>{page+=n;paint();root.scrollIntoView({block:'nearest'})}).disabled=0>page+n||page+n>=rows.length
  }
 }
 paint()
}
function show(rows,title='Customer reviews',field){
 const area=dialog(title+' · '+rows.length)
 const search=el(area,'input','rpSearch');search.type='search';search.placeholder='Search these comments';search.setAttribute('aria-label',search.placeholder)
 const host=el(area,'div')
 search.oninput=()=>table(host,rows.filter(r=>r.q.toLowerCase().includes(search.value.toLowerCase())),field)
 search.oninput()
}
function badge(p,meta){
 p.replaceChildren()
 p.innerHTML='\x3csvg width="90" height="34" viewBox="0 0 90 34" aria-hidden="true">\x3cpath fill="#1762ca" d="M13 33C10 24 1 18 1 13a12 12 0 1 1 24 0c0 6-8 12-12 20"/>\x3cpath fill="#119368" d="M4 5A12 12 0 0 1 22 5L13 14Z"/>\x3cpath fill="#db4941" d="M22 5Q30 15 17 26L13 14Z"/>\x3ccircle fill="white" cx="13" cy="13" r="5"/>\x3cpath d="M30 17H51M46 12L51 17L46 22" stroke="#678099" fill="none" stroke-width="1.6"/>\x3cpath fill="#135ac5" d="M57 31V9L73 2L89 9V31Z"/>\x3cpath stroke="#ffc220" stroke-width="2" d="M73 7V11M73 15V19M68 10L71 12M75 14L78 16M68 16L71 14M75 12L78 10"/>\x3cpath fill="white" d="M68 31V22H78V31"/>\x3c/svg>'
 const text=el(p,'div')
 el(text,'b','',[meta.name,meta.number?'#'+meta.number:'',meta.city].filter(Boolean).join('  ·  '))
 el(text,'div','',[meta.source,meta.address].filter(Boolean).join('  ·  '))
}
function chart(root,rows,key,mode,icons={}){
 root.replaceChildren();root.className='rpGraph'
 const groups=new Map(),time=key==='month'
 let unit='month'
 if(time){
  const range=rows.map(r=>r.d).filter(Boolean).sort()
  const span=(Date.parse(range.at(-1))-Date.parse(range[0]))/86400000
  unit=span>540?'year':32>span?'day':'month'
  el(root,'small','',unit==='year'?'Yearly view · Filter to one year for months':unit==='month'?'Monthly view':'Daily view')
 }
 for(const r of rows){
  const labels=time?[r.d?.slice(0,{year:4,month:7,day:10}[unit])]:[r[key]].flat()
  for(const name of labels)if(name){
   if(!groups.has(name))groups.set(name,[])
   groups.get(name).push(r)
  }
 }
 const avg=mode==='average'
 let values=Array.from(groups,([name,list])=>{
  const rated=list.filter(x=>x.r)
  return {label:key==='r'?name+' star'+(name===1?'':'s'):name,list,v:avg?rated.reduce((a,b)=>a+b.r,0)/rated.length:list.length}
 }).filter(x=>Number.isFinite(x.v))
 if(!values.length){el(root,'p','','No matching reviews');return}
 const max=avg?5:Math.max(...values.map(x=>x.v))
 const label=x=>avg?x.v.toFixed(2):x.v
 const open=x=>show(x.list,String(x.label),key)
 if(time)values.sort((a,b)=>a.label.localeCompare(b.label))
 else values.sort((a,b)=>b.v-a.v)
 if(mode==='mix'){
  const grid=el(root,'div','rpMatrix')
  for(const h of [' ',...tones,'Total'])el(grid,'strong','',h)
  for(const x of values){
   btn(grid,x.label,()=>open(x))
   for(const t of tones){
    const part=x.list.filter(r=>r.t===t)
    const b=btn(grid,part.length||'–',()=>show(part,x.label+' · '+t,key))
    b.disabled=!part.length;b.style.background='rgba(26,100,207,'+(.025+.28*part.length/max)+')'
    b.setAttribute('aria-label',x.label+' '+t+' '+part.length)
   }
   btn(grid,x.v,()=>open(x))
  }
 }else if(time){
  const wrap=el(root,'div','rpTimeline'),w=Math.max(values.length*56,360)
  const points=values.map((x,i)=>[(i+.5)*w/values.length,166-136*x.v/max])
  wrap.style.minWidth=w+'px'
  wrap.innerHTML='\x3csvg viewBox="0 0 '+w+' 180" preserveAspectRatio="none">\x3cpolyline fill="none" stroke="#2464ca" stroke-width="2" points="'+points.join(' ')+'"/>\x3c/svg>'
  values.forEach((x,i)=>{
   const b=btn(wrap,'',()=>open(x));b.title=x.label+' · '+x.list.length+' reviews'
   const dot=el(b,'b','',label(x));dot.style.top=(points[i][1]-26)+'px'
   el(b,'span','',x.label)
  })
 }else if(key==='t'){
  const circle=el(root,'div','rpRing');let pos=0
  circle.style.background='conic-gradient('+values.map(x=>{
   const start=pos;pos+=360*x.v/rows.length;x.end=pos
   return colors[tones.indexOf(x.label)]+' '+start+'deg '+pos+'deg'
  }).join(',')+')'
  btn(circle,rows.length,()=>show(rows)).onclick=e=>{e.stopPropagation();show(rows)}
  circle.onclick=e=>{const a=circle.getBoundingClientRect();open(values.find(x=>x.end>((Math.atan2(e.clientY-a.top-a.height/2,e.clientX-a.left-a.width/2)*180/Math.PI+450)%360))||values[0])}
  const legend=el(root,'div','rpNav')
  for(const x of values)btn(legend,x.label+' · '+x.v,()=>open(x)).style.borderLeft='5px solid '+colors[tones.indexOf(x.label)]
 }else if(key==='topics'&&mode==='count'){
  const tree=el(root,'div','rpTree')
  const half=Math.ceil(values.length/2)
  for(const group of [values.slice(0,half),values.slice(half)])if(group.length){
   const row=el(tree,'div');row.style.flex=group.reduce((s,x)=>s+x.v,0)
   for(const x of group){
    const b=btn(row,x.label,()=>open(x));b.style.flex=x.v;b.style.background='rgba(26,100,207,'+(.06+.22*x.v/max)+')';el(b,'strong','',x.v)
   }
  }
 }else{
  if(avg){
   const sort=el(root,'select','rpOrder');sort.setAttribute('aria-label','Sort ratings')
   sort.add(new Option('Highest first'));sort.add(new Option('Lowest first'))
   sort.onchange=()=>{values.reverse();paint()}
  }
  const body=el(root,'div','rpBars')
  function paint(){
   body.replaceChildren()
   for(const x of values){
    const b=btn(body,'',()=>open(x),'rpBar')
    const lab=el(b,'span','',x.label)
    if(icons[x.label])lab.insertAdjacentHTML('afterbegin','\x3csvg width="18" height="18" viewBox="0 0 24 24" stroke="#235ca8" stroke-width="1.7" fill="none">\x3cpath d="'+icons[x.label]+'"/>\x3c/svg>')
    el(el(b,'i'),'i').style.width=100*x.v/max+'%'
    el(b,'b','',label(x));b.title=x.list.length+' reviews'
   }
  }
  paint()
 }
}
return {chart,show,read,table,badge,tones,colors,date}
})()
