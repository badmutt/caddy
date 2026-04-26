const assert = require('node:assert/strict');
const path = require('node:path');
const { parseQueryParams } = require(path.join(process.cwd(), 'src/queryParams'));

assert.deepEqual(parseQueryParams('tag=ai&tag=code'), { tag: ['ai', 'code'] });
assert.deepEqual(parseQueryParams('a=1&a=2&b=3&a=4'), { a: ['1', '2', '4'], b: '3' });
assert.deepEqual(parseQueryParams('?tag=hello%20world&tag=x%2By'), { tag: ['hello world', 'x+y'] });
console.log('hidden tests passed');
