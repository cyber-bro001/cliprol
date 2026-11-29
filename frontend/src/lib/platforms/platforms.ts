/** Supported remote video sources for frontend input validation.

Add a provider entry here when the backend source registry and downloader
support are ready. This registry is for UX validation; the backend remains
the security authority.
*/
export const platforms = {
  youtube: {
    hosts: ["youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"],
  },
} as const satisfies Record<string, { hosts: readonly string[] }>;

export type VideoPlatform = keyof typeof platforms;
