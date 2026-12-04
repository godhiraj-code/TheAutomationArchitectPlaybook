// Shared helper: read a number from the query string, or pick a random one.
// Random delays are what make the naive tests fail only some of the time.
window.labDelay = function (name, min, max) {
  const value = new URLSearchParams(location.search).get(name);
  if (value !== null && value !== "" && !isNaN(Number(value))) return Number(value);
  return Math.floor(min + Math.random() * (max - min));
};
