// Prices in India, before GST. Each has three levels: basic, good and luxury. They are middle points of the price
// ranges published by the pages listed in SOURCES, checked on the date below. City and material change them.
// They are a starting point: a quote from someone who has seen the site always wins.
import { RATES } from "./plan.js";
export const CHECKED = "29 December 2026", GST = 18;
export const LEVELS = { basic: "Basic", good: "Good", lux: "Luxury" };
const PRICE = { floor: [95, 140, 220], marble: [160, 250, 600], wood: [170, 260, 570], soft: [55, 100, 180], wet: [105, 145, 230], paint: [20, 26, 45], ceil: [90, 115, 160], skirt: [40, 65, 120], door: [10000, 14500, 25000], window: [500, 800, 1300], robe: [1150, 1500, 2100], counter: [8000, 12000, 20000], base: [4800, 7200, 12000], bath: [30000, 55000, 140000], light: [700, 1000, 1800] };
// How much more or less a city costs than the middle of India. The first ten come from published city tables. The rest
// follow the usual gap between big and small cities, so they are rougher.
export const CITIES = { india: ["Anywhere in India", 1], mumbai: ["Mumbai", 1.18], delhi: ["Delhi NCR", 1.07], bengaluru: ["Bengaluru", 1.07], pune: ["Pune", 1.01], hyderabad: ["Hyderabad", 0.99], chennai: ["Chennai", 1], kolkata: ["Kolkata", 1], ahmedabad: ["Ahmedabad", 0.9], jaipur: ["Jaipur", 0.92], surat: ["Surat", 0.95], lucknow: ["Lucknow", 0.9], indore: ["Indore", 0.9], chandigarh: ["Chandigarh", 0.97], nagpur: ["Nagpur", 0.9], coimbatore: ["Coimbatore", 0.95], vadodara: ["Vadodara", 0.9], small: ["A smaller town", 0.84] };
// Marble is quarried in Rajasthan, so it costs less near there.
const SPECIAL = { jaipur: { marble: 0.82 } };
const BOARD = { bwp: 1, bwr: 0.93, mr: 0.84, hdhmr: 0.95, mdf: 0.76 }, FACE = { lam: 1, ven: 1.35, acr: 1.5, pu: 1.7 }, CEIL = { gyp: 1, mrg: 1.04, pop: 1.08, pvc: 1.08 };
const round = (v) => (v >= 5000 ? Math.round(v / 100) * 100 : v >= 1000 ? Math.round(v / 50) * 50 : v >= 100 ? Math.round(v / 5) * 5 : Math.round(v));
export function rate(k, o = {}) { const c = CITIES[o.city] ? o.city : "india", i = { basic: 0, good: 1, lux: 2 }[o.level] ?? 1; let v = PRICE[k][i] * (SPECIAL[c]?.[k] ?? CITIES[c][1]); if (k === "robe") v *= BOARD[o.board || "bwp"] * FACE[o.face || "lam"]; if (k === "counter" || k === "base") v *= 0.45 + 0.55 * BOARD[o.board || "bwp"] * FACE[o.face || "lam"]; if (k === "ceil") v *= CEIL[o.ceil || "gyp"]; return round(v); }
// The rates in use: the ones the person typed stay, everything else follows the city, the level and the materials.
export const rates = (o, own = {}) => Object.fromEntries(Object.keys(RATES).map((k) => [k, own[k] ?? rate(k, o)]));
// Older saved plans kept every rate. The ones that differ from what used to be filled in were typed by the person.
const OLD = { floor: 130, wet: 140, paint: 26, ceil: 115, skirt: 60, door: 14000, window: 750, robe: 1500, counter: 3200, bath: 35000, light: 950 };
export const typed = (m) => m?.own || Object.fromEntries(Object.entries(m?.rates || {}).filter(([k, v]) => OLD[k] !== undefined && v !== OLD[k]));
export const NOSOURCE = { soft: 1, light: 1 };
export const SOURCES = [
  ["Floors by city, tiles, marble and wood", "Studio Matrx, June 2026", "https://www.studiomatrx.org/guides/city-wise-flooring-cost-comparison-india"], ["Tiles in 12 cities", "InfraLens", "https://infralens.in/rate-analysis/vitrified-tile-flooring"], ["Tiles and labour", "HouseYog, 2026", "https://www.houseyog.com/blog/floor-tiling-cost-per-sqft-india/"], ["Marble with laying and polish", "Studio Matrx, 2026", "https://www.studiomatrx.org/utilities/marble-flooring-cost-calculator"], ["Wood floors", "Studio Matrx, 2026", "https://www.studiomatrx.org/utilities/wooden-flooring-cost-calculator"],
  ["Wardrobes by finish", "Wooden Street, March 2026", "https://www.woodenstreet.com/blog/almirah-prices"], ["Wardrobes in plywood", "Royale Touche, 2026", "https://plywood.royaletouche.com/blogs/plywood-wardrobe-cost"], ["Kitchen units per foot", "NoBroker, 2026", "https://www.nobroker.in/interiors/design-guides/modular-kitchen-cost-in-pune/"], ["Paint and ceilings", "NoBroker, 2026", "https://www.nobroker.in/interiors/design-guides/interior-design-costs"], ["Doors with frame and fitting", "Studio Matrx, 2026", "https://www.studiomatrx.org/utilities/door-cost-calculator"], ["uPVC windows", "Comaron, 2026", "https://www.comaron.com/blog/upvc-doors-windows-price-india-2026"], ["Bathrooms", "HouseYog, 2026", "https://www.houseyog.com/blog/bathroom-renovation-cost-in-india/"], ["City gaps", "NoBroker, 2026", "https://www.nobroker.in/interiors/design-guides/interior-design-estimates/"], ["GST on materials, 18%", "JK Cement, GST 2.0 guide", "https://www.jkcement.com/blog/policies/gst-2-0-home-construction-guide-2025/"],
];
// 17,31,171 is hard to take in at a glance; 17.3 lakh isn't.
export const words = (v) => (v >= 1e7 ? `₹${(v / 1e7).toLocaleString("en-IN", { maximumFractionDigits: 2 })} crore` : v >= 1e5 ? `₹${(v / 1e5).toFixed(1).replace(/\.0$/, "")} lakh` : `₹${Math.round(v).toLocaleString("en-IN")}`);
