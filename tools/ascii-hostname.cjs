const os = require('os');
const { syncBuiltinESMExports } = require('module');
if (/[^\x00-\x7F]/.test(os.hostname())) { os.hostname = () => 'teacher-pc'; syncBuiltinESMExports(); }
