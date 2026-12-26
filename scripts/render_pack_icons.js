// Original inventory illustrations. Run: node scripts/render_pack_icons.js
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const { Resvg } = require('../Saved/MapTools/node_modules/@resvg/resvg-js');
const root = path.resolve(__dirname, '..');
const output = path.join(root, 'Saved', 'PackIcons');
const keys = JSON.parse(fs.readFileSync(path.join(root, 'data/seed/items.seed.json'), 'utf8'))
  .map(item => item.item_id).concat(['Patrol', 'Worker', 'Scout']);

const ink = '#141a1b', hi = '#fff2ce', warm = '#eeac54', sea = '#8ef8ca';
const art = {};
const repeat = (n, f) => Array.from({ length:n }, (_, i) => f(i)).join('');
const group = (transform, content) => `<g transform="${transform}">${content}</g>`;
const tilt = (angle, content) => group(`rotate(${angle} 128 90)`, content);
const at = (x, y, a, content) => group(`translate(${x} ${y}) rotate(${a})`, content);
const color = c => c === 'none' || c.startsWith('#') ? c : `url(#${c})`;
function style(fill, edge, w, alpha) {
  return `fill="${color(fill)}" stroke="${color(edge)}" stroke-width="${w}" opacity="${alpha}"`;
}
const p = (d,f,s=ink,w=1.6,o=1) => `<path d="${d}" ${style(f,s,w,o)}/>`;
const line = (d,c=hi,w=1,o=1) => p(d,'none',c,w,o);
const stitch = d => `<g stroke-dasharray="2.5 2.4">${line(d,hi,1,.64)}</g>`;
const box = (x,y,w,h,r,f,s=ink,b=1.5,o=1) =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" ${style(f,s,b,o)}/>`;
const oval = (x,y,a,b,f,s=ink,w=1.5,o=1) =>
  `<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" ${style(f,s,w,o)}/>`;
const label = (x,y,t,size,c=ink) =>
  `<text x="${x}" y="${y}" fill="${c}" font-family="Arial" font-weight="900" text-anchor="middle" font-size="${size}" letter-spacing=".7">${t}</text>`;
const rivet = (x,y,r=3) => oval(x,y,r,r,'steel',ink,1)+line(`M${x-r*.55} ${y+r*.5}l${r*1.1} -${r}`,ink,1);
const scuff = (x,y,n=3) => repeat(n,i=>line(`M${x+i*4} ${y+(i%3)*2}l${i%2+2} -${i%4+1}`,hi,1,.58));
const gradients = {
  steel:'ced9d5 f3f1dc 879494 4d5c60 a2aba7', gun:'919d9f 5f6e72 303b40 1c242b 455055',
  tire:'555e61 343c3c 1d2326 111516 30363b', brass:'a86b2e ffd986 fff4c6 d49944 80451e e7b258',
  copper:'a5482a f0a57a ffd8aa b35a32 653321 c06b33', red:'ff9960 c75333 822c20 4f2018 983928',
  cream:'b9af89 fbf2d1 e0d5aa a89a73 695e47', blue:'81d1ca 397577 234147 112931 488085',
  wood:'db9952 a55c33 693a22 452b20 84482b', paper:'ede1b7 e2c797 bf8d5d 905f42',
  gold:'ab6823 f7c35e fff8bb db9233 ffe990 bd6c22', iron:'93a4a5 64787b 364346 243033',
  cloth:'9a9b75 727650 494d37 30372e', tan:'d7bd86 b39967 836442 514232',
  teal:'8cb8b1 588789 36585d 253d41', ochre:'ffca68 de872e aa451d 742b21',
  lens:'acfff2 4fa4a6 204559 0e202e 35586b', led:'b2ffe0 4cf9bd 17a084 0c473d',
};
const axial = ['steel','gun','tire','brass','copper','red','cream','blue','wood'];
const defs = Object.entries(gradients).map(([id, stops])=>{
  const palette = stops.split(' ');
  const dir = axial.includes(id) ? 'x2="1" y2="0"' : 'x2=".45" y2="1"';
  return `<linearGradient id="${id}" ${dir}>${palette.map((c,i)=>
    `<stop offset="${i/(palette.length-1)}" stop-color="#${c}"/>`).join('')}</linearGradient>`;
}).join('') +
  '<pattern id="check" width="4" height="4" patternUnits="userSpaceOnUse">'+
  line('M0 0L4 4M0 4L4 0','#0c1213',.9,.7)+'</pattern>';

