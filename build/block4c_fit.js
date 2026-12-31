const aw=tall?900:1600,ah=tall?1500:900;
if(!c.dataset.fit){let factor=1;for(let loop=0;loop<10;loop++){
 const r=Math.max(c.scrollWidth/c.clientWidth,c.scrollHeight/c.clientHeight);if(r<=1.0005)break;
 factor*=Math.min(1.18,r+.012);c.style.width=Math.round(aw*factor)+'px';c.style.height=Math.round(ah*factor)+'px';
}c.dataset.fit='1'}const z=Math.min(w/c.offsetWidth,h/c.offsetHeight);c.style.transform=`scale(${z}) translate(-50%,-50%)`;