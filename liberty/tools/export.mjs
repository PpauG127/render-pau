import {F} from './script.js';import fs from 'fs';fs.writeFileSync('lines.json',JSON.stringify(F.map(l=>l.sec?{sec:l.sec}:{t:l.t,voice:l.voice,who:l.who,gap:l.gap,sp:l.sp,vol:l.vol})))