function ticket(rare) {
  const outline = 'M29 48H226V77C208 78 208 102 226 103V132H29V103C47 102 47 78 29 77Z';
  const stamp = rare ? '#774013' : '#703621';
  return tilt(-14,group('translate(1 4)',p(outline,rare?'#8a5926':'#815034'))+
    p(outline,rare?'gold':'paper',rare?'#ffe8a2':'#c8a677',2)+
    line('M34 71V53H220V72M34 108V126H220V108',stamp,2)+
    line('M38 69V57H162M38 110V122H162',stamp)+
    repeat(15,i=>oval(171,54+5*i,1.4,1.35,stamp,'none'))+
    label(104,76,rare?'PREMIERE':'C I N E M A',10,stamp)+
    label(106,100,'ADMIT ONE',17,stamp)+label(105,115,rare?'G A L A   01':'TKT   047915',8,stamp)+
    at(198,90,-90,label(0,4,rare?'000001':'047915',12,stamp))+
    repeat(2,i=>at(53+i*100,72,0,p('M0 -6L2 -2L6 -2L3 1L4 5L0 3L-4 5L-3 1L-6 -2L-2 -2Z',stamp,'none')))+
    (rare ? p('M110 49H130L78 131H58Z','#fffcec','none',0,.24)+
      p('M155 23L158 44L176 48L158 51L155 70L152 51L136 48L152 44Z',hi,'none') :
      line('M61 49L65 66L62 99L69 130M137 50L128 76L132 108L128 131',hi,2,.35)+
      line('M39 107l13 -8M67 128l17 -8M139 55l23 6M193 64l6 11',stamp,2,.26)));
}
art.currency_old_movie_ticket = ticket(false);
art.relic_golden_admit_one_ticket = ticket(true);

art.consumable_almond_water = tilt(13,
  p('M108 34H148V45Q166 52 166 68V145Q166 162 128 162T90 145V68Q90 52 108 45Z','steel')+
  box(104,17,48,28,6,'blue')+oval(128,18,23,5,'teal')+
  repeat(10,i=>line(`M${108+i*4.4} 25v14`,ink,1.6,.68))+
  line('M105 43Q128 49 151 43M91 64Q128 75 165 64M91 145Q128 156 165 145',ink,2)+
  p('M90 68Q128 78 166 68V139Q128 150 90 139Z','cream')+
  p('M90 72Q128 82 166 72V95Q128 103 90 95Z','blue','none')+
  label(128,91,'ALMOND',12,hi)+label(128,136,'W A T E R',9)+
  p('M127 125Q102 120 126 101Q145 121 127 125','teal')+
  p('M129 123Q127 107 145 105Q144 122 129 123','wood')+
  line('M98 69V136M101 57L109 51',hi,3,.52)+scuff(142,148));

art.item_flashlight = tilt(-24,
  box(33,69,156,45,12,'iron')+box(30,68,25,47,6,'gun')+
  box(58,71,84,40,5,'tire')+box(58,71,84,40,5,'check')+
  repeat(5,i=>line(`M${33+i*4.6} 74v35`,ink,2))+
  box(102,76,30,16,6,'gun')+box(107,76,17,11,4,'ochre')+
  p('M141 68L181 50H200V132H181L141 113Z','iron')+
  repeat(3,i=>line(`M${149+i*8} ${66-i*4}l0 ${49+i*8}`,ink,4))+
  oval(194,91,26,42,'tire')+oval(198,91,23,39,'steel')+oval(200,91,19,34,'lens')+
  oval(198,91,12,23,'steel')+oval(200,91,7,12,hi)+
  line('M184 86Q188 61 201 61M61 73H98',hi,2.5,.8)+scuff(123,105));

