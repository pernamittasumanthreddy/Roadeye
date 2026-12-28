/** Lightweight client-side validators mirroring backend RoadEye rules. */

export const ROAD_CODE_PATTERN = /^RD-[A-Z0-9]{2,8}-\d{2,5}$/i;
export const IN_PHONE_PATTERN = /^(\+91[-\s]?)?[6-9]\d{9}$/;
export const ALLOWED_IMAGE_EXTS = new Set(["jpg", "jpeg", "png", "webp", "bmp"]);

export function isValidRoadCode(code: string): boolean {
  return ROAD_CODE_PATTERN.test(code.trim());
}

export function isValidIndianPhone(phone: string): boolean {
  return IN_PHONE_PATTERN.test(phone.trim());
}

export function isWithinIndiaBounds(lat: number, lng: number): boolean {
  return lat >= 6.5 && lat <= 37.2 && lng >= 68.0 && lng <= 97.5;
}

export function hasAllowedImageExtension(filename: string): boolean {
  const ext = filename.split(".").pop()?.toLowerCase() || "";
  return ALLOWED_IMAGE_EXTS.has(ext);
}
