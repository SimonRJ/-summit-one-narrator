// The browser merges overlapping played ranges. Seeking alone never earns viewing credit.
export function covered(media, threshold=.8) {
  if (!Number.isFinite(media.duration) || media.duration<=0) return false;
  const ranges=media.played;
  let seconds=0;
  for(let i=0;i<ranges.length;i++) seconds+=ranges.end(i)-ranges.start(i);
  return seconds>=threshold*media.duration;
}