art.tool_meg_entity_scanner = tilt(13,
  box(98,10,11,54,5,'gun')+box(94,38,19,24,3,'tire')+
  box(138,44,27,14,3,'steel')+repeat(6,i=>line(`M${140+i*4} 47v9`,ink,2))+
  box(80,56,104,106,13,'tire')+box(76,51,101,106,12,'teal')+
  box(82,57,89,94,7,'iron')+box(89,65,74,48,6,'tire')+box(93,69,66,40,3,'#092e2f')+
  repeat(6,i=>line(`M${98+i*11} 70v38M94 ${72+i*7}h64`,sea,.6,.27))+
  line('M95 91H107L111 98L117 77L123 101L128 86L133 92H155',sea,2.8)+
  label(116,124,'M.E.G.',10,hi)+repeat(5,i=>box(92,129+i*3,36,1.5,0,ink,'none'))+
  oval(150,132,12,12,'tire')+oval(150,132,9,9,'ochre')+line('M150 131l4 -6',hi,2)+
  rivet(86,61)+rivet(166,147)+line('M82 54H147',hi,1.5,.6));

art.tool_bntg_crowbar = tilt(-30,
  p('M19 102L43 82H195C238 82 236 33 205 33Q183 34 175 51L173 67L185 61Q197 40 208 55Q219 71 193 70H41L14 88Z','iron')+
  p('M49 71H194C220 71 218 48 202 48L195 34C240 20 252 81 197 83H49Z','ochre')+
  line('M51 73H193Q225 71 211 51M18 89L42 73',hi,2,.78)+
  line('M53 80H189','#672915',3)+box(84,69,46,16,2,'tire')+
  repeat(7,i=>line(`M${87+i*6} 71l-2 11`,'#798783',2))+
  line('M39 80L19 97M178 60l4 -4',ink,2)+scuff(141,78)+scuff(57,76));

art.tool_bntg_salvage_kit = tilt(-9,
  p('M87 58V35Q88 27 98 27H157Q169 27 169 36V58H157V40H99V58Z','gun')+
  p('M39 61L64 45H208L221 57V131L200 148H45Z','wood')+
  box(38,58,162,90,8,'ochre')+box(36,58,167,32,6,'ochre')+
  line('M40 87H200L220 73',ink,5)+line('M43 61H197L210 49',hi,2,.75)+
  repeat(2,i=>at(57+i*107,67,0,box(0,0,19,70,3,'tire')+
    box(-2,10,23,21,3,'steel')+box(3,14,13,9,1,'gun')+rivet(10,57)))+
  box(82,99,75,25,2,'tire')+label(119,116,'B.N.T.G.',13,hi)+
  repeat(6,i=>line(`M${87+i*11} 137l5 -7`,ink,5,.65))+scuff(117,74)+scuff(78,138));

art.tool_clippers_camcorder = tilt(-12,
  p('M62 56V29H160L179 55H164L154 43H78V56Z','iron')+
  box(28,39,63,25,8,'gun')+box(24,36,21,31,6,'tire')+
  box(36,56,153,86,13,'gun')+box(42,49,137,84,10,'iron')+
  box(52,65,91,57,4,'tire')+box(56,69,82,49,3,'iron')+
  box(68,78,53,15,4,'gun')+oval(81,85,6,6,'steel')+oval(109,85,6,6,'steel')+
  label(94,109,'HI  8',12,hi)+oval(57,58,4,4,'#ff664a')+
  box(142,63,63,67,11,'iron')+repeat(9,i=>line(`M${152+i*5} 68v57`,ink,2.8))+
  oval(207,97,27,40,'gun')+oval(208,97,22,35,'tire')+oval(210,97,17,29,'lens')+
  oval(213,99,10,19,'#152737')+oval(206,84,6,9,'#a9eee7','none',0,.85)+
  line('M48 110Q89 167 164 128',ink,14)+line('M48 108Q91 161 164 126','#697273',8)+
  stitch('M48 108Q91 161 164 126')+rivet(47,110)+rivet(163,126));

