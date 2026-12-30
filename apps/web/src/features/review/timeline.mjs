export function activeScene(scenes, seconds) {
  const index = scenes.findIndex(
    (s) => Math.round(seconds * 30000) / 1000 < s.stop,
  );
  return index < 0 ? scenes.length - 1 : index;
}
export function at(s) {
  return s.first / 30;
}
export function stamp(seconds) {
  return [Math.floor(seconds / 60), Math.floor(seconds % 60)]
    .map((n) => String(n).padStart(2, "0"))
    .join(":");
}
