'use strict';

function projectNationalCity(lon, lat, calibration) {
  const radians = Math.PI / 180;
  const angle = (lon - calibration.central_meridian) * radians * calibration.n;
  const rho = Math.tan(Math.PI / 4 + lat * radians / 2) ** -calibration.n;
  const east = rho * Math.sin(angle);
  const north = rho * Math.cos(angle);
  const apply = ([offset, x, y]) => offset + x * east + y * north;
  return [apply(calibration.x_coefficients), apply(calibration.y_coefficients)];
}

if (typeof module !== 'undefined') module.exports = { projectNationalCity };