art.item_chalk_bundle = tilt(33,
  repeat(5,i=>at(88+i*19,27+(i%3)*6,i-2,
    box(-10,0,21,119,6,'cream','#776c55',1.3)+oval(0,2,10,5,'#fff9dc','#a69875',1)+
    line('M-5 11V96',hi,2,.8)+scuff(-4,19+i*2,2)))+
  p('M76 75Q125 84 181 75L180 111Q128 120 76 110Z','paper')+
  repeat(5,i=>line(`M77 ${80+i*6}Q125 ${90+i*4} 180 ${82+i*5}`,'#654c30',2))+
  p('M126 94Q87 76 96 99Q102 108 127 95Q150 112 156 96Q158 82 126 94Z','none','#946937',5)+
  line('M116 141l5 -7 6 3 7 -10M149 42l8 6 7 -6','#b79c72',1.5)+
  line('M126 94q-9 26 5 37M127 94q15 18 30 20','#72552f',4));

art.item_trail_string_spool = tilt(-17,
  line('M132 127C220 87 233 162 169 155S50 116 33 62','#c96a32',5)+
  line('M132 125C220 85 233 160 169 153S50 114 33 60','#ffcb65',1.5)+
  oval(125,132,64,19,'wood')+oval(125,126,64,19,'tan')+
  box(72,46,106,82,12,'red')+
  repeat(23,i=>line(`M73 ${43+i*3.7}Q119 ${65+i*3.8} 177 ${42+i*3.8}`,
    ['#af4220','#ffaf53','#ec6b32'][i%3],2.7))+
  repeat(5,i=>line(`M76 ${61+i*9}Q120 ${97+i*9} 173 ${99+i*6}`,'#ffb455',1.7,.85))+
  oval(125,48,64,21,'wood')+oval(125,41,64,20,'tan')+
  oval(125,40,49,14,'none','#704f35',1)+oval(125,40,22,9,'wood')+
  oval(125,41,14,6,ink)+line('M69 37Q94 14 168 30',hi,2,.7));

function cell(x,y,a) {
  return at(x,y,a,box(-9,-7,18,11,4,'steel')+box(-21,1,42,116,7,'gun')+
    box(-20,2,40,32,4,'copper','none')+oval(0,3,19,5,'copper')+
    oval(0,0,9,4,'steel')+line('M0 14v12M-6 20H6',hi,3)+
    line('M-19 36H19M-19 103H19',warm,3)+line('M-6 92H6',hi,3)+
    p('M2 42L-12 69H-2L-7 83L13 56H3L9 42Z','gold','none')+
    line('M-15 10V100',hi,2,.4)+scuff(6,93,2));
}
art.item_battery_pack = tilt(13,cell(77,46,-9)+cell(172,31,6)+cell(127,38,0));

art.item_scrap_metal = tilt(-9,
  p('M33 84L67 63L67 37H150L158 55L195 45L210 119L71 139Z','iron')+
  p('M47 124L57 39L71 35L74 77L159 59L173 71L155 126Z','wood')+
  p('M41 95L175 65L192 84L183 104L55 137Z','steel')+
  repeat(7,i=>oval(62+i*18,111-i*4,6,8,'gun'))+
  at(153,106,11,repeat(12,i=>group(`rotate(${i*30})`,box(-7,-55,14,22,2,'iron')))+
    oval(0,0,46,46,'gun')+oval(0,-4,46,46,'steel')+oval(0,-4,37,37,'iron')+
    repeat(6,i=>group(`rotate(${i*60} 0 -4)`,oval(0,-31,5,6,ink)))+
    oval(0,-4,19,19,'steel')+oval(0,-4,12,12,'tire'))+
  at(35,64,-15,box(0,-12,103,24,3,'iron')+oval(0,0,8,12,'copper')+
    oval(0,0,5,8,ink)+line('M7 -10H101',hi,2,.8)+scuff(65,3))+
  scuff(85,83,5));

art.item_gunpowder_pouch = tilt(-8,
  p('M92 20L108 27L116 19L134 30L151 19L162 21L148 58C168 72 202 113 180 147Q119 169 70 144C53 113 78 75 105 57Z','tan')+
  p('M101 61L84 107L114 62L104 98L122 61L139 86L136 62L165 101L146 57Z','#483826','none',0,.75)+
  line('M108 32L116 54M146 36L134 51M80 133L94 116M154 119L171 137','#684829',4)+
  stitch('M72 135Q118 155 182 137M78 103Q82 86 96 73')+
  repeat(4,i=>line(`M100 ${48+4*i}Q125 ${55+3*i} 151 ${49+3*i}`,i%2?'#221d18':'#544638',4))+
  line('M144 58Q195 55 176 73Q166 81 148 57Q181 75 191 109','#352f22',4)+
  p('M125 80L150 105L125 130L100 105Z','#c85832',hi,2)+
  p('M123 90Q134 96 131 105L135 101Q141 118 125 119Q109 117 115 103L119 107Q124 101 123 90Z',ink,'none')+
  repeat(21,i=>oval(174+21*Math.sin(i*15),145+9*Math.cos(i*6.7),2,2,'iron',ink,.6)));

