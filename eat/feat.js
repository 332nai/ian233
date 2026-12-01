/* Feature pages: map that follows the reading, section filter chips. */
(function(){
var P=window.FPINS||[],M=null,mk={},cur=0;
function ready(){
  var el=document.getElementById('fmap');
  if(el&&window.L&&P.length){
    M=L.map(el,{scrollWheelZoom:false,zoomControl:false});
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}',{maxZoom:16,attribution:'Esri'}).addTo(M);
    var g=[];P.forEach(function(p){var m=L.marker([p[1],p[2]],{icon:L.divIcon({className:'',html:'<div class="fpin" id="fp'+p[0]+'">'+p[0]+'</div>',iconSize:[26,26]})}).addTo(M);
      m.on('click',function(){var v=document.querySelector('.ve[data-n="'+p[0]+'"]');if(v)v.scrollIntoView({behavior:'smooth',block:'center'})});mk[p[0]]=p;g.push([p[1],p[2]])});
    var la=g.map(function(x){return x[0]}).sort(),lo=g.map(function(x){return x[1]}).sort(),c=[la[la.length>>1],lo[lo.length>>1]];
    var h=g.filter(function(x){return Math.abs(x[0]-c[0])<.06&&Math.abs(x[1]-c[1])<.08});M.fitBounds(h.length>1?h:g,{padding:[24,24],maxZoom:15});
    window.FMAP=M;
  }
  var tg=document.getElementById('fmt'),w=document.getElementById('fmw');
  if(tg)tg.onclick=function(){w.classList.toggle('min');tg.textContent=w.classList.contains('min')?'展开地图':'收起地图';setTimeout(function(){M&&M.invalidateSize()},350)};
  var vs=[].slice.call(document.querySelectorAll('.ve[data-n]'));
  if(M&&'IntersectionObserver'in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(x){if(!x.isIntersecting)return;var n=+x.target.dataset.n;if(n===cur)return;
      if(cur){var o=document.getElementById('fp'+cur);o&&o.classList.remove('on');var ov=document.querySelector('.ve[data-n="'+cur+'"]');ov&&ov.classList.remove('on')}
      cur=n;var a=document.getElementById('fp'+n);a&&a.classList.add('on');x.target.classList.add('on');
      var p=mk[n];if(p&&!w.classList.contains('min')){var rm=window.matchMedia('(prefers-reduced-motion:reduce)').matches;M[rm?'setView':'flyTo']([p[1],p[2]],Math.min(Math.max(M.getZoom(),14),15),{duration:.8})}})},{rootMargin:'-45% 0px -45% 0px'});
    vs.forEach(function(v){io.observe(v)});
  }
  [].forEach.call(document.querySelectorAll('.ftoc a'),function(a){a.onclick=function(ev){ev.preventDefault();var hs=document.querySelectorAll('.ve h3');for(var i=0;i<hs.length;i++){if(hs[i].textContent.trim()===a.dataset.go){hs[i].closest('.ve').scrollIntoView({behavior:'smooth',block:'center'});return}}}});
  var cs=document.querySelectorAll('.fchips button');
  [].forEach.call(cs,function(b){b.onclick=function(){[].forEach.call(cs,function(x){x.classList.toggle('on',x===b)});var k=b.dataset.s;
    [].forEach.call(document.querySelectorAll('.fs'),function(s){s.classList.toggle('hide',!!k&&s.dataset.s!==k&&s.querySelector('.ve'))});}});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',ready);else ready();
})();
