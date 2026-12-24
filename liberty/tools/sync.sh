R=/home/claude/render-pau/liberty/film; cd /home/claude/film
cp engine.js kit.js lady.js look.js people.js sets2.js conv.js map.js atl.json script.js text2.js film.js film.html lib.mjs part.mjs plan.mjs timing.json $R/; cp sculpt/*.bin sculpt/*.py $R/sculpt/; [ -f mix.m4a ] && cp mix.m4a $R/
echo '{"name":"liberty-film","private":true,"type":"module","dependencies":{"three":"0.188.0","playwright-core":"^1.50.0"}}' > $R/package.json