function round(x,y,a,type) {
  const shell = type === 'shell', live = type === 'live';
  const w = shell ? 23 : 19, h = shell ? 119 : 74;
  const jacket = shell ? 'red' : 'brass';
  return at(x,y,a,
    (live ? p('M-16 3V-8Q-15 -35 0 -36T16 -8V3Z','copper') : '')+
    box(-w,0,2*w,h,5,jacket)+
    (live ? line('M-17 0H17',ink,2) : oval(0,0,w,7,shell?'red':'brass')+
      oval(0,0,w-3,5,shell?'#8b2a23':ink,'#572c17',1))+
    (shell ? repeat(11,i=>line(`M${-20+i*4} 8V86`,i%2?hi:ink,1,.23))+
      box(-w,h-33,w*2,32,2,'brass')+label(0,52,'12',21,hi)+
      line('M-18 59H18M-18 65H18',hi,2,.8) : '')+
    line(`M${-w+6} 9V${h-13}`,hi,1.6,.65)+
    box(-w+1,h-9,2*w-2,7,1,'wood')+box(-w-1,h-5,2*w+2,7,2,'brass')+
    scuff(-7,h-17,3));
}
art.item_spent_casings = round(97,27,43,'spent')+round(150,29,-43,'spent')+
  round(120,88,21,'spent')+round(207,112,66,'spent');
art.ammo_9mm_crude = tilt(18,round(73,73,-6,'live')+round(174,62,-4,'live')+round(125,81,3,'live'));
art.ammo_shell_crude = tilt(-16,round(99,24,7,'shell')+round(151,42,-5,'shell'));

art.weapon_service_pistol = tilt(-11,
  p('M65 65L105 74H139V108Q132 117 109 115L83 108Z','none',ink,8)+
  line('M100 108Q137 120 137 101V83M118 88Q111 98 121 103','#909d95',3)+
  p('M50 63H204V86H139L104 91L80 155L33 146L59 92L56 82L38 78Z','iron')+
  p('M45 43L74 37H214L224 44V73H42L35 58Z','iron')+
  p('M48 41L52 32H66L70 39M198 38V30H210V38','gun')+
  line('M46 45H215M44 69H220',hi,1.6,.72)+
  box(197,47,25,16,2,'gun')+box(112,45,53,16,2,'tire')+box(115,46,45,10,1,'steel')+
  repeat(8,i=>line(`M${55+i*4} 49l-6 15`,ink,2.5))+
  p('M63 89L98 95L77 149L39 142Z','tire')+p('M66 95L92 99L74 143L46 138Z','check')+
  rivet(74,102)+rivet(61,134)+rivet(90,78)+
  p('M34 143L82 151V160L27 152Z','gun')+scuff(169,62,4)+scuff(73,84));
art.weapon_pipe_shotgun = tilt(-24,
  p('M17 92L39 95L87 72L101 76L95 100L60 105L25 129L15 127Z','wood')+
  line('M23 107L82 84M26 115L56 100','#efbf82',2,.55)+
  line('M17 93L20 127',ink,9)+
  box(117,76,104,19,5,'iron')+box(82,54,159,21,4,'iron')+
  line('M87 57H239',hi,2,.65)+oval(241,65,5,10,'gun')+oval(242,65,3,7,ink)+
  p('M87 93Q109 131 123 90M104 90Q98 96 108 101','none',ink,6)+
  box(76,61,59,35,5,'gun')+rivet(84,81)+rivet(117,77)+
  box(139,75,63,24,5,'wood')+repeat(8,i=>line(`M${145+i*7} 78v17`,'#432c21',2))+
  repeat(3,i=>at(87+i*7,59,-6,box(0,0,7,39,1,'tan',ink,.7)))+
  repeat(2,i=>box(128+i*86,53,10,42,2,'steel'))+scuff(159,69,6));

