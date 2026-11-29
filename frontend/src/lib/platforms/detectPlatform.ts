import { platforms, type VideoPlatform } from "./platforms";

export function detectPlatform(url: URL): VideoPlatform | null {
  const host = url.hostname.toLowerCase().replace(/\.$/, "");
  for (const [platform, config] of Object.entries(platforms)) {
    if (config.hosts.includes(host)) {
      return platform as VideoPlatform;
    }
  }
  return null;
}
