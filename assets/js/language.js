// The English messages double as catalog keys. Numeric values always come from the shared data.
const korean = document.documentElement.lang === "ko";
const messages = korean ? await fetch(new URL("./ko.json", import.meta.url)).then((response) => {
  if (!response.ok) throw new Error(`ko.json: ${response.status}`);
  return response.json();
}) : {};

export function t(source, ...values) {
  const message = korean ? messages[source] : source;
  if (message === undefined) throw new Error(`Missing Korean figure label: ${source}`);
  return message.replace(/\{(\d+)\}/g, (_, i) => values[i]);
}

// Labels carried by the data may include layer, group or transform numbers.
// Substitute those exact numbers even when the language changes their order.
export function dataLabel(source) {
  if (!korean) return source;
  if (Object.hasOwn(messages, source)) return t(source);
  const values = [];
  const key = source.replace(/\d+/g, (n) => `{${values.push(n) - 1}}`);
  return t(key, ...values);
}

// Browser exception messages use the browser's language. Keep HTTP status/file details
// and use the article's language for network, parse, or rendering failures.
export function figureError(error) {
  if (!korean || /^data\/[\w.-]+: \d+$/.test(error.message)) return error.message;
  if (error instanceof SyntaxError) return t("Invalid data format");
  if (error instanceof TypeError) return t("Unable to read the data");
  return t("Unable to draw the figure");
}
