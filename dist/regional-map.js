'use strict';

const RegionalMap = (() => {
  const keyName = 'acg-atlas-baidu-browser-ak';
  const positionKey = ([lat, lon]) => lat + ',' + lon;
  const valid = ([lat, lon]) => Number.isFinite(lat) && Number.isFinite(lon);
  const element = id => document.getElementById(id);

  function amapLink(lat, lon, name) {
    const link = document.createElement('a');
    const url = new URL('https://uri.amap.com/marker');
    url.search = new URLSearchParams({position:lon + ',' + lat, name, coordinate:'wgs84', callnative:'0'});
    link.href = url.href;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.className = 'regional-map-link';
    link.textContent = '在高德地图查看';
    return link;
  }

  function storedKey() {
    try { return localStorage.getItem(keyName) || ''; } catch { return ''; }
  }

  async function publicKey() {
    try {
      const response = await fetch('./data/regional-map-config.json', {cache:'no-store'});
      if (response.ok) return (await response.json()).baiduBrowserAk || '';
    } catch {}
    return '';
  }

  function loadBaidu(ak) {
    return new Promise((resolve, reject) => {
      const script = document.createElement('script');
      const callback = 'acgAtlasBaiduReady';
      const finish = (error, result) => {
        clearTimeout(timer);
        if (error) {
          script.remove();
          // The vendor URL may still finish after a network timeout.
          window[callback] = () => {};
          reject(error);
        } else {
          delete window[callback];
          resolve(result);
        }
      };
      const timer = setTimeout(() => finish(new Error('百度地图连接超时')), 9000);
      window[callback] = () => {
        if (window.BMap?.Map && window.BMap?.Convertor) finish(null, window.BMap);
        else finish(new Error('百度地图 API 未完成初始化'));
      };
      script.onerror = () => finish(new Error('百度地图脚本加载失败'));
      script.src = 'https://api.map.baidu.com/api?v=4.0&ak=' + encodeURIComponent(ak) + '&callback=' + callback;
      document.head.append(script);
    });
  }

  function translateBatch(converter, positions, api) {
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error('百度坐标转换超时')), 7500);
      const finish = (error, result) => {
        clearTimeout(timer);
        if (error) reject(error);
        else resolve(result);
      };
      try {
        converter.translate(positions.map(([lat, lon]) => new api.Point(lon, lat)), 1, 5, result => {
          if (result?.status !== 0 || result.points?.length !== positions.length ||
              result.points.some(p => !Number.isFinite(p.lng) || !Number.isFinite(p.lat))) {
            finish(new Error('百度未返回完整的 BD-09 坐标'));
          } else finish(null, result.points);
        });
      } catch (error) {
        finish(error);
      }
    });
  }

  async function convertPositions(api, positions) {
    const unique = [...new Map(positions.filter(valid).map(p => [positionKey(p),p])).values()];
    const converter = new api.Convertor();
    const result = new Map();
    const batches = [];
    for (let i = 0; i < unique.length; i += 10) batches.push(unique.slice(i, i + 10));
    // Cap simultaneous requests and honor the ten-point batch limit.
    for (let i = 0; i < batches.length; i += 3) {
      await Promise.all(batches.slice(i, i + 3).map(async batch => {
        const points = await translateBatch(converter, batch, api);
        batch.forEach((p, j) => result.set(positionKey(p), points[j]));
      }));
    }
    return result;
  }

  function pointPreview(center, zoom) {
    const map = L.map('map', {center, zoom});
    const container = element('map');
    container.classList.add('regional-point-preview');
    const notice = document.createElement('p');
    notice.className = 'regional-preview-notice';
    notice.textContent = '百度底图暂未加载 · 当前仅显示资料点位';
    container.append(notice);
    L.control.scale({imperial:false}).addTo(map);
    const markers = L.layerGroup().addTo(map);
    return {
      allowUncertain:true,
      setView:(position, level) => map.setView(position, level),
      fitBounds:(positions, options) => map.fitBounds(positions, options),
      onZoom:handler => map.on('zoomend', handler),
      clearPins:() => markers.clearLayers(),
      addPin(position, {html, title, popup, tooltip, onClick, uncertain, zIndex}) {
        const marker = L.marker(position, {
          icon:L.divIcon({className:'pin-container', html, iconSize:[34,42], iconAnchor:[17,40]}),
          title, zIndexOffset:zIndex || 0
        }).addTo(markers).bindPopup(popup, {maxHeight:360});
        if (tooltip) marker.bindTooltip(tooltip, {
          permanent:!uncertain && map.getZoom() >= 13,
          direction:'top', offset:[0,-36], className:'venue-label'
        });
        if (onClick) marker.on('click', onClick);
      }
    };
  }

  function baidu(api, positions, center, zoom) {
    const container = element('map');
    const map = new api.Map(container, {enableMapClick:false, enableRotate:false, enableTilt:false});
    const getPoint = wgs => positions.get(positionKey(wgs));
    map.centerAndZoom(getPoint(center), zoom);
    map.enableScrollWheelZoom();
    map.addControl(new api.ScaleControl());
    if (api.ZoomControl) map.addControl(new api.ZoomControl());
    else if (api.NavigationControl) map.addControl(new api.NavigationControl());
    const pins = [];
    const showLabels = () => container.classList.toggle('regional-show-labels', map.getZoom() >= 13);
    map.addEventListener('zoomend', showLabels);
    showLabels();

    function makePin(point, {html, title, tooltip, popup, onClick, zIndex}) {
      return new api.CustomOverlay(() => {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'regional-baidu-pin pin-container';
        button.title = title || '';
        button.setAttribute('aria-label', title || '查看场馆档案');
        button.innerHTML = html;
        if (tooltip) {
          const label = document.createElement('span');
          label.className = 'regional-baidu-label';
          label.setAttribute('aria-hidden', 'true');
          label.textContent = tooltip;
          button.append(label);
        }
        button.addEventListener('click', event => {
          event.stopPropagation();
          popup.classList.add('regional-baidu-popup');
          map.openInfoWindow(new api.InfoWindow(popup, {width:280, offset:new api.Size(0,-30)}), point);
          if (onClick) onClick();
        });
        button.addEventListener('pointerdown', event => event.stopPropagation());
        return button;
      }, {point, anchors:[0.5,1], fixBottom:true, zIndex:zIndex || 1});
    }

    return {
      allowUncertain:false,
      setView(position, level) {
        const point = getPoint(position);
        if (point) map.centerAndZoom(point, level);
      },
      fitBounds(bounds, {padding = [0,0], maxZoom = 18} = {}) {
        const points = bounds.map(getPoint).filter(Boolean);
        if (!points.length) return;
        if (points.length === 1) { map.centerAndZoom(points[0], maxZoom); return; }
        const [x,y] = padding;
        const view = map.getViewport(points, {margins:[y,x,y,x]});
        map.centerAndZoom(view.center, Math.min(view.zoom, maxZoom));
      },
      onZoom:() => {},
      clearPins() {
        for (const pin of pins.splice(0)) {
          map.removeOverlay(pin);
          pin.dispose?.();
        }
      },
      addPin(position, details) {
        const point = getPoint(position);
        if (!point) return;
        const pin = makePin(point, details);
        map.addOverlay(pin);
        pins.push(pin);
      }
    };
  }

  async function create({center, zoom, positions}) {
    const status = element('regional-basemap-status');
    const form = element('regional-basemap-form');
    const field = element('regional-baidu-ak');
    const saved = storedKey();
    field.value = saved;
    form.addEventListener('submit', event => {
      event.preventDefault();
      try {
        localStorage.setItem(keyName, field.value.trim());
        location.reload();
      } catch {
        status.textContent = '浏览器未允许保存地图配置。';
      }
    });
    element('regional-clear-ak').addEventListener('click', () => {
      try { localStorage.removeItem(keyName); location.reload(); } catch {}
    });

    const ak = saved || await publicKey();
    if (ak) {
      status.textContent = '正在连接百度地图并转换场馆坐标…';
      try {
        const api = await loadBaidu(ak);
        const translated = await convertPositions(api, [center, ...positions]);
        const map = baidu(api, translated, center, zoom);
        status.textContent = '底图：百度地图 · 场馆由 WGS84 经官方接口转换为 BD-09。';
        return map;
      } catch {
        element('map').replaceChildren();
        status.textContent = '百度地图或坐标转换暂不可用。请检查浏览器端 AK、域名白名单和网络。当前仅显示资料点位。';
      }
    } else {
      status.textContent = '百度底图待配置浏览器端 AK。当前仅显示资料点位。';
    }
    return pointPreview(center, zoom);
  }

  return {create, convertPositions, amapLink};
})();

if (typeof module !== 'undefined') module.exports = RegionalMap;
