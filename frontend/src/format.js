export const formatNumber = (value) => value.toLocaleString();

export const formatTime = (iso) =>
  new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });

export const plural = (count, word) => `${formatNumber(count)} ${word}${count === 1 ? '' : 's'}`;

// Tool results are often JSON, which reads better indented.
export function prettyResult(text) {
  try {
    return JSON.stringify(JSON.parse(text), null, 2);
  } catch {
    return text;
  }
}
