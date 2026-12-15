const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { projectNationalCity } = require('../dist/national-basemap.js');

const dist = join(__dirname, '..', 'dist');
const metadata = JSON.parse(readFileSync(join(dist, 'data', 'national-basemap.json'), 'utf8'));
const image = readFileSync(join(dist, metadata.image));
assert.equal(createHash('sha256').update(image).digest('hex'), metadata.sha256);
assert.equal(metadata.review_number, 'GS(2023)2767号');
assert.equal(metadata.width, 1680);
assert.equal(metadata.height, 1192);

const { control_points, validation_points } = metadata.calibration;
function residual([,lon,lat,x,y]) {
  const [px,py] = projectNationalCity(lon, lat, metadata.projection);
  return Math.hypot(px-x, py-y);
}
const rmse = Math.sqrt(control_points.reduce((n, point) => n + residual(point) ** 2, 0) / control_points.length);
const worstValidation = Math.max(...validation_points.map(residual));
assert.ok(Math.abs(rmse - metadata.calibration.control_rmse_px) < 0.01);
assert.ok(Math.abs(worstValidation - metadata.calibration.validation_max_error_px) < 0.01);
assert.ok(worstValidation < 24);
console.log(`PASS: unmodified approved raster and conic calibration (RMSE ${rmse.toFixed(2)} px, independent max ${worstValidation.toFixed(2)} px)`);
