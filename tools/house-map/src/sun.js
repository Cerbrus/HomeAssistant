const RAD = Math.PI / 180;
const DAY_MS = 86400000;
const EPOCH = Date.UTC(2000, 0, 1, 12);

export function sunAt(moment, latitude, longitude) {
  const days = (moment - EPOCH) / DAY_MS;
  const anomaly = (357.529 + 0.98560028 * days) * RAD;
  const along = (280.459 + 0.98564736 * days + 1.915 * Math.sin(anomaly) + 0.02 * Math.sin(2 * anomaly)) * RAD;
  const tilt = (23.439 - 0.00000036 * days) * RAD;
  const height = Math.asin(Math.sin(tilt) * Math.sin(along));
  const ascension = Math.atan2(Math.cos(tilt) * Math.sin(along), Math.cos(along));
  const hour = (280.46061837 + 360.98564736629 * days + longitude) * RAD - ascension;
  const [north, up] = [Math.sin(latitude * RAD), Math.cos(latitude * RAD)];
  const elevation = Math.asin(north * Math.sin(height) + up * Math.cos(height) * Math.cos(hour));
  const azimuth = Math.atan2(-Math.sin(hour) * Math.cos(height), up * Math.sin(height) - north * Math.cos(height) * Math.cos(hour));
  return { elevation: elevation / RAD, azimuth: (azimuth / RAD + 360) % 360 };
}

export function towardsSun({ azimuth, elevation }, front) {
  const turn = (azimuth - front) * RAD;
  const flat = Math.cos(elevation * RAD);
  return [-Math.sin(turn) * flat, Math.cos(turn) * flat, Math.sin(elevation * RAD)];
}
