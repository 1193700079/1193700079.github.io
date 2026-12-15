// Project a sampled scalar field. One redraw per pointer frame, no idle loop.
for (const plate of document.querySelectorAll('.phase')) {
  const mesh=plate.querySelector('.mesh')
  const curves=Array.from({length:41},()=>{
    const path=document.createElementNS(mesh.namespaceURI,'path')
    mesh.append(path)
    return path
  })
  function draw(phase) {
    curves.forEach((path,i)=>{
      const v=i/20-1, points=[]
      for(let j=0;j<=96;j++){
        const u=j/48-1
        const peak=(x,y,r)=>Math.exp(-r*((u-x)**2+(v-y)**2))
        const z=86*peak(-.25+phase,.16,5.7)+44*peak(.55,-.46,10)-31*peak(.36,.32,7)
        points.push((180+120*u+49*v).toFixed(1)+','+(134-26*u+55*v-z).toFixed(1))
      }
      path.setAttribute('d','M'+points.join('L'))
    })
  }
  draw(0)
  if(matchMedia('(prefers-reduced-motion: no-preference) and (hover:hover)').matches){
    let pending=0
    function schedule(x){cancelAnimationFrame(pending);pending=requestAnimationFrame(()=>draw(x))}
    plate.addEventListener('pointermove',e=>{
      const box=plate.getBoundingClientRect()
      schedule(.45*((e.clientX-box.left)/box.width-.5))
    })
    plate.addEventListener('pointerleave',()=>schedule(0))
  }
}
