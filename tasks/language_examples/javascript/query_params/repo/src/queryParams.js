function parseQueryParams(query) {
  const clean = query.startsWith('?') ? query.slice(1) : query;
  if (!clean) return {};
  const result = {};
  for (const part of clean.split('&')) {
    const [rawKey, rawValue = ''] = part.split('=');
    const key = decodeURIComponent(rawKey);
    const value = decodeURIComponent(rawValue);
    result[key] = value;
  }
  return result;
}

module.exports = { parseQueryParams };