function buckle(x,y) {
  return at(x,y,0,box(-9,-8,18,17,3,'tire')+box(-6,-5,12,10,2,'steel')+
    box(-4,-3,8,6,1,'tire')+line('M-4 -2H4',hi,1.5));
}
const web = (x,y,w,h) => box(x,y,w,h,1,'tire',ink,1)+
  repeat(Math.floor(h/4),i=>line(`M${x+1} ${y+2+4*i}h${w-2}`,'#abb4a7',.9,.45));
function pocket(x,y,w,h,fill) {
  return at(x,y,0,
    box(2,4,w,h,5,'tire')+box(0,0,w,h,6,fill)+
    p(`M0 5H${w}V${h*.35}L${w/2} ${h*.48}L0 ${h*.35}Z`,fill)+
    stitch(`M3 ${h*.35-2}L${w/2} ${h*.48-3}L${w-3} ${h*.35-2}M4 ${h-5}H${w-4}`)+
    line(`M3 ${h-12}l6 5M${w-3} ${h-18}l-6 8`,ink,1.5,.55)+
    box(w/2-4,h*.31,8,13,1,'tire')+rivet(w/2,h*.46,2));
}
art.armor_scrap_padded_vest = tilt(6,
  p('M71 28L102 14L111 35H145L154 14L186 28Q170 75 206 88L197 157Q127 173 59 157L50 88Q86 75 71 28Z','tire')+
  p('M73 18L103 13Q112 64 153 13L182 18Q171 81 199 87L190 149L132 161L123 159L65 149L57 87Q85 71 73 18Z','cloth')+
  repeat(2,i=>group(i?'translate(256 0) scale(-1 1)':'',
    web(81,18,16,55)+buckle(89,44)+
    p('M63 85L84 60L122 65V109L68 102Z','iron')+
    line('M68 86L86 65L118 69M71 94L117 101',hi,1,.8)+
    rivet(77,87)+rivet(114,73)+pocket(64,105,26,42,'tan')+pocket(94,108,26,44,'cloth')+
    scuff(91,86)))+web(124,41,8,116)+line('M128 50V148','#999e87',2));

const loop = line('M105 34Q108 5 127 9Q152 8 152 32',ink,12)+
  line('M105 32Q108 5 127 9Q152 8 152 32','#81836a',5);
art.Patrol = tilt(-6,
  loop+repeat(2,i=>at(61+i*117,27,0,box(-3,0,15,130,6,'gun')+
    line('M0 70Q-36 117 3 144',ink,9)+line('M0 70Q-36 117 3 144','#636b52',4)))+
  box(62,24,137,140,24,'tire')+box(55,31,134,127,19,'cloth')+
  pocket(32,75,34,70,'cloth')+pocket(184,71,34,76,'cloth')+
  repeat(3,i=>at(70,73+12*i,0,box(0,0,111,8,1,'tire',ink,1)+
    repeat(6,j=>box(2+j*18,0,15,6,1,'cloth','none'))))+
  p('M56 32Q97 17 172 24Q192 26 193 44L186 67L127 79L63 65Z','cloth')+
  stitch('M61 35Q115 19 182 31M65 60L127 74L183 62')+
  line('M71 35L90 32M157 64L181 55M70 48L80 56',hi,2,.46)+
  box(107,38,37,18,2,'tire')+p('M113 51L120 42L126 49L131 44L138 51Z',warm,'none')+
  repeat(2,i=>web(76+i*85,27,13,67)+buckle(82+i*85,68))+
  pocket(67,109,53,49,'cloth')+pocket(126,109,54,49,'cloth')+
  box(49,131,9,32,2,'tire')+box(194,128,9,37,2,'tire'));

