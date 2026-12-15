# Current-space source audit

Page-check date: 2026-12-03 (user timezone Asia/Shanghai). This is a current source inventory, not a historical annual shop series and not an exhaustive national shop census.

## Sources

1. Fanfan Animation / March Monster official store directory: https://www.fanfannet.com/index.php/portal/offline_stores/index/id/11.html
   HTTP 200; fetched as UTF-8; source body SHA256 `7f6cbd99003c539806086f248016c6e8f8d2eea7a9a8d7924b5d968100982053`. Parsed 47 store/address listing entries, including five CAFE entries and one vending-machine entry. Excluded the vending machine from physical shops. Merged two CAFE entries explicitly marked as inside an existing same-address store, retaining one physical-space record. Other directory listings have status `listed_unverified`; a directory presence alone does not prove present operation.
2. animate official Shanghai flagship page: https://www.animate.co.jp/zh-sc/shop/shanghai/
   HTTP 200; source body SHA256 `1f5c1d7a155c6e007e0170c875b8f05d4a86d27e763c92f92643d42d8c961b78`. Parsed the flagship address and three nearby-store cards (Shanghai Wujiaochang, Hangzhou, Taipei). Each card includes address and opening hours. The source_url column preserves each official detail-page link. These four records have status `official_listed`, not independently verified-open status.

## Output and quality rules

- Output: 48 records in 33 cities; status counts: {"listed_unverified": 44, "official_listed": 4}.
- `verified_date` means the official page was checked on that date. It does not claim on-site verification.
- Phone numbers were intentionally not retained.
- Names and addresses preserve source wording, including apparent source typos; city is derived from the source store name/address and normalized with a city suffix.
- No coordinates were fabricated. Coordinates are absent from this source table and require a separate documented geocoding step.
- No opening/closure year was inferred. No counts for 2016-2025 were derived from these current listings.
- Missing cities are not zero-shop cities. Official chain coverage excludes uncollected chains and independent shops.
- The Xi'an Xiaozhai Yintai CAFE may share a physical entity with the goods store at the same complex/floor. It is explicitly noted for identity review before a strict distinct-space count.
- The two explicitly co-located CAFE listings are merged into category `goods_store_and_cafe`; other CAFE entries remain `theme_cafe`.

## Excluded / merged entries

Excluded vending entries:
- 杭州工联三月兽周边贩售机

Merged inside-store CAFE entries:
- 三月兽CAFE重庆店（三月兽重庆方圆LIVE店内）
- 三月兽CAFE深圳店（三月兽深圳新白马次元9号店内）
