const assert = require('node:assert/strict');
const { parseQueryParams } = require('../src/queryParams');

assert.deepEqual(parseQueryParams('a=1&b=2'), { a: '1', b: '2' });
assert.deepEqual(parseQueryParams('?q=hello%20world'), { q: 'hello world' });
assert.deepEqual(parseQueryParams(''), {});
console.log('public tests passed');