art.Worker = tilt(7,
  loop+line('M90 43C22 56 51 165 85 151M157 29C212 37 225 132 170 151',ink,16)+
  line('M90 43C22 56 51 165 85 151M157 29C212 37 225 132 170 151','#716044',9)+
  p('M69 153Q55 130 68 60C78 4 179 4 191 58L201 133Q199 160 173 164L104 166Z','wood')+
  p('M64 72Q67 19 120 23T180 72L188 140Q178 165 119 165T56 141Z','teal')+
  line('M67 117Q60 31 119 32Q177 31 175 110',ink,6)+
  stitch('M67 117Q60 31 119 32Q177 31 175 110')+
  line('M75 91C74 24 164 23 167 90',hi,1,.45)+
  at(169,65,-13,box(-3,0,7,23,2,'brass')+box(-1,9,3,10,1,ink))+
  p('M56 134Q112 145 187 134L186 152Q149 178 65 158Z','wood')+
  stitch('M61 139Q115 150 182 139')+
  box(69,91,107,58,13,'tire')+box(68,87,106,57,12,'teal')+
  line('M74 103H168',ink,5)+stitch('M74 103H168M77 135Q125 140 164 135')+
  box(87,102,7,17,2,'brass')+box(114,115,31,14,1,'tan')+
  p('M119 49L132 62L119 75L106 62Z','wood')+line('M116 58v8M122 58v8',ink,2));

art.Scout = tilt(-10,
  line('M94 39Q30 72 58 141Q68 162 92 146M150 40Q221 74 187 144L161 148',ink,12)+
  line('M94 39Q30 72 58 141Q68 162 92 146M150 40Q221 74 187 144L161 148','#a39265',7)+
  p('M88 50L91 24L110 31L127 19L143 29L163 23L159 56Q192 103 182 143Q140 173 71 145Q58 100 88 50Z','tan')+
  p('M93 33L104 58L80 104L110 71L122 109L127 63L148 81L157 125L167 83L152 58L149 35L136 52L121 27L111 52Z','#55452e','none',0,.65)+
  line('M90 49Q129 65 161 47M87 54Q126 71 164 51','#473722',4)+
  line('M135 58Q190 36 173 66L141 59L159 98M138 59Q111 43 114 66Q117 77 138 59L134 94','#d4be8d',3)+
  oval(139,59,7,7,'wood')+pocket(86,91,75,54,'tan')+
  stitch('M75 137Q83 152 128 152T179 137')+scuff(101,107));

function svg(content) {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="256" height="180"
    stroke-linejoin="round" stroke-linecap="round"><defs>${defs}</defs>${content}</svg>`;
}

function render(key) {
  const image = art[key];
  const bounds = new Resvg(svg(image)).getBBox();
  const scale = Math.min(228/bounds.width, 152/bounds.height) * (key === 'Scout' ? .85 : 1);
  const fit = `translate(128 89) scale(${scale}) translate(${-bounds.x-bounds.width/2} ${-bounds.y-bounds.height/2})`;
  const body = group(fit,image);
  // Full silhouettes, not per-component outlines. Preserve transparent cutouts.
  const mask = `<defs><mask id="shape" mask-type="alpha">${body}</mask></defs>`;
  const rim = (dx,dy,c,opacity) => group(`translate(${dx} ${dy})`,
    `<rect width="256" height="180" fill="${c}" opacity="${opacity}" mask="url(#shape)"/>`);
  const scene = mask + rim(1.5,3.5,'#05080b',.72) + rim(-.8,-1,'#e3eadd',.84) +
    rim(.8,-.6,'#becfc1',.45) + body;
  const picture = new Resvg(svg(scene)).render();
  const pixels = picture.pixels;
  let visible = 0;
  for (let offset=3; offset<pixels.length; offset+=4) {
    if (!pixels[offset]) continue;
    visible++;
    const x = (offset>>2)%256, y = offset>>10;
    if (x < 2 || x >= 254 || y < 2 || y >= 178) throw Error(key+' touches image border');
  }
  if (picture.width !== 256 || picture.height !== 180 || visible < 1200) throw Error('Invalid icon '+key);
  return picture.asPng();
}

if (keys.length !== Object.keys(art).length || !keys.every(k=>Object.hasOwn(art,k))) {
  throw Error('Artwork does not match the item registry and loadouts');
}
const rendered = keys.map(k=>[k,render(k)]);
fs.mkdirSync(output,{recursive:true});
for (const [k,png] of rendered) fs.writeFileSync(path.join(output,k+'.png'),png);
console.log('Rendered '+rendered.length+' transparent 256x180 pack icons in '+output);
