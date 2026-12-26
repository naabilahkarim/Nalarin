import {gsap} from 'gsap'
import {ScrollTrigger} from 'gsap/ScrollTrigger'
import {animate, hover, inView} from 'motion'
import Lenis from 'lenis'
gsap.registerPlugin(ScrollTrigger)
const reduced=matchMedia('(prefers-reduced-motion: reduce)')
const header=document.querySelector('header')
new ResizeObserver(()=>{
 document.documentElement.style.setProperty('--bar',header.offsetHeight+10+'px')
}).observe(header)
let lenis,unhover,stopView,ctx
let turn
function deal(card,direction){
 if(reduced.matches)return
 turn?.progress(1)
 const old=card.cloneNode(true)
 old.inert=true
 old.setAttribute('aria-hidden','true')
 old.querySelectorAll('[id]').forEach(node=>node.removeAttribute('id'))
 old.classList.add('departing')
 const button=old.querySelector('.use-card')
 button.className='snapshot'
 card.after(old)
 turn=gsap.timeline({onComplete:()=>{old.remove();turn=null}})
 turn.to(old,{xPercent:direction*9,yPercent:-8,rotation:direction*9,scale:.83,duration:.24,ease:'power2.out'})
     .to(old,{autoAlpha:0,yPercent:0,rotation:-5,xPercent:0,duration:.18},.14)
     .fromTo(card,{rotation:-5,scale:.92,yPercent:2},{rotation:2,scale:1,yPercent:0,duration:.39,ease:'power3.out',clearProps:'transform'},.1)
}
function tick(t){lenis?.raf(t*1000)}
function reset(){
 turn?.progress(1)
 ctx?.revert()
 unhover?.()
 stopView?.()
 gsap.ticker.remove(tick)
 lenis?.destroy()
 lenis=null
 if(reduced.matches)return
 if(matchMedia('(pointer:fine)').matches){
  lenis=new Lenis({lerp:.15,autoRaf:false,allowNestedScroll:true,prevent:el=>el.tagName==='TEXTAREA'})
  lenis.on('scroll',ScrollTrigger.update)
  gsap.ticker.add(tick)
 }
 unhover=hover('.use-card',el=>{
  animate(el,{y:-3},{duration:.18})
  return ()=>animate(el,{y:0},{duration:.18})
 })
 setup()
}
function setup(){
 ctx?.revert()
 stopView?.()
 if(reduced.matches)return
 ctx=gsap.context(()=>{
   document.querySelectorAll('[data-reveal]').forEach(h=>{
     if(!h.offsetWidth)return
     if(!h.querySelector('span')){
       h.setAttribute('aria-label',h.textContent)
       let parts=h.textContent.split(' ')
       h.replaceChildren()
       parts.forEach(word=>{let span=document.createElement('span');span.textContent=word;span.setAttribute('aria-hidden','true');h.append(span,' ')})
     }
     gsap.from(h.querySelectorAll('span'),{y:'0.3em',clipPath:"inset(0% 0% 100% 0%)",stagger:.095,duration:.46,ease:'power2.out',scrollTrigger:{trigger:h,start:'top 94%',once:true}})
   })
 })
 stopView=inView('.deck-frame',el=>{animate(el,{rotate:[-2,0],y:[12,0]},{duration:.4})})
 ScrollTrigger.refresh()
}
function enter(node){
 if(!reduced.matches)animate(node,{y:[8,0]},{duration:.23})
}
function go(node){
 node.focus({preventScroll:true})
 if(lenis){lenis.resize();lenis.scrollTo(node,{offset:-header.offsetHeight-22,duration:.55})}
 else node.scrollIntoView({block:'start'})
}
window.moves={setup,go,enter,deal,top:()=>lenis?lenis.scrollTo(0,{immediate:true}):window.scrollTo(0,0)}
reduced.addEventListener('change',reset)
reset()
