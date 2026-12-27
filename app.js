const $=id=>document.getElementById(id),names=Object.keys(cities).sort(),states={Mysuru:'Karnataka',Bengaluru:'Karnataka',Chennai:'Tamil Nadu',Coimbatore:'Tamil Nadu',Trichy:'Tamil Nadu',Kochi:'Kerala',Hyderabad:'Telangana',Vijayawada:'Andhra Pradesh'};
const labels=['Unclassified','Low','Medium','High'],colors=['','#39c7a1','#ffc04b','#ff574f'];
const map=L.map('map',{zoomControl:false,zoomSnap:.1,minZoom:3,maxZoom:18});
const sat=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{attribution:'Imagery © Esri, Maxar, Earthstar Geographics'}).addTo(map);
const streets=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>'});
for(const name of names)$('city').add(new Option(name,name));
let active,filter=0,bounds,overlay,pixels,canvas,request=0;
function fit(){map.fitBounds(bounds,{paddingTopLeft:[innerWidth>800?380:14,30],paddingBottomRight:[18,40],animate:false})}
function draw(){
 const {counts,coverage}=cities[active],total=counts[1]+counts[2]+counts[3];
 $('bar').replaceChildren();$('legend').replaceChildren();
 for(const n of [3,2,1]){
  const share=counts[n]*100/total,segment=document.createElement('i');
  segment.style.cssText='background:'+colors[n]+';width:'+share+'%';$('bar').append(segment);
  const row=document.createElement('button');row.className='row';row.setAttribute('aria-pressed',filter===n);
  row.innerHTML='<i style="background:'+colors[n]+'"></i>'+labels[n]+'<b>'+share.toFixed(1)+'%</b>';
  row.onclick=()=>{filter=filter===n?0:n;draw()};$('legend').append(row);
 }
 $('coverage').textContent=coverage.toFixed(1)+'% of study area classified · Saved terrain analysis. No live flood observations.';
 if(!pixels)return;
 const ctx=canvas.getContext('2d'),img=ctx.createImageData(canvas.width,canvas.height),out=img.data;
 const palette=colors.map(c=>parseInt(c.slice(1),16));
 for(let i=0;i<pixels.length;i++){
  const n=pixels[i]&3,water=$('streams').checked&&(pixels[i]&4);
  if(!water&&(!n||filter&&filter!==n))continue;
  const c=water?0x36ccff:palette[n],j=i*4;
  out[j]=c>>16;out[j+1]=(c>>8)&255;out[j+2]=c&255;out[j+3]=255;
 }
 ctx.putImageData(img,0,0);
 const url=canvas.toDataURL();
 if(overlay)overlay.setUrl(url);else overlay=L.imageOverlay(url,bounds,{opacity:$('opacity').value/100}).addTo(map);
}
async function load(city,level=0,water=false){
 const id=++request;active=city;filter=level;$('streams').checked=water;$('city').value=city;$('state').textContent=states[city]+', India';
 map.closePopup();overlay?.remove();overlay=null;pixels=null;
 const [w,s,e,n]=cities[city].bounds;bounds=L.latLngBounds([s,w],[n,e]);fit();draw();
 $('feedback').textContent='Loading terrain…';
 const image=new Image();image.src=city+'.png';
 try{await image.decode()}catch{if(id===request)$('feedback').textContent='Map unavailable. Try selecting the city again.';return}
 if(id!==request)return;
 canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;
 const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);
 const data=ctx.getImageData(0,0,image.width,image.height).data;
 pixels=new Uint8Array(data.length/4);for(let i=0;i<pixels.length;i++)pixels[i]=data[4*i];
 $('feedback').textContent='';draw();
}
function search(q){
 q=q.toLowerCase().replace(/bangalore/g,'bengaluru').replace(/mysore/g,'mysuru').replace(/cochin/g,'kochi').replace(/tiruchirappalli/g,'trichy');
 const matches=names.filter(c=>q.includes(c.toLowerCase()));
 const level=/high|most/.test(q)?3:/medium|moderate/.test(q)?2:/low|least/.test(q)?1:0,water=/river|drain|stream|waterway/.test(q);
 if(matches.length>1||(!matches.length&&(!level&&!water&&!/flood|risk|all/.test(q)||/\b(in|for|near|around)\s+[a-z]+/.test(q)&&!water))||/forecast|today|rainfall|tomorrow|yesterday|live|\d{4}/.test(q)){
 $('feedback').textContent='Try one listed city and a layer, such as “High risk in Kochi”. Only saved terrain data is available.';return}
 load(matches[0]||active,level,water);
}
document.querySelector('form').onsubmit=e=>{e.preventDefault();search($('question').value)};
for(const b of $('examples').children)b.onclick=()=>{ $('question').value=b.textContent;search(b.textContent)};
$('city').onchange=e=>{$('question').value='';load(e.target.value)};
$('streams').onchange=draw;$('opacity').oninput=e=>{overlay?.setOpacity(e.target.value/100);$('percent').textContent=e.target.value+'%'};
$('plus').onclick=()=>map.zoomIn();$('minus').onclick=()=>map.zoomOut();$('reset').onclick=fit;
for(const [id,base,other] of [['sat',sat,streets],['street',streets,sat]])$(id).onclick=()=>{other.remove();base.addTo(map);for(const key of ['sat','street'])$(key).setAttribute('aria-pressed',id===key)};
map.on('click',({latlng})=>{
 if(!pixels)return;
 const a=map.project(bounds.getNorthWest()),b=map.project(bounds.getSouthEast()),p=map.project(latlng);
 const x=Math.floor((p.x-a.x)/(b.x-a.x)*canvas.width),y=Math.floor((p.y-a.y)/(b.y-a.y)*canvas.height);
 const value=x>=0&&y>=0&&x<canvas.width&&y<canvas.height?pixels[y*canvas.width+x]:null;
 const result=value===null?'Outside study area':labels[value&3]+(value&3?' susceptibility':'')+(value&4?'<br>Drainage channel':'');
 L.popup().setLatLng(latlng).setContent('<b>'+result+'</b><br>'+latlng.lat.toFixed(5)+', '+latlng.lng.toFixed(5)).openOn(map)
});
const dialog=document.querySelector('dialog');$('about').onclick=()=>dialog.showModal();$('close').onclick=()=>dialog.close();
$('download').onclick=()=>{const a=document.createElement('a');a.href='data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify({city:active,coverage_percent:cities[active].coverage,cell_counts:Object.fromEntries(labels.map((l,i)=>[l,cities[active].counts[i]])),method:'HAND susceptibility, 2 m and 5 m cutoffs. No observed flood validation.'},null,2));a.download=active+'-summary.json';a.click()};
map.on('resize',()=>{if(bounds)fit()});load('Bengaluru');
