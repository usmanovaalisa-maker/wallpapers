/* Встроенные зимние истории. Только SVG: без загрузок, сетевых запросов и финансовых данных. */
(function (root) {
  'use strict';
  const C = {cream:'#fff5dc', red:'#ef6269', gold:'#f3ca69', mint:'#76c8ae', pine:'#347c70',
    blue:'#8ebcda', lilac:'#b5a0d6', ink:'#253955', snow:'#edf7fc', wood:'#bd8064'};
  const rect = (x,y,w,h,r,fill,extra='') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" ${extra}/>`;
  const circle = (x,y,r,fill,extra='') => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" ${extra}/>`;
  const ellipse = (x,y,rx,ry,fill,extra='') => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${fill}" ${extra}/>`;
  const path = (d,fill,extra='') => `<path d="${d}" fill="${fill}" ${extra}/>`;
  const line = (x1,y1,x2,y2,color,width=4) => `<path d="M${x1} ${y1}L${x2} ${y2}" stroke="${color}" stroke-width="${width}" stroke-linecap="round"/>`;
  const group = (x,y,s,body) => `<g transform="translate(${x} ${y}) scale(${s})">${body}</g>`;
  function star(x,y,s,color=C.gold) {
    return group(x,y,s,path('M0-23 7-7 25-7 11 4 16 22 0 12-16 22-11 4-25-7-7-7Z',color));
  }
  function pine(x,y,s=1,color=C.pine,decorated=true) {
    return group(x,y,s,rect(-7,103,14,25,3,C.wood) +
      path('M0 0 31 42 20 42 45 77 29 77 58 116-58 116-29 77-45 77-20 42-31 42Z',color) +
      (decorated ? star(0,0,.34) + [[-10,38,C.red],[16,65,C.cream],[-20,89,C.gold],[20,101,C.red],[1,81,C.blue]]
        .map(([a,b,c])=>circle(a,b,4,c)).join('') : ''));
  }
  function gift(x,y,s=1,color=C.red,ribbon=C.gold) {
    return group(x,y,s,rect(0,23,95,78,8,color)+rect(-5,15,105,21,5,color)+
      rect(40,15,14,86,1,ribbon)+path('M47 15C12 20 3-13 22-9 34-7 45 9 47 15ZM47 15C82 20 91-13 72-9 60-7 49 9 47 15Z',ribbon));
  }
  function windowPane(x,y,w=270,h=230) {
    return rect(x-10,y-10,w+20,h+20,26,C.wood)+rect(x,y,w,h,18,'#436781')+
      circle(x+w*.72,y+43,22,C.cream)+path(`M${x} ${y+h-35}Q${x+w*.4} ${y+h-85} ${x+w} ${y+h-34}V${y+h}H${x}Z`,C.snow)+
      line(x+w/2,y,x+w/2,y+h,C.cream,9)+line(x,y+h*.52,x+w,y+h*.52,C.cream,9)+
      rect(x-19,y+h-2,w+38,13,6,C.cream);
  }
  function table(y=340) {
    return rect(155,y+15,24,105,7,C.wood)+rect(896,y+15,24,105,7,C.wood)+
      rect(108,y,864,24,12,'#dcac8a')+rect(115,y,850,7,3,C.cream);
  }
  function mug(x,y,s=1,color=C.red) {
    return group(x,y,s,path('M111 12C165-2 162 83 111 67','none',`stroke="${color}" stroke-width="17"`)+
      path('M0 0H118V65Q118 103 79 103H39Q0 103 0 65Z',color)+ellipse(59,3,59,14,C.cream)+
      ellipse(59,4,47,8,'#aa6b4e')+star(57,54,.65,C.cream)+
      path('M30-28C12-50 48-58 31-81M72-28C54-50 90-58 73-81','none',
        'stroke="#fff5dc" stroke-width="6" stroke-linecap="round" opacity=".65"'));
  }
  function book(x,y,s=1,color=C.red) {
    return group(x,y,s,rect(0,0,142,29,5,color)+rect(7,6,129,16,2,C.cream)+line(15,12,124,12,'#c7ad92',2));
  }
  function house(x,y,s=1,color=C.red) {
    return group(x,y,s,rect(0,84,190,218,9,color)+path('M-18 90 95 0 208 90Z',C.ink)+
      path('M-20 90 95-3 210 90','none','stroke="#edf7fc" stroke-width="14" stroke-linejoin="round"')+
      rect(22,119,55,64,8,C.gold)+rect(113,119,55,64,8,C.gold)+
      line(49,120,49,182,C.cream,5)+line(140,120,140,182,C.cream,5)+
      rect(73,224,48,78,10,C.pine)+circle(108,267,3,C.gold)+rect(-12,296,214,12,6,C.snow));
  }
  function teddy(x,y,s=1) {
    return group(x,y,s,circle(-46,9,28,'#b67c58')+circle(46,9,28,'#b67c58')+
      circle(-46,9,15,'#ecc5a1')+circle(46,9,15,'#ecc5a1')+
      ellipse(0,126,64,77,'#c99368')+ellipse(0,131,35,47,'#ecc5a1')+
      ellipse(-56,111,24,43,'#c99368')+ellipse(56,111,24,43,'#c99368')+
      ellipse(-35,190,32,23,'#b67c58')+ellipse(35,190,32,23,'#b67c58')+
      circle(0,48,63,'#c99368')+ellipse(0,67,29,23,'#f0d1ae')+
      circle(-21,40,6,C.ink)+circle(21,40,6,C.ink)+ellipse(0,58,9,6,C.ink)+
      path('M-12 76Q0 88 12 76','none',`stroke="${C.ink}" stroke-width="3" stroke-linecap="round"`)+
      rect(-54,92,108,22,9,C.red)+rect(24,105,22,59,6,C.red)+line(29,147,40,147,C.cream,4));
  }
  function snowman(x,y,s=1) {
    return group(x,y,s,circle(0,86,57,C.snow)+circle(0,7,40,C.cream)+
      rect(-45,-29,90,12,5,C.ink)+rect(-28,-72,56,47,7,C.ink)+rect(-28,-40,56,12,2,C.red)+
      circle(-13,2,4,C.ink)+circle(13,2,4,C.ink)+path('M-1 12 28 18-1 25Z',C.red)+
      path('M-13 30Q0 39 13 30','none',`stroke="${C.ink}" stroke-width="3"`)+
      rect(-40,43,80,14,6,C.red)+rect(22,51,15,46,4,C.red)+
      circle(0,80,4,C.ink)+circle(0,104,4,C.ink)+line(-48,75,-94,40,C.wood,6)+line(48,75,94,35,C.wood,6));
  }
  function sprig(x,y,s=1) {
    return group(x,y,s,line(0,0,76,-95,C.pine,5)+[20,38,56].map(a=>
      path(`M${a*.8} ${-a}q-39-4-32-28 26 1 32 28m0 0q35 5 37-18-24-8-37 18`,C.pine)).join('')+
      circle(14,-42,8,C.red)+circle(52,-77,7,C.red));
  }
  function parfait(x,y,s=1,color=C.red,variant=0) {
    return group(x,y,s,ellipse(0,172,66,11,'#253955','opacity=".15"')+
      path('M-65 0H65L45 156Q0 180-45 156Z',C.cream)+
      path('M-59 37H59L54 75Q0 94-54 75Z',color)+
      path('M-51 98H51L45 139Q0 160-45 139Z',color)+
      path('M-65 0H65L45 156Q0 180-45 156Z','none','stroke="#c3e3e9" stroke-width="5"')+
      ellipse(0,0,65,14,C.cream)+[[-32,-13],[0,-22],[30,-13]].map(([a,b],i)=>circle(a,b,16,i===variant%3?C.gold:color)).join('')+
      path('M-7-31q4-28 25-21-3 21-25 21',C.pine)+line(-43,30,-34,102,'#fff',6));
  }
  function person(x,y,color,child=false) {
    return group(x,y,child ? .72 : 1,rect(-34,23,68,86,26,color)+circle(0,0,26,'#f2cfb0')+
      path('M-26-4Q-25-36 3-29 28-27 27-3 6-20-26-4',C.ink)+
      circle(-9,2,2.6,C.ink)+circle(9,2,2.6,C.ink)+path('M-7 13Q0 19 7 13','none',`stroke="${C.ink}" stroke-width="2.5" stroke-linecap="round"`));
  }
  function winterBase(seed) {
    let state=Math.abs(seed)%233280;
    const rnd=()=> (state=(state*9301+49297)%233280)/233280;
    return ellipse(540,205,445,200,'url(#glow)')+
      Array.from({length:36},()=>circle(36+rnd()*1008,15+rnd()*365,1.5+rnd()*2.2,C.cream,`opacity="${.25+rnd()*.45}"`)).join('')+
      path('M0 412Q180 370 350 410T700 411T1080 405V460H0Z',C.snow)+ellipse(540,429,410,18,'#cadae4','opacity=".4"');
  }
  function archivedPet(x,y,s=1,color=C.wood) {
    return group(x,y,s,
      path('M57 155C137 172 151 98 113 85','none',`stroke="${color}" stroke-width="24" stroke-linecap="round"`)+
      ellipse(0,126,59,77,color)+ellipse(0,140,32,49,C.cream)+
      rect(-46,171,40,22,11,color)+rect(6,171,40,22,11,color)+
      path('M-55 15-57-43-16-13M55 15 57-43 16-13',color)+
      path('M-45-9-47-28-29-13M45-9 47-28 29-13',C.red)+
      ellipse(0,24,66,54,color)+ellipse(-23,38,25,19,C.cream)+ellipse(23,38,25,19,C.cream)+
      ellipse(-24,17,5,8,C.ink)+ellipse(24,17,5,8,C.ink)+path('M-8 30H8L0 39Z',C.red)+
      path('M0 39Q-8 52-17 43M0 39Q8 52 17 43','none',`stroke="${C.ink}" stroke-width="3" stroke-linecap="round"`)+
      [-1,1].map(d=>line(d*40,34,d*83,23,C.cream,3)+line(d*42,45,d*85,49,C.cream,3)).join('')+
      rect(-47,68,94,18,8,C.pine)+circle(0,85,9,C.gold));
  }
  function dog(x,y,s=1,color='#d9a66b') {
    return group(x,y,s,
      path('M-60 134Q-129 110-100 69','none',`stroke="${color}" stroke-width="25" stroke-linecap="round"`)+
      ellipse(0,126,65,76,color)+ellipse(0,140,34,50,C.cream)+
      rect(-56,172,47,24,12,color)+rect(9,172,47,24,12,color)+
      circle(0,21,65,color)+ellipse(-57,31,23,59,C.wood, 'transform="rotate(18 -57 31)"')+
      ellipse(57,31,23,59,C.wood,'transform="rotate(-18 57 31)"')+
      circle(-23,12,6,C.ink)+circle(23,12,6,C.ink)+ellipse(0,40,33,27,C.cream)+
      ellipse(0,29,13,9,C.ink)+path('M-17 49Q0 68 17 49','none',`stroke="${C.ink}" stroke-width="4" stroke-linecap="round"`)+
      path('M-5 59H11V69Q3 81-5 69Z',C.red)+rect(-45,78,90,16,7,C.red)+star(0,101,.42,C.gold));
  }
  function fairyLights(points,colors=[C.gold,C.red,C.mint,C.lilac]) {
    return points.map(([x,y],i)=>circle(x,y+12,23,colors[i%colors.length],'opacity=".12"')+
      line(x,y-3,x,y+6,C.ink,3)+ellipse(x,y+13,7,12,colors[i%colors.length])+
      ellipse(x-2,y+9,2,4,C.cream,'opacity=".8"')).join('');
  }

  // Дата передаётся из make_card.py как date.toordinal() % 233280.
  const MARZHIK_FROM = 40125; // 15 декабря 2026. Архивные открытки остаются прежними.
  const fleece = '#fff5de', curl = '#ebd6af', caramel = '#e4a16e', hoof = '#493345';
  const stroke = (d,color,width) => path(d,'none',
    `stroke="${color}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round"`);

  function marzhikFace(v) {
    const eye = (x,closed) => closed
      ? stroke(`M${x-8} 3q8-12 16 0`,C.ink,4.5)
      : ellipse(x,0,8.5,11.5,C.ink)+circle(x+2,-4,3.2,'#fff');
    const hornAndEar = path('M48-6Q75-16 99 6Q86 35 56 17Z',caramel)+
      path('M58 1Q72-5 91 8Q78 23 58 10Z','#d97a68')+
      circle(63,-36,31,'#aa5c3f')+
      stroke('M40-46C50-73 92-63 86-32C81-10 50-14 56-33Q60-44 70-36','#f3bb63',12)+
      stroke('M52-55Q68-65 81-49','#ffe29b',3.5);
    const face = ellipse(0,-3,65,60,fleece)+
      [-1,1].map(d=>`<g transform="scale(${d} 1)">`+
        circle(49,21,20,fleece)+circle(34,40,16,fleece)+hornAndEar+'</g>').join('')+
      path('M-51-11C-48-47 48-47 51-11Q54 12 34 35Q0 65-34 35Q-54 12-51-11Z',caramel)+
      ellipse(-37,14,9,5,'#f27e70')+ellipse(37,14,9,5,'#f27e70')+
      ellipse(0,27,32,23,'#ffdbad')+
      eye(-24,v===2)+eye(24,v!==1)+
      path('M-11 28Q0 47 11 28L0 24Z','#ee7975')+
      stroke('M-15 27Q-9 34 0 24Q9 34 15 27M0 23V19',hoof,3.1)+
      path('M-8 14Q-9 10 0 10T8 14L2 20Q0 22-2 20Z',hoof)+
      [[-40,-37,18],[40,-37,18],[-22,-56,22],[22,-55,23],[0,-65,23],[0,-35,24]]
        .map(([x,y,r])=>circle(x,y,r,fleece)).join('')+
      stroke('M-21-60q-5-11 7-14t9 9M-43-33q-7-10 5-13M32-50q10-2 11 7M-10-41c7-12 23-1 14 7q-4 4-8 0',curl,3.5);
    return `<g transform="rotate(${[-5,6,-3][v]})">${face}</g>`;
  }

  function clovenHoof(x,y,s=1) {
    return group(x,y,s,path('M-14 4Q-14-11 0-11T14 4Q14 13 3 11L0 5-3 11Q-14 13-14 4Z',hoof)+
      stroke('M-8 0q0-4 4-5','#856078',2.6));
  }

  function marzhik(x,y,s,v,{left=[-48,98],right=[74,62],prop='',hat='',flip=false}={}) {
    const arms=[left,right];
    return group(x,y,s,`<g data-character="marzhik" transform="scale(${flip?-1:1} 1)">`+
      ellipse(0,132,68,8,C.ink,'opacity=".14"')+
      [-30,30].map(a=>line(a,104,a,123,caramel,21)+clovenHoof(a,124,1.09)).join('')+
      ellipse(0,80,55,39,fleece)+
      [[-41,68],[-49,89],[-33,103],[-11,107],[11,107],[33,103],[49,89],[41,68]]
        .map(([a,b])=>circle(a,b,17,fleece)).join('')+
      stroke('M-18 95q-12 7-17-5M9 100q0-10 9-8t6 9M-9 112q8 6 12 1',curl,3)+
      arms.map(([a,b],i)=>line(i?41:-41,80,a,b,caramel,19)+
        circle((a+2*(i?41:-41))/3,(b+160)/3,13, fleece)).join('')+
      path('M-40 49Q-65 72-87 62L-92 85Q-55 99-27 63Z','#147768')+
      line(-77,67,-81,85,C.mint,6)+
      rect(-54,37,108,31,14,'#168474')+rect(-45,56,90,5,3,C.mint)+
      circle(-17,70,11,C.gold)+circle(-17,74,3,hoof)+line(-17,75,-17,80,hoof,2)+
      marzhikFace(v)+hat+prop+
      arms.map(([a,b])=>clovenHoof(a,b)).join('')+
      '</g>');
  }

  function wrappedSweet(x,y,s,angle,color,trim=C.cream) {
    return group(x,y,s,`<g transform="rotate(${angle})">`+
      path('M-15 0-41-17-38-4-43 4-39 16ZM15 0 41-17 38-4 43 4 39 16Z',color)+
      path('M-19 0-37-5-34 4ZM19 0 37-5 34 4Z',C.ink,'opacity=".2"')+
      rect(-22,-16,44,32,13,color)+
      path('M-12-15H-4L-11 15Q-16 15-18 11ZM5-16H13L6 16H-2Z',trim)+
      line(-12,-9,10,-9,'#fff9',3)+'</g>');
  }

  function teaAndSweets(v) {
    // Коробка без крышки на переднем плане, конфеты видны между двумя краями.
    const lid = '<g transform="translate(739 228) rotate(24)">'+
      rect(-13,-16,32,147,6,'#d64756')+rect(-16,43,38,30,2,C.gold)+
      path('M16 57C49 3 85 26 51 51Q39 60 16 57M16 57C85 55 85 97 50 86Q31 79 16 57Z',C.gold)+'</g>';
    const box = rect(415,254,275,98,11,'#b84253')+
      ellipse(552,255,138,24,'#8d384d')+
      wrappedSweet(481,219,1.08,-29,'#ee7378')+
      wrappedSweet(577,205,1.08,13,'#58c8b1')+
      wrappedSweet(640,228,1.06,-25,'#f3ba50')+
      wrappedSweet(445,253,.98,16,'#9c88df')+
      wrappedSweet(526,238,1.17,21,'#f8bc56')+
      wrappedSweet(600,248,1.08,-2,'#ee7378')+
      wrappedSweet(663,257,.84,18,'#67b6d8')+
      rect(415,269,275,83,9,'#e9515f')+rect(410,263,285,14,6,'#fb7878')+
      rect(531,264,41,88,1,C.gold)+rect(538,264,5,88,1,'#ffe4a1')+
      [446,497,607,658].map((a,i)=>star(a,i%2?321:300,.38,C.cream)).join('');
    const porcelain=[C.pine,C.lilac,C.red][v];
    const cups=[0,1,2].map(i=>group(108,302-i*42,.78,
      `<g transform="rotate(${[0,-5,3][i]})">`+
      stroke('M-50 10C-85-1-84 46-44 42',porcelain,11)+
      path('M-54 0H54Q53 64 0 64T-54 0',porcelain)+
      ellipse(0,2,54,9,C.cream)+ellipse(0,3,42,5,'#b5ddd9')+star(0,31,.6,C.cream)+'</g>')).join('');
    const teaTable = '<g transform="translate(-94.5 0) scale(1.175 1)">'+table(353)+'</g>';
    return windowPane(417,21,265,203)+teaTable+
      star(178,50,.62)+star(857,69,.86)+ellipse(108,353,54,6,C.ink,'opacity=".17"')+cups+
      ellipse(855,351,106,13,C.cream)+mug(788,221,1.2,porcelain)+
      lid+box;
  }

  function marzhikStory(icon,v) {
    const color=[C.red,C.lilac,C.mint][v];
    switch(icon) {
      case 'tea':
        return marzhik(265,175,1.33,v,{left:[-42,91],right:[91,43],
          prop:wrappedSweet(101,21,1.02,-22,'#df4960')});
      case 'gift':
        return marzhik(285,174,1.19,v,{left:[-46,95],right:[46,95],
          prop:gift(-52,49,1,color)+stroke('M46 97Q82 77 88 135',C.gold,7)});
      case 'pets':
        return marzhik(345,216,1.38,v,{right:[112,111]});
      case 'lights':
        return marzhik(357,211,1.12,v,{left:[-42,86],right:[64,53],
          prop:stroke('M-60 84Q5 128 72 49Q93 44 125 113',C.ink,3)+
            fairyLights([[-24,99],[6,96],[33,81],[90,56]])});
      case 'heart':
        return marzhik(343,265,1.16,v,{left:[-41,93],right:[41,93],
          prop:path('M0 122C-98 69-29 37 0 71C29 37 98 69 0 122Z',C.red)+star(0,89,.58,C.cream)});
      case 'smile':
        return marzhik(585,266,1.14,v,{right:[83,58],
          prop:circle(96,36,24,C.snow)+circle(104,28,6,'#fff')+
            circle(164,-11,5,C.snow)+circle(134,6,4,C.snow)});
      case 'snowflake':
        return marzhik(245,255,1.26,v,{right:[104,28],
          prop:stroke('M116 10l14-8M111 2l5-12M113 46l11 4',C.cream,4)});
      case 'candy':
        return marzhik(197,260,1.2,v,{right:[88,75],prop:
          line(88,76,123,1,C.cream,8)+circle(123,1,30,C.cream)+
          stroke('M122 1q-5-9 6-8C145-2 125 25 110 9S121-34 141-13',C.red,8)});
      case 'family':
        return marzhik(683,283,1.04,v,{left:[-60,91],right:[60,91],
          prop:path('M-64 62Q-23 56 0 74Q23 56 64 62V115Q29 110 0 126Q-29 110-64 115Z',C.red)+
            star(-30,88,.6,C.gold)+line(0,75,0,123,C.cream,4)+star(30,88,.43,C.cream)});
      case 'tree':
        return marzhik(291,214,1.1,v,{right:[80,46],
          prop:line(85,45,105,78,C.gold,4)+circle(105,103,26,color)+
            rect(99,73,12,10,3,C.gold)+star(105,103,.6,C.cream)});
      case 'star':
        return marzhik(214,211,1.08,v,{right:[79,73],
          prop:line(76,77,131,3,C.wood,6)+star(128,6,1.37)+star(128,6,.79,C.cream)});
      case 'cake':
        return marzhik(864,216,1.1,v,{flip:true,right:[79,69],
          hat:rect(-46,-85,92,48,10,C.snow)+circle(-34,-90,27,C.cream)+
            circle(34,-90,27,C.cream)+circle(0,-103,33,C.cream),
          prop:line(76,79,117,6,C.blue,9)+ellipse(117,6,16,25,C.snow,'transform="rotate(23 117 6)"')});
      case 'toy':
        return marzhik(764,198,1.26,v,{flip:true,right:[95,56],
          prop:group(5,22,1,path('M90 19Q42-28 54 26Q70 38 90 19Q140-28 127 26Q112 38 90 19Z',color)+circle(90,17,11,C.gold))});
      case 'pancakes':
        return marzhik(241,201,1.28,v,{right:[78,61],
          prop:line(74,60,115,23,C.wood,10)+rect(101,5,59,23,6,C.ink)+
            rect(93,-2,76,12,6,'#d39152')+ellipse(131,-1,38,7,'#f7cd84')+
            circle(120,-11,8,C.red)+circle(135,-13,8,C.lilac)});
    }
  }
  const SCENES = {
    pets: {id:'pets-playtime', title:'Кот и пёс: время играть', top:'#4e536f', bottom:'#283d50', draw(v,withMarzhik) {
      return windowPane(416,15,248,188)+
        rect(105,223,870,161,42,'#395e69')+rect(80,269,87,126,30,C.mint)+rect(913,269,87,126,30,C.mint)+
        rect(187,300,706,80,24,'#2d4c59')+ellipse(540,414,367,32,'#d8b7a1')+
        (withMarzhik?'':archivedPet(337,153,1.16,[C.wood,'#bdaba4','#cb9862'][v]))+dog(726,144,1.2)+
        circle(531,376,31,C.red)+path('M505 360Q532 369 548 399M516 401Q532 376 560 370','none',`stroke="${C.cream}" stroke-width="4"`)+
        circle(855,390,28,C.lilac)+path('M837 373Q865 381 875 402M829 387Q855 394 863 417M852 365Q840 394 878 389','none',`stroke="${C.cream}" stroke-width="3"`)+
        path('M879 395Q924 419 957 393','none',`stroke="${C.lilac}" stroke-width="4" stroke-linecap="round"`)+
        group(withMarzhik?-110:0,0,1,path('M189 393H264L254 420H199Z',C.gold)+ellipse(226,392,38,9,C.cream))+
        path('M511 239C485 215 501 194 518 208C538 188 558 211 532 233L520 245Z',C.red)+
        pine(132,104,.75,C.pine,false)+star(850,83,.75,C.gold);
    }},
    lights: {id:'december-lights', title:'Зажигаем декабрь', top:'#484769', bottom:'#263c54', draw(v,withMarzhik) {
      const bulbs=Array.from({length:11},(_,i)=>[160+i*76,24+70*Math.sin(i*Math.PI/10)]);
      return windowPane(326,21,428,269)+
        path('M160 24Q540 166 920 24','none',`stroke="${C.ink}" stroke-width="5"`)+fairyLights(bulbs)+
        line(540,126,540,178,C.gold,3)+star(540,210,1.55,C.gold)+star(540,210,1.05,C.cream)+
        group(withMarzhik?-44:0,withMarzhik?-60:0,1,line(254,121,254,205,C.gold,3)+
          circle(254,238,32,[C.red,C.lilac,C.mint][v])+rect(246,202,16,10,3,C.gold))+
        line(826,115,826,195,C.gold,3)+circle(826,226,30,C.mint)+rect(818,192,16,10,3,C.gold)+
        table(361)+(withMarzhik?'':mug(235,300,.48,C.red))+mug(758,301,.48,C.pine)+
        rect(468,313,58,46,8,C.wood)+ellipse(497,314,29,10,C.cream)+ellipse(497,313,14,5,C.gold)+
        path('M521 334Q589 288 698 334','none',`stroke="${C.ink}" stroke-width="3"`)+
        fairyLights([[554,320],[601,310],[648,316],[688,330]])+
        pine(133,205,1.1,C.pine,false)+gift(896,318,.58,C.lilac);
    }},
    gift: {id:'gift-workshop', title:'Мастерская подарков', top:'#315568', bottom:'#173047', draw(v,withMarzhik) {
      const stringX=withMarzhik?130:163;
      return windowPane(413,28,245,222)+line(stringX,0,stringX,119,C.gold,3)+line(860,0,860,89,C.gold,3)+
        star(stringX,135,1.1)+star(860,105,.8,C.cream)+table(352)+(withMarzhik?'':gift(220,235,1.05,[C.red,C.lilac,C.mint][v]))+
        gift(675,199,1.4,C.pine)+gift(497,277,.65,C.lilac)+
        rect(387,323,64,28,7,C.gold)+ellipse(419,323,32,8,C.cream)+
        path('M475 342 541 315M482 318 538 345','none',`stroke="${C.ink}" stroke-width="5" stroke-linecap="round"`)+
        circle(464,345,11,'none',`stroke="${C.red}" stroke-width="5"`)+circle(473,316,11,'none',`stroke="${C.red}" stroke-width="5"`);
    }},
    heart: {id:'warm-windows', title:'Тёплые окна', top:'#455574', bottom:'#23334e', draw(v) {
      return pine(120,136,1.8,C.pine,false)+pine(926,156,1.6,C.pine,false)+
        house(180,174,.75,C.lilac)+house(407,75,1.05,[C.red,C.pine,C.wood][v])+house(744,187,.72,C.blue)+
        circle(508,308,24,C.pine)+circle(508,308,13,C.red)+star(508,306,.35,C.cream)+
        path('M303 424q130-55 235 0','none','stroke="#c7dce8" stroke-width="6" stroke-linecap="round" stroke-dasharray="5 22"')+
        star(790,66,.6)+star(289,69,.38,C.cream);
    }},
    smile: {id:'snowy-street', title:'Снежная улица', top:'#355e79', bottom:'#1c3957', draw(v) {
      return house(290,90,1.03,[C.lilac,C.red,C.wood][v])+house(602,150,.84,C.pine)+pine(931,182,1.8,C.pine,false)+
        line(136,100,136,404,C.ink,13)+rect(111,399,50,12,6,C.ink)+
        rect(109,41,54,72,12,C.gold)+rect(117,50,38,52,6,C.cream)+path('M100 44 136 15 172 44Z',C.ink)+
        circle(136,78,73,C.gold,'opacity=".07"')+snowman(808,307,.76)+star(610,64,.55);
    }},
    snowflake: {id:'snow-globe', title:'Снежный шар', top:'#344f7d', bottom:'#233258', draw(v,withMarzhik) {
      return circle(540,211,184,'#759fbc','fill-opacity=".35" stroke="#d6eff8" stroke-width="7"')+
        path('M369 282Q500 231 706 276Q702 360 618 382H461Q392 350 369 282Z',C.snow)+
        pine(433,203,1,C.pine,false)+pine(651,166,1.25,C.pine,false)+house(486,179,.51,[C.red,C.lilac,C.wood][v])+
        circle(456,111,8,C.cream)+circle(590,82,5,C.cream)+circle(667,136,6,C.cream)+circle(606,280,5,C.cream)+
        path('M406 175Q419 101 479 67','none','stroke="#fff5dc" stroke-width="13" stroke-linecap="round" opacity=".55"')+
        rect(420,371,240,54,18,C.wood)+rect(401,411,278,20,10,'#e1b894')+star(540,397,.5)+
        star(249,withMarzhik?81:172,.7,C.cream)+star(830,120,.8,C.cream)+
        (withMarzhik?'':pine(203,275,1.1,C.pine,false))+pine(873,265,1.25,C.pine,false);
    }},
    candy: {id:'sweet-shop', title:'Лавка сладостей', top:'#4c4b70', bottom:'#283650', draw(v,withMarzhik) {
      const jars=[C.red,C.lilac,C.mint];
      return rect(211,127,658,258,25,C.cream)+rect(246,164,588,183,12,'#e8d3c3')+
        rect(196,63,688,69,10,C.red)+Array.from({length:10},(_,i)=>
          path(`M${199+i*68} 63h34v59q-17 36-34 0Z`,C.cream)).join('')+
        rect(187,368,706,32,10,C.wood)+(withMarzhik?[430,588,740]:[360,540,720]).map((x,i)=>
          rect(x-52,213,104,142,17,'#eaf4ef')+rect(x-57,204,114,21,7,jars[(i+v)%3])+
          [0,1,2,3,4,5].map(n=>circle(x-26+(n%2)*50,253+Math.floor(n/2)*35,14,jars[(i+n)%3])).join('')).join('')+
        (withMarzhik?pine(956,187,1.4):pine(130,239,1.4))+gift(886,338,.7,C.lilac)+star(540,27,.8);
    }},
    family: {id:'family-evening', title:'Вечер в гостиной', top:'#375c59', bottom:'#1b383f', draw(v) {
      return windowPane(732,28,208,232)+rect(177,215,404,169,40,C.pine)+rect(156,272,67,119,25,C.mint)+
        rect(544,272,67,119,25,C.mint)+rect(227,331,309,55,19,'#28665e')+
        person(291,216,C.red)+person(472,216,C.lilac)+person(383,267,[C.gold,C.blue,C.red][v],true)+
        path('M330 308Q374 290 409 308V354Q371 335 330 354Z',C.cream)+
        path('M409 308Q443 290 476 304V349Q438 337 409 354Z','#e5d5ba')+line(409,310,409,353,C.wood,3)+
        line(110,124,110,376,C.gold,7)+path('M45 137 73 59 145 59 176 137Z',C.cream)+
        rect(764,350,179,19,7,C.wood)+rect(837,366,15,63,4,C.wood)+mug(798,292,.5,C.red)+
        ellipse(392,421,268,24,'#be9e9c','opacity=".6"');
    }},
    tree: {id:'tree-square', title:'Ёлка на площади', top:'#284e66', bottom:'#183749', draw(v) {
      return house(126,208,.65,C.wood)+house(814,190,.7,C.lilac)+
        pine(540,23,3.12,[C.pine,'#438e79','#427c73'][v])+snowman(840,339,.55)+
        rect(187,361,180,17,5,C.wood)+rect(187,332,180,14,4,C.wood)+
        line(207,379,207,416,C.ink,7)+line(347,379,347,416,C.ink,7)+
        gift(417,343,.7,C.red)+gift(583,348,.63,C.lilac)+star(293,102,.7,C.cream)+star(805,97,.55,C.gold);
    }},
    star: {id:'star-studio', title:'Мастерская звёзд', top:'#4e5177', bottom:'#293754', draw(v,withMarzhik) {
      return windowPane(391,22,300,242)+(withMarzhik?[94,770,889]:[190,319,770,889]).map((x,i)=>
        line(x,0,x,58+i%2*60,C.gold,2)+star(x,94+i%2*60,[1.5,.7,1.3,.75][i],[C.gold,C.cream,C.red,C.cream][i])).join('')+
        table(356)+path('M278 316 438 292 478 344 314 349Z',C.cream)+
        star(373,324,.8,[C.gold,C.red,C.lilac][v])+star(600,322,1.05,C.red)+
        rect(725,296,65,58,9,C.wood)+[0,1,2,3].map(i=>line(738+i*13,300,735+i*13,248,[C.red,C.gold,C.lilac,C.mint][i],7)).join('')+
        circle(508,329,5,C.red)+circle(520,347,5,C.gold)+circle(538,331,5,C.mint);
    }},
    tea: {id:'tea-by-window', title:'Чай у окна', top:'#55465e', bottom:'#30364d', draw(v,withMarzhik) {
      if(withMarzhik) return teaAndSweets(v);
      return windowPane(402,25,279,235)+table(353)+book(218,313,.94,C.lilac)+book(231,287,.85,C.pine)+
        mug(479,228,1.12,[C.red,C.pine,C.lilac][v])+ellipse(545,355,108,13,C.cream)+
        ellipse(775,281,65,66,C.mint)+rect(747,211,56,16,7,C.pine)+circle(775,204,9,C.gold)+
        path('M825 264q72-48 58 13-12 38-45 31','none',`stroke="${C.mint}" stroke-width="19"`)+
        path('M713 264 677 233 685 295 721 310Z',C.mint)+
        ellipse(771,350,47,8,C.pine)+sprig(177,350,.9)+star(240,95,.6,C.gold);
    }},
    cake: {id:'dessert-kitchen', title:'Кухня с десертами', top:'#59516a', bottom:'#33384e', draw(v,withMarzhik) {
      return windowPane(385,22,303,220)+rect(153,150,151,12,5,C.wood)+(withMarzhik?'':rect(775,150,150,12,5,C.wood))+
        (withMarzhik?[185,239]:[185,239,806,861]).map((x,i)=>rect(x,91,35,58,7,[C.cream,C.red,C.mint,C.cream][i])+rect(x-3,84,41,12,4,C.gold)).join('')+
        table(363)+parfait(withMarzhik?268:327,196,.92,C.red,v)+parfait(withMarzhik?455:540,150,1.15,[C.lilac,C.red,'#e7b84e'][v],v)+
        parfait(withMarzhik?634:757,196,.92,C.mint,v)+sprig(withMarzhik?132:168,345,.8)+star(withMarzhik?745:868,47,.64,C.gold);
    }},
    toy: {id:'toy-workshop', title:'Игрушечная мастерская', top:'#455977', bottom:'#273b56', draw(v,withMarzhik) {
      return windowPane(694,29,224,225)+rect(144,166,223,16,5,C.wood)+gift(172,96,.6,C.lilac)+
        star(302,126,.95,C.gold)+table(367)+teddy(527,87,1.3)+(withMarzhik?'':gift(749,271,.95,[C.red,C.lilac,C.mint][v]))+
        rect(208,311,139,36,8,C.pine)+rect(225,281,54,34,7,C.red)+rect(216,272,73,12,4,C.gold)+
        [237,318].map(x=>circle(x,351,17,C.ink)+circle(x,351,8,C.gold)).join('')+circle(337,304,12,C.gold);
    }},
    pancakes: {id:'winter-breakfast', title:'Зимний завтрак', top:'#4b5d68', bottom:'#293c4c', draw(v,withMarzhik) {
      return windowPane(393,20,294,221)+table(373)+ellipse(536,353,228,38,C.blue)+ellipse(536,343,210,27,C.cream)+
        [0,1,2].map(i=>rect(390,288-i*21,292,26,13,'#c68c4b')+ellipse(536,285-i*21,146,24,'#efbf74')).join('')+
        path('M425 245q30-25 66-10t65-2q48-8 91 14l-15 21q-11 13-19-1-10-13-16 13-12 24-21-5-9-16-28-1-30 17-51-9-25-19-58 0Z','#b26c3c')+
        rect(510,218,47,24,6,C.gold)+[[-31,-12],[0,-28],[29,-9]].map(([x,y])=>circle(537+x,216+y,13,[C.red,C.lilac,C.red][v])).join('')+
        mug(795,285,.58,C.red)+sprig(withMarzhik?696:193,359,.9)+star(211,withMarzhik?49:91,.55,C.gold);
    }}
  };
  function build(icon,seed=7) {
    const numeric=Number.isFinite(Number(seed))?Math.abs(Math.floor(Number(seed))):7;
    const key=Object.hasOwn ? (Object.hasOwn(SCENES,icon)?icon:'gift') :
      (Object.prototype.hasOwnProperty.call(SCENES,icon)?icon:'gift');
    const item=SCENES[key], variant=numeric%3, withMarzhik=numeric>=MARZHIK_FROM;
    const title=withMarzhik&&key==='pets'?'Маржик и пёс: время играть':item.title;
    const svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 460" role="img" aria-label="${title}${withMarzhik?' · Барашек Маржик':''}"><defs>`+
      '<radialGradient id="glow"><stop offset="0" stop-color="#fff2cd" stop-opacity=".17"/><stop offset="1" stop-color="#fff2cd" stop-opacity="0"/></radialGradient>'+
      `</defs>${winterBase(numeric)}${item.draw(variant,withMarzhik)}${withMarzhik?marzhikStory(key,variant):''}</svg>`;
    return {id:item.id,title,top:item.top,bottom:item.bottom,variant,svg,withMarzhik};
  }
  const api={build,icons:Object.keys(SCENES)};
  if (typeof module!=='undefined' && module.exports) module.exports=api;
  root.NGScenes=api;
})(typeof window!=='undefined'?window:globalThis);
