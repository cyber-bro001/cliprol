import { detectPlatform } from "./detectPlatform";
import type { VideoPlatform } from "./platforms";

export type VideoUrlValidation =
  | { valid: true; platform: VideoPlatform }
  | { valid: false; reason: string };

/** Validates URL syntax and registered source support, never video availability. */
export function validateVideoUrl(input: string): VideoUrlValidation {
  let url: URL;
  try {
    url = new URL(input.trim());
  } catch {
    return { valid: false, reason: "Please enter a valid video URL." };
  }

  if (url.protocol !== "http:" && url.protocol !== "https:") {
    return { valid: false, reason: "Please enter a valid video URL." };
  }
  if (url.username || url.password) {
    return { valid: false, reason: "Video URLs must not contain embedded credentials." };
  }
  if (url.port) {
    const expectedPort = url.protocol === "https:" ? "443" : "80";
    if (url.port !== expectedPort) {
      return { valid: false, reason: "Custom ports are not supported." };
    }
  }
  if (!url.pathname || url.pathname === "/") {
    return { valid: false, reason: "Please enter a link to a specific video." };
  }

  const platform = detectPlatform(url);
  return platform
    ? { valid: true, platform }
    : { valid: false, reason: "Unsupported video source." };
}
